# Rig software

This runs the [bench tests](../docs/BUILD.md). It has two parts:

- **On a Raspberry Pi Pico** (`pico/`): flashes the light once per turn so the disc looks frozen, measures speed, and cuts motor power if something looks wrong.
- **On your computer** (`spin.py`): takes the motor through each test's speeds and logs what happened.

> [!WARNING]
> **No one has run this on real hardware yet.** It passes 56 tests, all in simulation. Have someone who knows electronics check your wiring, and run the switch test below before you fit a disc. Read [SAFETY.md](../SAFETY.md) first.

## Try it now, with no hardware

```bash
python3 rig/spin.py measure --simulate
```

`python3 rig/spin.py list` shows every test. A simulated run checks the software, not the rig.

## What stops the motor

| Problem | What catches it |
|---|---|
| Lid opened, stop button pressed or a wire broken | The relay drops out by itself. The Pico then keeps it off until you start a new run |
| Over 3,450 rpm for three turns | The Pico, with its own sensor |
| The two speed sensors disagree, or one goes quiet | `spin.py` |
| Computer crashes or is unplugged | The Pico after 1 second. The motor controller also lets go after half a second, so the disc coasts |
| Pico program freezes | It restarts within about 1 second, with the relay off |
| Motor fault, high voltage or speed not reached in time | `spin.py` |

None of this stops the disc at once. With power cut, it coasts. **Keep the lid shut until it has fully stopped.**

The switch test runs at 300 rpm, so it doesn't prove the cut-off at full speed.

It also can't detect a relay whose contacts have stuck closed. The switch test can, so repeat it before each day's work.

## Wiring

Do all wiring with everything unplugged.

| Pico pin | Goes to |
|---|---|
| GP2 | Mark sensor's digital output |
| GP3 | Flash transistor's gate, through 100 Ω |
| GP4 | Relay transistor's gate, through 100 Ω |
| GP5 | Lid loop, through the two resistors below |
| 3V3 | Mark sensor's power. Not 5 V, which would damage the Pico |
| VBUS (5 V) | Lid loop and flash LED |
| GND | Everything's ground |

Both transistors need to switch fully on at 3.3 V or less, such as the AO3400A. Give each a 10 kΩ resistor from gate to ground, so it stays off while the Pico starts.

**Lid loop.** Connect these in a line:

```
VBUS ── stop button ── lid switch ──┬── relay coil ── relay transistor ── GND
                                    │
                                    └── 10 kΩ ──┬── GP5
                                                └── 15 kΩ ── GND
```

- The stop button opens the loop when pressed. The lid switch closes it only when the lid is shut.
- Use a 5 V relay with a coil under 100 mA and contacts rated for at least 5 A at 30 V DC.
- Put a diode such as a 1N4007 across the coil, with its stripe toward the lid switch.

**Motor power.** Connect these in a line:

```
24 V supply + ── 3 A slow fuse ── 5 Ω inrush limiter ── relay contacts (normally open) ── controller +
```

Don't leave out the inrush limiter, an NTC type rated for at least 3 A. Connecting power suddenly can damage the motor controller, and its maker [warns against it](https://mjbots.github.io/moteus/guides/electrical-setup/). For the same reason, never plug or unplug the controller's power connector while the supply is on.

**24 V negative.** Run it straight from the supply to the controller, in thick wire. Keep it off the solder board. If it comes loose, motor current can flow through the USB adapter and into your computer.

**Lid switches.** Use two in series, on different edges. One jammed lever would look like a closed lid.

**Inrush limiter.** It passes about 29 W at most while cold. If the motor can't reach speed, check the logged voltage before you change anything. Leave a few minutes between power-ups so it can cool. A cold limiter also means the 3 A fuse is slow to blow, so treat the fuse as a backup.

**Flash.** VBUS, then a 2.7 Ω 3 W resistor, a 3 W white LED rated for at least 700 mA, the flash transistor, and GND. Put a 470 µF capacitor (10 V or more) between VBUS and GND, close to the LED. Those values keep the LED within its rating even if it gets stuck on, as long as you fit a heatsink. A stuck LED would draw about 0.8 A in all, more than an ordinary USB port allows, so use a powered hub or a charger-rated port.

**Mark.** Paint the hub matt black and add one reflective stripe about 4 mm wide. Aim the sensor at it.

## Set up

1. Install [MicroPython](https://micropython.org/download/RPI_PICO/) on the Pico.
2. Copy both files to it:

   ```bash
   pip install mpremote
   mpremote cp rig/pico/rig_core.py rig/pico/main.py : + reset
   ```

3. Install the computer's side:

   ```bash
   pip install -r rig/requirements.txt
   ```

4. Calibrate the motor once, following the [moteus docs](https://mjbots.github.io/moteus/). Use a bare hub with no disc.
5. Find the Pico's port. It looks like `/dev/cu.usbmodem…` on a Mac, `/dev/ttyACM0` on Linux or `COM5` on Windows.

To copy new files after a run, unplug the Pico and plug it back in first. Its freeze protection can't be turned off once a run has started.

## First runs, in this order

Use your own port in place of `/dev/ttyACM0`. The script asks you to type `spin` before anything moves.

1. **Switch test, no disc.** Trip the lid switch 10 times and the stop button 10 times. Every run must say PASS, and you must see the motor lose power.

   ```bash
   python3 rig/spin.py switch --port /dev/ttyACM0
   ```

2. **Speed test, plain disc.** Every speed must be within 1%.

   ```bash
   python3 rig/spin.py accuracy --port /dev/ttyACM0
   ```

3. **Proof spin, every new disc, empty.** Two minutes at 3,300 rpm. Then look for cracks.

   ```bash
   python3 rig/spin.py proof --port /dev/ttyACM0
   ```

After that, use `neck-hold`, `neck-steps`, `siphon`, `measure` and `plasma` for tests 3 to 5. Press Ctrl-C to slow down and stop early. For an emergency, press the stop button.

## Seeing the disc

- `--phase 90` turns the frozen picture by 90 degrees. It goes from 0 to 330.
- `--flash 20` makes a longer, brighter flash. At 3,000 rpm, 10 µs blurs the outer channels by about 0.1 mm, and 20 µs doubles that.
- Set the camera's exposure by hand, long enough to catch at least one flash: 1/30 second works above 1,800 rpm, and 300 rpm needs 1/5 second.
- If you see bright bands, use an exposure that's a whole number of turns, such as 1/25 second at 3,000 rpm. Block out room light.
- The picture drifts while the speed is changing. That's expected.

Each run saves a log in `runs/`, with the target speed, both measured speeds, torque and voltage 10 or more times a second.

## If the motor is too slow

The script limits torque to 0.15 N·m. That's a guess, since we don't know your hub's weight. If it says it couldn't reach a speed, check for rubbing first, then raise `MAX_TORQUE` in small steps. Don't raise the speed limits.

## Run the tests

```bash
pip install -r rig/requirements.txt pytest rp2040-pio-emulator
python3 -m pytest rig/tests
```

They run the Pico's real flash code in an emulator, then run every recipe on a pretend rig and break it on purpose: open lid, runaway motor, lost sensor, dead controller and more.
