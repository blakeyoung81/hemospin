# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Raspberry Pi Pico: freeze the disc with a flash, and cut motor power if anything looks wrong.

Copy this file and rig_core.py to a Pico running MicroPython.
The timing runs in the Pico's PIO hardware, so busy code can't make the flash wander.
"""
import json
import select
import sys
import time

import rp2
from machine import WDT, Pin

import rig_core

MARK_PIN = 2  # reflective sensor's digital output (3.3 V only)
FLASH_PIN = 3  # gate of the LED transistor
RELAY_PIN = 4  # gate of the relay transistor
LOOP_PIN = 5  # high while the lid and stop button are closed


@rp2.asm_pio()
def turn_timer():
    """Time from one rising edge to the next. Each loop below takes 2 ticks."""
    wrap_target()
    mov(x, invert(null))
    label("high")
    jmp(x_dec, "still_high")
    label("still_high")
    jmp(pin, "high")
    label("low")
    jmp(pin, "edge")
    jmp(x_dec, "low")
    label("edge")
    mov(isr, invert(x))
    push(noblock)
    wrap()


@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW, out_shiftdir=rp2.PIO.SHIFT_RIGHT)
def strobe():
    """After each rising edge: wait, flash once, then wait for the next edge."""
    wrap_target()
    label("top")
    wait(0, pin, 0)
    wait(1, pin, 0)
    pull(noblock)  # a new setting if there is one, otherwise the old one from x
    mov(x, osr)
    out(isr, 10)  # width
    out(y, 22)  # delay
    label("delay")
    jmp(y_dec, "delay")
    mov(y, isr)
    jmp(not_y, "top")  # width 0: stay dark
    set(pins, 1)
    label("lit")
    jmp(y_dec, "lit")
    set(pins, 0)
    wrap()


def main():
    relay = Pin(RELAY_PIN, Pin.OUT, value=0)  # first thing: motor power off
    loop = Pin(LOOP_PIN, Pin.IN, Pin.PULL_DOWN)
    mark = Pin(MARK_PIN, Pin.IN, Pin.PULL_UP)
    core = rig_core.Core(time.ticks_diff)
    core.last_host_ms = time.ticks_ms()

    timer = rp2.StateMachine(0, turn_timer, freq=rig_core.TICK_HZ, jmp_pin=mark)
    flash = rp2.StateMachine(1, strobe, freq=rig_core.TICK_HZ, in_base=mark, set_base=Pin(FLASH_PIN))
    timer.active(1)
    flash.active(1)

    keys = select.poll()
    keys.register(sys.stdin, select.POLLIN)
    line = ""
    first = True
    dog = None
    try:
        while True:
            now = time.ticks_ms()
            relay.value(1 if core.poll(now, loop.value() == 1) else 0)
            while timer.rx_fifo():
                ticks = rig_core.turn_ticks(timer.get())
                if first:
                    first = False  # the first count started partway round
                    continue
                core.on_turn(ticks, now)
                relay.value(1 if core.armed else 0)
                if flash.tx_fifo() == 0:
                    flash.put(core.word())
            if keys.poll(0):
                key = sys.stdin.read(1)
                if key in "\r\n":
                    if line:
                        reply = core.command(line, now)
                        relay.value(1 if core.armed else 0)
                        print(json.dumps(reply))
                    line = ""
                elif len(line) < 40:
                    line += key
            if core.armed and dog is None:
                # If this program freezes, the Pico restarts with the relay off.
                # It can't be turned off again, so it only starts with the first run.
                dog = WDT(timeout=1000)
            if dog:
                dog.feed()
    finally:
        relay.value(0)


if __name__ == "__main__":
    main()
