# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Decisions for the Pico: when to allow motor power, and when to flash.

No hardware calls in here, so the same file runs on the Pico and in the tests.
"""

TICK_HZ = 10_000_000  # the flash and turn timers count in 0.1 us steps
TICKS_PER_MIN = 60 * TICK_HZ

TRIP_RPM = 3450  # cut motor power above this. The rig's limit is 3,300
TRIP_TURNS = 3  # this many fast turns in a row, so one stray blip can't trip it
HOST_TIMEOUT_MS = 1000  # cut power if the computer goes quiet
STILL_MS = 2000  # no mark seen for this long means stopped

MAX_WIDTH_US = 50
MAX_PHASE = 330  # a later flash could run into the next turn
MAX_DELAY = (1 << 22) - 1

# Fixed cost of the PIO instructions, in ticks. The tests measure these.
TIMER_EXTRA = 4
FLASH_EXTRA = 9


def turn_ticks(count):
    """Turn the timer's raw loop count into ticks for one full turn."""
    return 2 * count + TIMER_EXTRA


def flash_word(turn, phase, width_us):
    """Pack delay and width for the strobe. Width 0 means no flash."""
    if width_us <= 0:
        return 0
    delay = int(turn * phase / 360) - FLASH_EXTRA
    delay = max(0, min(delay, MAX_DELAY))
    return (delay << 10) | (width_us * TICK_HZ // 1_000_000 - 2)


class Core:
    def __init__(self, diff=lambda a, b: a - b):
        self.diff = diff  # MicroPython's clock wraps, so it passes ticks_diff
        self.armed = False
        self.why = "not armed yet"
        self.loop_ok = False
        self.phase = 0
        self.width = 10
        self.turns = 0
        self.turn = 0  # ticks in the last turn
        self.fast = 0
        self.recent = []
        self.last_turn_ms = None
        self.last_host_ms = 0

    def trip(self, why):
        if self.armed:
            self.armed = False
            self.why = why

    def on_turn(self, ticks, now):
        """Call once for every pass of the mark."""
        self.turns += 1
        self.turn = ticks
        self.last_turn_ms = now
        if ticks > STILL_MS * TICK_HZ // 1000:
            self.recent = []  # it had stopped, so this gap isn't a turn
            self.fast = 0
            return
        self.recent = (self.recent + [ticks])[-3:]
        if ticks * TRIP_RPM < TICKS_PER_MIN:
            self.fast += 1
            if self.fast >= TRIP_TURNS:
                self.trip("too fast")
        else:
            self.fast = 0

    def poll(self, now, loop_ok):
        """Call often. loop_ok is True while the lid and stop button are closed."""
        self.loop_ok = loop_ok
        if not loop_ok:
            self.trip("lid or stop button opened")
        if self.diff(now, self.last_host_ms) > HOST_TIMEOUT_MS:
            self.trip("computer went quiet")
        return self.armed

    def moving(self, now):
        return self.last_turn_ms is not None and self.diff(now, self.last_turn_ms) < STILL_MS

    def rpm(self, now):
        if not self.recent or not self.moving(now):
            return 0.0
        middle = sorted(self.recent)[len(self.recent) // 2]
        # Two turns' time with no mark means it has slowed or the sensor has failed.
        # Anything less could just be this clock's 1 ms steps, so ignore it.
        waited = self.diff(now, self.last_turn_ms)
        if waited * (TICK_HZ // 1000) > 2 * middle:
            return 60000 / waited
        return TICKS_PER_MIN / middle

    def word(self):
        return flash_word(self.turn, self.phase, self.width)

    def command(self, line, now):
        """Handle one line from the computer. Returns a dict to send back."""
        parts = line.split()
        error = None
        if parts == ["?"]:
            pass
        elif parts == ["arm"]:
            if not self.loop_ok:
                error = "close the lid and release the stop button"
            elif self.moving(now):
                error = "the disc is still turning"
            else:
                self.armed = True
                self.why = ""
                self.fast = 0
        elif parts == ["disarm"]:
            self.trip("told to stop")
        elif len(parts) == 2 and parts[0] in ("phase", "width"):
            top = MAX_PHASE if parts[0] == "phase" else MAX_WIDTH_US
            try:
                value = int(parts[1])
            except ValueError:
                value = -1
            if 0 <= value <= top:
                setattr(self, parts[0], value)
            else:
                error = "%s must be 0 to %d" % (parts[0], top)
        else:
            error = "unknown command"
        if error != "unknown command":
            self.last_host_ms = now
        age = -1 if self.last_turn_ms is None else self.diff(now, self.last_turn_ms)
        return {
            "error": error,
            "armed": self.armed,
            "why": self.why,
            "loop": self.loop_ok,
            "rpm": round(self.rpm(now), 1),
            "age_ms": age,
            "turns": self.turns,
            "phase": self.phase,
            "width": self.width,
        }
