# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Runs the Pico's real flash and timer code in a PIO emulator. No hardware needed."""
import builtins
import sys
import types
from pathlib import Path

import pytest

RIG = Path(__file__).parents[1]
sys.path[:0] = [str(RIG / "pico"), str(RIG / "tests" / "third_party")]

fake = types.ModuleType("_rp2")


class PIO:
    IN_LOW, IN_HIGH, OUT_LOW, OUT_HIGH = range(4)
    SHIFT_LEFT, SHIFT_RIGHT = 0, 1
    JOIN_NONE, JOIN_TX, JOIN_RX = range(3)


fake.PIO = PIO
sys.modules["_rp2"] = fake
sys.modules["micropython"] = types.SimpleNamespace(const=lambda x: x)
sys.modules["machine"] = types.SimpleNamespace(WDT=None, Pin=None)

import main  # noqa: E402
import pioemu  # noqa: E402
import rig_core  # noqa: E402
from rig_core import TICK_HZ, TICKS_PER_MIN, Core, flash_word, turn_ticks  # noqa: E402


def program(p):
    """Opcodes, wrap target and wrap top, as MicroPython packed them."""
    execctrl = p[4]
    return list(p[0]), (execctrl >> 7) & 31, (execctrl >> 12) & 31


def mark(turn, high):
    """The mark sensor: high for `high` ticks once per turn, first edge at tick 1000."""

    def pins(state: pioemu.State) -> int:
        seen = state.clock >= 1000 and (state.clock - 1000) % turn < high
        return (state.pin_values & ~1) | seen  # leave the LED pin alone

    return pins


def flashes(turn, high, word, turns=4):
    ops, target, top = program(main.strobe)
    state = pioemu.State()
    state.transmit_fifo.append(word)
    edges, was = [], 0
    for _, now in pioemu.emulate(
        ops, initial_state=state, stop_when=lambda _, s: s.clock > 1000 + turns * turn,
        input_source=mark(turn, high), set_base=3, set_count=1, wrap_target=target, wrap_top=top,
        shift_osr_right=True,
    ):
        lit = (now.pin_values >> 3) & 1
        if lit != was:
            edges.append(now.clock)
            was = lit
    return list(zip(edges[::2], edges[1::2]))


# 200,000 rpm keeps the emulator quick. The timing rules don't depend on speed.
TURN, HIGH = 3_000, 200


@pytest.mark.parametrize("width", [2, 10, 50])
@pytest.mark.parametrize("phase", [0, 90, 200])
def test_one_flash_per_turn_at_the_right_place(width, phase):
    got = flashes(TURN, HIGH, flash_word(TURN, phase, width))
    assert len(got) == 4
    for i, (on, off) in enumerate(got):
        assert off - on == width * 10  # exact width, in 0.1 us ticks
        late = on - (1000 + i * TURN)
        assert abs(late - TURN * phase / 360) <= 10  # within 1 us, in 0.1 us ticks
    assert len({(on - 1000) % TURN for on, _ in got}) == 1  # no wander between turns


def test_width_zero_stays_dark():
    assert flashes(TURN, HIGH, flash_word(TURN, 90, 0)) == []


def test_setting_repeats_when_the_processor_sends_nothing_new():
    assert len(flashes(TURN, HIGH, flash_word(TURN, 90, 10), turns=6)) == 6


@pytest.mark.parametrize("turn,high", [(3_000, 200), (3_001, 201), (3_456, 1_501), (4_000, 3_900)])
def test_turn_timer_is_accurate(turn, high):
    ops, target, top = program(main.turn_timer)
    got = []
    for _, now in pioemu.emulate(
        ops, stop_when=lambda _, s: s.clock > 1000 + 5 * turn, input_source=mark(turn, high),
        jmp_pin=0, wrap_target=target, wrap_top=top,
    ):
        while now.receive_fifo:
            got.append(turn_ticks(now.receive_fifo.popleft()))
    assert len(got) >= 4
    for ticks in got[1:]:
        assert abs(ticks - turn) <= 3


def test_both_programs_fit_in_one_pio_block():
    assert len(main.turn_timer[0]) + len(main.strobe[0]) <= 32


def test_flash_word_never_overflows():
    for rpm in (1, 100, 300, 3000, 3450):
        for phase in (0, rig_core.MAX_PHASE):
            word = flash_word(TICKS_PER_MIN // rpm, phase, rig_core.MAX_WIDTH_US)
            assert 0 < word < 2**32


# ---- decisions


def ready():
    c = Core()
    c.poll(0, True)
    assert c.command("arm", 0)["armed"]
    return c


def ticks(rpm):
    return int(TICKS_PER_MIN / rpm)


def test_starts_off_and_needs_a_closed_lid():
    c = Core()
    assert not c.poll(0, False)
    assert "lid" in c.command("arm", 0)["error"] and not c.armed
    c.poll(1, True)
    assert not c.armed  # closing the lid alone never turns the motor on


def test_opening_the_lid_cuts_power_and_closing_it_does_not_restore_it():
    c = ready()
    assert not c.poll(10, False)
    assert not c.poll(20, True)
    assert "lid" in c.why


def test_overspeed_trips_after_three_turns_not_one():
    c = ready()
    c.on_turn(ticks(3300), 10)
    c.on_turn(50, 11)  # electrical blip
    c.on_turn(ticks(3300), 30)
    assert c.armed
    for i in range(3):
        c.on_turn(ticks(3500), 50 + i)
    assert not c.armed and c.why == "too fast"


def test_3300_is_allowed():
    c = ready()
    for i in range(100):
        c.on_turn(ticks(3300), i * 18)
    assert c.armed


def test_silent_computer_cuts_power():
    c = ready()
    assert c.poll(1000, True)
    assert not c.poll(1001, True)
    assert "quiet" in c.why


def test_garbage_does_not_count_as_a_live_computer():
    c = ready()
    c.command("hello", 900)
    assert not c.poll(1100, True)


def test_will_not_arm_while_turning():
    c = Core()
    c.poll(0, True)
    c.on_turn(ticks(300), 100)
    assert "turning" in c.command("arm", 200)["error"]
    c.poll(5000, True)
    assert c.command("arm", 5000)["armed"]


def test_rpm_and_settings():
    c = ready()
    for i in range(3):
        c.on_turn(ticks(1500), 40 * i)
    assert c.command("?", 100)["rpm"] == 1500
    assert c.command("?", 580)["rpm"] == 120  # half a second with no mark: 120 rpm at most
    assert c.command("?", 9000)["rpm"] == 0
    assert c.command("phase 331", 100)["error"] and c.phase == 0
    assert c.command("width -1", 100)["error"] and c.command("width x", 100)["error"]
    assert c.command("width 50", 100)["error"] is None and c.width == 50


def test_a_mark_read_slightly_late_does_not_change_the_speed():
    c = ready()
    for i in range(3):
        c.on_turn(ticks(3000), 20 * i)
    assert c.command("?", 40 + 25)["rpm"] == 3000  # 5 ms late
    assert c.command("?", 40 + 60)["rpm"] == 1000  # two marks missed


def test_first_gap_after_a_stop_is_not_a_turn():
    c = ready()
    c.on_turn(30 * TICK_HZ, 0)
    assert c.recent == []


def test_builtins_are_clean():
    assert not hasattr(builtins, "wrap_target")
