# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Runs whole tests against a pretend rig, then breaks it in every way we could think of."""
import asyncio
import math
import sys
from pathlib import Path

import pytest

RIG = Path(__file__).parents[1]
sys.path.insert(0, str(RIG))

import simulate  # noqa: E402
import spin  # noqa: E402


def go(steps, **breakage):
    world = simulate.World()
    for name, value in breakage.items():
        assert hasattr(world, name)
        setattr(world, name, value)
    world.step()
    rows = []
    run = spin.Run(steps, world, world, world, rows.append, say=lambda *_: None)
    reason = asyncio.run(run.go())
    asyncio.run(world.sleep(30))  # let it coast
    assert not world.powered and world.rpm == 0  # whatever happened, it ends stopped with power off
    return world, run, reason, rows


@pytest.mark.parametrize("name", [n for n in spin.RECIPES if n != "plasma"])
def test_recipes_run_and_stay_under_the_limit(name):
    steps = spin.RECIPES[name][1]
    world, run, reason, rows = go(steps)
    assert reason is None
    assert world.top_rpm <= spin.MAX_RPM
    assert [r[0] for r in run.results] == [s.rpm for s in steps]
    assert all(worst <= 1 for _, _, worst, _ in run.results)


def test_plasma_recipe_matches_the_guide():
    steps = spin.RECIPES["plasma"][1]
    spin.check_recipe(steps)
    assert [(s.rpm, s.hold) for s in steps] == [(2400, 20), (3000, 720), (250, 20), (1500, 30)]


def test_measure_reaches_2400_in_about_a_second():
    _, run, _, _ = go(spin.RECIPES["measure"][1])
    assert run.results[0][3] < 1.4


LONG = [spin.Step(1500, 30)]


@pytest.mark.parametrize(
    "breakage,words",
    [
        ({"open_lid_at": 10}, "lid or stop button"),
        ({"open_lid_at": 10, "close_lid_at": 10.02}, "lid or stop button"),
        ({"open_lid_at": 0}, "close the lid"),
        ({"mark_fails_at": 10}, "sensor"),
        ({"mark_fails_at": 0}, "mark sensor"),
        ({"motor_reads": 0.9}, "disagree"),
        ({"motor_reads": 1.1}, "disagree"),
        ({"motor_dies_at": 10}, "stopped answering"),
        ({"motor_faults_at": 10}, "fault 33"),
        ({"stuck_at": 900}, "couldn't reach"),
        ({"volts": 35.0}, "voltage"),
    ],
)
def test_every_fault_stops_the_run(breakage, words):
    _, run, reason, _ = go(LONG, **breakage)
    assert reason and words in reason


def test_runaway_is_cut_before_3600():
    world, _, reason, _ = go(LONG, runaway_at=10)
    assert "too fast" in reason or "disagree" in reason
    assert world.top_rpm < 3600


def test_runaway_is_still_cut_when_the_motor_sensor_lies():
    world, _, reason, _ = go([spin.Step(3300, 30)], runaway_at=12, motor_reads=0.98)
    assert "too fast" in reason and world.top_rpm < 3700


def test_ctrl_c_slows_down_then_cuts_power():
    async def scenario():
        world = simulate.World()
        run = spin.Run(LONG, world, world, world, say=lambda *_: None)
        plain = world.sleep

        async def sleep(s):
            await plain(s)
            await asyncio.sleep(0)

        world.sleep = sleep
        job = asyncio.create_task(run.go())
        while world.t < 12:
            await asyncio.sleep(0)
        assert world.rpm == pytest.approx(1500, abs=1)
        job.cancel()
        reason = await job
        assert reason == "stopped by you"
        assert world.rpm < 10 and not world.core.armed

    asyncio.run(scenario())


def test_limits_reject_bad_recipes():
    for bad in (spin.Step(3301, 1), spin.Step(0, 1), spin.Step(500, 1, 9999), spin.Step(500, 0)):
        with pytest.raises(ValueError):
            spin.check_recipe([bad])


def test_limits_are_in_order():
    core = simulate.rig_core
    assert spin.MAX_RPM < spin.MOTOR_CONFIG["servo.max_velocity"] * 60 < spin.STOP_RPM < core.TRIP_RPM


def test_failed_disarm_still_stops_the_motor():
    world = simulate.World()
    stopped = []

    async def broken(line):
        raise spin.Abort("gone")

    async def stop():
        stopped.append(1)

    world.ask, world.command_stop = broken, stop
    run = spin.Run(LONG, world, world, world, say=lambda *_: None)
    assert asyncio.run(run.go()) == "gone"
    assert stopped


# ---- what the real motor library would send


def test_motor_commands_use_the_real_library():
    moteus = pytest.importorskip("moteus")
    sent = []

    class Transport:
        async def cycle(self, commands, **_):
            sent.extend(commands)
            R = moteus.Register
            values = {R.MODE: 10, R.VELOCITY: 25.0, R.VOLTAGE: 24.0, R.TORQUE: 0.01, R.FAULT: 0}
            return [type("Reply", (), {"id": 1, "values": values})()]

    async def scenario():
        motor = spin.Motor(Transport())
        state = await motor.command(1500, 500)
        assert state == spin.MotorState(1500.0, 24.0, 0.01, 0, True)
        await motor.command_stop()

    asyncio.run(scenario())
    want = moteus.Controller(id=1).make_position(
        position=math.nan, velocity=25.0, accel_limit=500 / 60, maximum_torque=spin.MAX_TORQUE,
        watchdog_timeout=0.5,
    )
    assert sent[0].data.startswith(want.data)
    assert sent[1].data[:3] == b"\x01\x00\x00"  # write mode 0: stopped


def test_quiet_motor_is_an_abort():
    pytest.importorskip("moteus")

    class Silent:
        async def cycle(self, commands, **_):
            return []

    with pytest.raises(spin.Abort):
        asyncio.run(spin.Motor(Silent()).command(300, 100))
