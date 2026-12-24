#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Run the bench tests in docs/BUILD.md: set each speed, watch for trouble, log everything.

  python3 rig/spin.py list
  python3 rig/spin.py measure --simulate       no hardware needed
  python3 rig/spin.py accuracy --port /dev/ttyACM0

Two things measure speed: the motor's own sensor and the Pico's mark sensor.
If they disagree, or either goes quiet, the run stops and the Pico cuts motor power.
"""
import argparse
import asyncio
import csv
import json
import math
import sys
import threading
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

MAX_RPM = 3300
STOP_RPM = 3400  # the Pico has its own limit, 3,450
MAX_ACCEL = 2500  # rpm per second
SLOW_DOWN = 1500  # gentler, because braking pushes power back into the supply
MAX_TORQUE = 0.15  # N m. Raise only if the motor can't reach speed in time
MAX_VOLTS = 30.0  # for a 24 V supply
LOOP_S = 0.05

# Set on the controller before every run, in its memory only. Speeds are turns per second.
MOTOR_CONFIG = {
    "servo.max_velocity": 55.5,  # above 3,330 rpm it starts reducing power
    "servo.max_velocity_derate": 1.0,  # and reaches zero power at 3,390
    "servo.max_regen_power_W": 10.0,
    "servo.timeout_mode": 0,  # if this script dies, let go and coast. The default drives the motor to a stop
    "servopos.position_min": math.nan,  # no position limits: it has to keep turning
    "servopos.position_max": math.nan,
}


@dataclass(frozen=True)
class Step:
    rpm: float
    hold: float  # seconds
    accel: float = 500  # rpm per second
    note: str = ""


RECIPES = {
    "accuracy": (
        "Test 1: is each speed within 1%? Use a plain disc.",
        [Step(r, 20) for r in (300, 500, 1500, 2400, 3000)],
    ),
    "proof": ("Test 1: spin a new, empty disc at the limit, then look for cracks.", [Step(3300, 120)]),
    "switch": (
        "Test 1: no disc. Trip the lid switch or stop button while it turns.",
        [Step(300, 60, note="Trip the switch now")],
    ),
    "neck-hold": ("Test 3: does each neck stay shut at 350 rpm for a minute?", [Step(350, 60)]),
    "neck-steps": (
        "Test 3: raise the speed 50 rpm at a time and note when each neck opens.",
        [Step(r, 10, 100) for r in range(200, 1501, 50)],
    ),
    "siphon": (
        "Test 3: hold 1,500 rpm, then slow to 300 and time the siphon.",
        [Step(1500, 60), Step(300, 20, note="Time the siphon now")],
    ),
    "measure": (
        "Test 4: measure out 25 uL of dyed water.",
        [
            Step(2400, 20, 2400),
            Step(3000, 30),
            Step(250, 20, note="Siphon fills"),
            Step(1500, 30, note="Photograph the pocket"),
        ],
    ),
    "plasma": (
        "Test 5: separate pig blood and collect the plasma.",
        [
            Step(2400, 20, 2400),
            Step(3000, 720),
            Step(250, 20, note="Siphon fills"),
            Step(1500, 30, note="Photograph the pocket"),
        ],
    ),
}


class Abort(Exception):
    """Something looked wrong. Motor power gets cut."""


@dataclass
class MotorState:
    rpm: float
    volts: float
    torque: float
    fault: int
    running: bool


def check_recipe(steps):
    for s in steps:
        if not (0 < s.rpm <= MAX_RPM and 0 < s.accel <= MAX_ACCEL and 0 < s.hold <= 1800):
            raise ValueError(f"step is outside the rig's limits: {s}")


# ---------------------------------------------------------------- real hardware


class RealClock:
    now = staticmethod(time.monotonic)
    sleep = staticmethod(asyncio.sleep)


class Pico:
    def __init__(self, port):
        import serial

        self.lock = threading.Lock()  # Ctrl-C can leave one question unfinished
        self.serial = serial.Serial(port, 115200, timeout=0.3, write_timeout=0.3)
        self.serial.reset_input_buffer()

    def _ask(self, line):
        self.serial.reset_input_buffer()
        self.serial.write((line + "\n").encode())
        for _ in range(5):  # skip anything that isn't an answer, such as an echo
            text = self.serial.readline().decode(errors="replace").strip()
            if text.startswith("{"):
                try:
                    return json.loads(text)
                except ValueError:
                    break
            if not text:
                break
        raise Abort("the Pico stopped answering")

    def _locked_ask(self, line):
        with self.lock:
            return self._ask(line)

    async def ask(self, line):
        try:
            return await asyncio.to_thread(self._locked_ask, line)
        except OSError as e:  # pyserial's errors are OSErrors
            raise Abort(f"lost the Pico: {e}") from e


class Motor:
    """A moteus controller."""

    def __init__(self, transport=None):
        import moteus

        self.m = moteus
        want = moteus.QueryResolution()
        want.voltage = moteus.INT16
        self.controller = moteus.Controller(id=1, query_resolution=want, transport=transport)

    async def _reply(self, job, seconds):
        try:
            return await asyncio.wait_for(job, seconds)
        except asyncio.TimeoutError:
            raise Abort("the motor controller stopped answering") from None

    async def start(self):
        await self.command_stop()  # also clears old faults
        stream = self.m.Stream(self.controller)
        for name, value in MOTOR_CONFIG.items():
            await self._reply(stream.command(f"conf set {name} {value}".encode()), 2)
            raw = await self._reply(stream.command(f"conf get {name}".encode(), allow_any_response=True), 2)
            got = float(raw)
            if not (math.isnan(value) and math.isnan(got)) and abs(got - value) > 0.01:
                raise Abort(f"the motor controller refused {name}: wanted {value}, got {got}")

    async def command(self, rpm, accel):
        result = await self._reply(
            self.controller.set_position(
                position=math.nan,  # NaN means "from wherever you are", so only speed matters
                velocity=rpm / 60,
                accel_limit=accel / 60,
                maximum_torque=MAX_TORQUE,
                watchdog_timeout=0.5,  # stop driving if this script dies
                query=True,
            ),
            0.4,
        )
        if result is None:
            raise Abort("the motor controller stopped answering")
        v, r = result.values, self.m.Register
        return MotorState(
            rpm=v[r.VELOCITY] * 60,
            volts=v[r.VOLTAGE],
            torque=v[r.TORQUE],
            fault=int(v[r.FAULT]),
            running=v[r.MODE] == self.m.Mode.POSITION,
        )

    async def command_stop(self):
        await self._reply(self.controller.set_stop(query=True), 1)


# ---------------------------------------------------------------- one run


class Run:
    def __init__(self, steps, motor, pico, clock, record=lambda row: None, say=print):
        check_recipe(steps)
        self.steps, self.motor, self.pico, self.clock = steps, motor, pico, clock
        self.record, self.say = record, say
        self.speed = 0.0  # what we last asked for
        self.began = clock.now()
        self.above_since = None
        self.results = []

    async def tick(self, target, accel, holding_for=None):
        try:
            motor = await self.motor.command(target, accel)
        except Abort:
            # Opening the lid also switches the controller off, so ask the Pico first.
            pico = await self.pico.ask("?")
            if not pico["armed"]:
                raise Abort(f"the Pico cut motor power: {pico['why']}") from None
            raise
        pico = await self.pico.ask("?")
        now = self.clock.now()
        self.record(
            [f"{now - self.began:.3f}", target, f"{motor.rpm:.1f}", pico["rpm"], f"{motor.torque:.4f}",
             f"{motor.volts:.1f}", motor.fault, "hold" if holding_for is not None else "change"]
        )
        if not pico["armed"]:
            raise Abort(f"the Pico cut motor power: {pico['why']}")
        if not motor.running:
            raise Abort(f"the motor controller stopped, fault {motor.fault}")
        if abs(motor.rpm) > STOP_RPM:
            raise Abort(f"too fast: {motor.rpm:.0f} rpm")
        if motor.volts > MAX_VOLTS:
            raise Abort(f"supply voltage too high: {motor.volts:.1f} V")
        # The mark sensor must see the disc turning whenever the motor says it is.
        self.above_since = (self.above_since or now) if abs(motor.rpm) > 150 else None
        if self.above_since and now - self.above_since > 2 and not 0 <= pico["age_ms"] < 1000:
            raise Abort("the mark sensor can't see the disc turning")
        if holding_for is not None and holding_for > 1.5:
            if abs(abs(motor.rpm) - pico["rpm"]) > 0.03 * target:
                raise Abort(f"the two speed sensors disagree: {motor.rpm:.0f} and {pico['rpm']:.0f} rpm")
        await self.clock.sleep(LOOP_S)
        return motor, pico

    async def change_speed(self, target, accel):
        if target < self.speed:
            accel = min(accel, SLOW_DOWN)  # slowing gently also keeps the packed cells in place
        began = self.clock.now()
        limit = 1.5 * abs(target - self.speed) / accel + 3
        close = 0
        self.speed = target
        while close < 3:
            motor, _ = await self.tick(target, accel)
            close = close + 1 if abs(abs(motor.rpm) - target) <= max(5, 0.01 * target) else 0
            if self.clock.now() - began > limit:
                raise Abort(f"couldn't reach {target:.0f} rpm in {limit:.0f} s")
        return self.clock.now() - began

    async def step(self, s):
        took = await self.change_speed(s.rpm, s.accel)
        self.say(f"{s.rpm:>5.0f} rpm for {s.hold:g} s. {s.note}")
        began = self.clock.now()
        seen = []
        while (t := self.clock.now() - began) < s.hold:
            _, pico = await self.tick(s.rpm, s.accel, t)
            if t > 1.5:
                seen.append(pico["rpm"])
        worst = max((abs(x - s.rpm) for x in seen), default=math.nan)
        self.results.append((s.rpm, sum(seen) / len(seen) if seen else math.nan, 100 * worst / s.rpm, took))

    async def slow_to_stop(self):
        try:
            if self.speed > 0:
                await self.change_speed(0, SLOW_DOWN)
        except Abort as e:
            self.say(f"While stopping: {e}")

    async def cut_power(self):
        """Always runs last. Each half still happens if the other fails."""
        for job in (self.pico.ask("disarm"), self.motor.command_stop()):
            try:
                await job
            except Exception:  # already failing: nothing more to do than try the other one
                pass

    async def go(self):
        """Returns None if every step ran, or the reason it stopped."""
        try:
            reply = await self.pico.ask("arm")
            if not reply["armed"]:
                raise Abort(reply["error"] or "the Pico wouldn't turn on motor power")
            await self._boot()
            for s in self.steps:
                await self.step(s)
            await self.change_speed(0, SLOW_DOWN)
            return None
        except Abort as e:
            return str(e)
        except asyncio.CancelledError:  # Ctrl-C
            self.say("Stopping.")
            await self.slow_to_stop()
            return "stopped by you"
        finally:
            await self.cut_power()

    async def _boot(self):
        """Wait for the controller to wake up, and keep the Pico from thinking we died."""
        for _ in range(8):
            await self.clock.sleep(0.25)
            await self.pico.ask("?")
        start = asyncio.ensure_future(self.motor.start())
        try:
            while not start.done():
                await self.pico.ask("?")
                await asyncio.sleep(0.1)
            await start
        finally:
            start.cancel()


def report(run, reason, name, say=print):
    say("")
    if run.results:
        say("  asked   measured   worst error   time to reach")
        for rpm, mean, worst, took in run.results:
            mark = "" if worst <= 1 else "   over 1%"
            say(f"  {rpm:5.0f}   {mean:8.1f}   {worst:9.2f}%   {took:9.1f} s{mark}")
    if name == "switch":
        ok = reason is not None and "lid or stop button" in reason
        say("PASS: the switch cut the power." if ok else f"FAIL: {reason or 'nobody tripped the switch'}")
        return ok
    if reason:
        say(f"STOPPED EARLY: {reason}")
        return False
    ok = all(worst <= 1 for _, _, worst, _ in run.results)
    say("Every speed was within 1%." if ok else "Some speeds were off by more than 1%.")
    return ok


async def main_async(args):
    about, steps = RECIPES[args.recipe]
    if args.simulate:
        import simulate

        world = simulate.World()
        motor, pico, clock = world.motor, world.pico, world.clock
        if args.recipe == "switch":
            world.open_lid_at = 10
    else:
        motor, pico, clock = Motor(), Pico(args.port), RealClock()
    for setting in (f"phase {args.phase}", f"width {args.flash}"):
        reply = await pico.ask(setting)
        if reply["error"]:
            sys.exit(reply["error"])
    folder = Path(args.out)
    folder.mkdir(parents=True, exist_ok=True)
    kind = "SIMULATED-" if args.simulate else ""
    path = folder / f"{datetime.now():%Y%m%d-%H%M%S}-{kind}{args.recipe}.csv"
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["seconds", "target_rpm", "motor_rpm", "mark_rpm", "torque_nm", "volts", "fault", "stage"])
        run = Run(steps, motor, pico, clock, out.writerow)
        reason = await run.go()
    ok = report(run, reason, args.recipe)
    print(f"Log: {path}")
    if args.simulate:
        print("This was a simulation. It says nothing about a real rig.")
    else:
        print("Wait until the disc has fully stopped before you open the lid.")
    return ok


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("recipe", choices=["list", *RECIPES])
    p.add_argument("--port", help="the Pico's serial port")
    p.add_argument("--simulate", action="store_true", help="use a pretend motor and Pico")
    p.add_argument("--phase", type=int, default=0, help="turn the frozen picture, 0 to 330 degrees")
    p.add_argument("--flash", type=int, default=10, help="flash length in microseconds, 0 to 50")
    p.add_argument("--out", default="runs", help="folder for logs")
    args = p.parse_args()
    if args.recipe == "list":
        for name, (about, steps) in RECIPES.items():
            print(f"{name:11} {about}  Top speed {max(s.rpm for s in steps):.0f} rpm, "
                  f"{sum(s.hold for s in steps) / 60:.1f} min")
        return
    print(RECIPES[args.recipe][0])
    if not args.simulate:
        if not args.port:
            p.error("--port is needed, or use --simulate")
        print("Check: lid closed and latched, eye protection on, standing to the side, no human blood.")
        if input('Type "spin" to start: ').strip().lower() != "spin":
            sys.exit("Not started.")
    sys.exit(0 if asyncio.run(main_async(args)) else 1)


if __name__ == "__main__":
    sys.modules["spin"] = sys.modules[__name__]  # so simulate.py shares these classes
    main()
