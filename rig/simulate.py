# SPDX-License-Identifier: CERN-OHL-S-2.0
"""A pretend motor, disc and Pico, for trying the software without hardware.

The Pico's real decision code (pico/rig_core.py) runs here. The motor is a simple
stand-in, so a good simulated run says nothing about how a real rig will behave.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "pico"))
import rig_core  # noqa: E402
from spin import Abort, MotorState  # noqa: E402

DT = 0.001


class World:
    """Set the attributes below to break things on purpose."""

    def __init__(self):
        self.t = 0.0
        self.rpm = 0.0
        self.angle = 0.0
        self.last_edge = None
        self.want, self.accel = 0.0, 0.0
        self.core = rig_core.Core()
        self.powered = False
        self.top_rpm = 0.0
        self.open_lid_at = None
        self.close_lid_at = None
        self.mark_fails_at = None
        self.motor_reads = 1.0  # what the motor's own sensor shows, as a share of the truth
        self.runaway_at = None
        self.motor_dies_at = None
        self.motor_faults_at = None
        self.stuck_at = None
        self.volts = 24.0
        self.clock = self.motor = self.pico = self
        self.step()

    @staticmethod
    def hit(now, when):
        return when is not None and now >= when

    def now(self):
        return self.t

    def step(self):
        self.t += DT
        lid_open = self.hit(self.t, self.open_lid_at) and not self.hit(self.t, self.close_lid_at)
        self.powered = self.core.poll(int(self.t * 1000), not lid_open)
        if not self.powered:
            self.rpm = max(0.0, self.rpm - 200 * DT)  # coasting down
            self.want = 0.0
        elif self.hit(self.t, self.runaway_at):
            self.rpm += 3000 * DT
        else:
            goal = min(self.want / self.motor_reads, self.stuck_at or 1e9)  # it trusts its own sensor
            move = self.accel * DT
            self.rpm += max(-move, min(move, goal - self.rpm))
        self.top_rpm = max(self.top_rpm, self.rpm)
        turn_part = self.rpm / 60 * DT
        if self.angle + turn_part >= 1:
            edge = self.t - DT + DT * (1 - self.angle) / turn_part
            if self.last_edge is not None and not self.hit(self.t, self.mark_fails_at):
                self.core.on_turn(int((edge - self.last_edge) * rig_core.TICK_HZ), int(self.t * 1000))
            self.last_edge = edge
        self.angle = (self.angle + turn_part) % 1

    async def sleep(self, seconds):
        for _ in range(round(seconds / DT)):
            self.step()

    async def ask(self, line):
        return self.core.command(line, int(self.t * 1000))

    async def start(self):
        if not self.powered:
            raise Abort("the motor controller stopped answering")

    async def command(self, rpm, accel):
        if not self.powered or self.hit(self.t, self.motor_dies_at):
            raise Abort("the motor controller stopped answering")
        self.want, self.accel = rpm, accel
        bad = self.hit(self.t, self.motor_faults_at)
        return MotorState(self.rpm * self.motor_reads, self.volts, 0.01, 33 if bad else 0, not bad)

    async def command_stop(self):
        self.want = 0.0
