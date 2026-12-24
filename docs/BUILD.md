# Build the first test

**The question:** can a spinning disc turn a loose amount of blood into 25 µL of clear plasma, using only speed? If it can't, nothing else in this project matters, so it comes first.

Nobody has built this rig yet. These are our best instructions, not proven ones. Read [SAFETY.md](../SAFETY.md) first. No human blood.

**Cost:** about $745 for tests 1 to 4, then about $840 for test 5. **Time:** about seven weeks, mostly waiting for discs.

## What you'll make

![The three-lane test disc is a simpler cousin of this full disc](../fig-disc.jpg)

*This is the full disc. The [test disc](../bench-test/disc/test-disc.stl) copies only its plasma lane, three times.*

Each lane works like this:

1. Blood sits in an **inlet** near the center. A narrow, water-repellent **neck** holds it there.
2. Speed up and the blood breaks through into a **chamber**. Extra blood spills into a **waste** pocket, so what's left is always the same amount.
3. Spin fast and the red cells pack toward the rim. Clear plasma stays nearer the center.
4. Slow down and a water-attracting channel, the **siphon**, fills by itself. Speed up again and it carries 25 µL of plasma into a **measuring pocket**.

The lanes are the same except for the neck: 0.50 mm (one dot), 0.35 mm (two dots) and 0.20 mm (three dots).

## Shopping list

Prices are from December 2026, before tax and shipping. "Listed" means we saw it on a seller's page. The rest are estimates.

**Buy first, for tests 1 to 4: about $745**

| Item | What to get | Price | |
|---|---|---|---|
| Motor and controller | mjbots [moteus-c1 developer kit](https://mjbots.com/products/moteus-c1-developer-kit) | $149 | Listed, but sold out on December 24 |
| Shield | Stainless pot with walls at least 1 mm thick, 6 mm polycarbonate lid, bolts, two latches | $70 | Estimate |
| Cut-off | Lid switch, emergency stop button, 5 V relay, 5 Ω inrush limiter, 3 A fuse | $20 | Estimate |
| Disc mount | 15 mm hub with a screw-down clamp, printed or turned | $15 | Estimate |
| Flash | Raspberry Pi Pico, reflective sensor, bright white LED, driver | $30 | Estimate |
| Camera | USB camera with manual exposure, close-up lens | $60 | Estimate |
| Discs | 4 test discs and 2 plain ones | $210 | Estimate, the biggest unknown |
| Lid film | Clear adhesive film for lab plates, small roller | $35 | Estimate |
| Coatings and dye | PVA powder, fluoropolymer water-repellent coating, Tween 20, food dye | $50 | Estimate |
| Pipette | 10 to 100 µL, with tips | $45 | Part listed |
| Scale | Reads to 1 mg | $25 | Estimate |
| Protection | Goggles, face shield, gloves, coat | $35 | Estimate |

**Buy only after test 4 passes: about $840**

| Item | What to get | Price | |
|---|---|---|---|
| Ten more discs | With the neck width that worked best | $500 | Estimate |
| Pig blood | 100 mL with K2 EDTA so it doesn't clot (Lampire 7204907) | $102 | Listed |
| Cold shipping | Timed to arrive the day before | $60 | Estimate |
| Microscope | 400x, with a cell counting slide | $150 | Estimate |
| Cleanup | Bleach, pads, sealed waste bags | $30 | Estimate |

**If the motor kit is still sold out,** you can buy its parts separately: a moteus-c1 controller ($69), an mj5208 motor, an mjcanfd-usb-1x adapter and a 24 V supply. We haven't priced the full set. The software only works with moteus controllers.

**To spend less:** use a makerspace mill for the discs, borrow the microscope, or look at an existing open design. One research group shared files for a [disc spinner and camera](https://data.mendeley.com/datasets/5rrc89f2kj) that they say costs about €350 to make. We haven't checked whether it fits this disc or reaches these speeds.

## Step 1. Order the discs

They take longest, so order first.

1. Send a shop [`test-disc.step`](../bench-test/disc/test-disc.step), the [drawing](../bench-test/disc/test-disc-drawing.pdf) and the [quote request](../bench-test/disc/quote-request.txt).
2. Ask two or three shops. The hard parts are the 0.20 mm neck and the ±0.02 mm limits.
3. If nobody can mill 0.20 mm, ask for their narrowest and tell us.
4. When the discs arrive, check that each neck mouth is square and sharp. A rounded mouth leaks.

## Step 2. Build the spinner

1. Bolt the motor to the bottom of the pot, on a stiff plate. Everything that spins stays below the rim.
2. Make the hub: a 15.0 mm post for the disc's 15.10 mm hole, with a flat shoulder and a screw-down clamp. Keep the clamp under 19 mm across, since the channels start just past that.
3. Bolt on the polycarbonate lid with two latches.
4. Wire the lid switch, stop button and relay as shown in the [wiring guide](../rig/README.md#wiring). Opening the lid, pressing stop or breaking a wire must all cut motor power. Closing the lid again must not bring it back.
5. Point the camera down through the lid. Mount the LED beside it.
6. Put a small reflective mark on the hub. The sensor sees it once per turn, and the Pico fires a 10 µs flash each time, so the disc looks frozen.
7. Install the [rig software](../rig/README.md#set-up). It has only been tested in simulation, so follow its first-run order.

The software sets the controller's speed limit before every run, and the Pico cuts power by itself above 3,450 rpm. The controller works in turns per second:

| rpm | 300 | 350 | 500 | 1,500 | 2,400 | 3,000 | 3,300 |
|---|---|---|---|---|---|---|---|
| Turns per second | 5 | 5.83 | 8.33 | 25 | 40 | 50 | 55 |

## Step 3. Coat and seal a disc

The coating recipe is a starting guess. Practice on acrylic scraps, and check that nothing you use clouds or cracks them.

1. Wash the disc with water and a little dish soap. Rinse and air-dry. No alcohol.
2. Cover the three necks with small bits of tape.
3. Wet the channels with PVA dissolved in water, about 1 to 2% by weight. Drain and dry. Repeat once or twice.
4. Remove the tape. Under magnification, touch a tiny amount of water-repellent coating into each neck. It is only about 0.6 mm long, so use a fine needle. Keep the coating out of the chamber.
5. Let it cure as its label says.
6. Roll the clear film onto the channel side. Press hard around every channel. Leave the ports on the other side open.

The film is one wall of every neck. If it wets easily, a neck could open far too early: at about 230 rpm in our worst case. Choose a film that repels water.

## Step 4. Run the five tests

Each test names its command, such as `accuracy`. Run it with `python3 rig/spin.py accuracy --port` and your Pico's port.

Don't move on until a test passes. Film every run. Write down the disc number, lane, coating date and room temperature.

### Test 1. The spinner is safe and accurate

1. With no disc fitted, run `switch`. Trip the lid switch 10 times and the stop button 10 times. Power must cut every time.
2. Clamp in a plain disc, close the lid and run `accuracy`. It steps through 300, 500, 1,500, 2,400 and 3,000 rpm.
3. Run `proof` on every new disc while it's empty: 3,300 rpm for 2 minutes. Then look for cracks.

**Pass:** speed within 1% at every step, both switches cut power 10 times out of 10, a 0.25 mm line stays readable at 3,000 rpm, and nothing visibly wobbles.

### Test 2. The coatings work

1. Put a small water drop on each coated surface and on the sticky side of the film.
2. Photograph it from the side and measure the angle where the drop meets the surface.
3. Repeat after 1 day and 7 days.

**Pass, on all three days:** below 40° on PVA, above 105° on the necks and above 100° on the film.

### Test 3. The neck and siphon obey the speed

1. Turn the disc film side down. Load the same amount of dyed water into all three lanes through the ports on top.
2. Run `neck-hold`: 350 rpm for a minute. Then run `neck-steps`, which raises the speed by 50 rpm every 10 seconds. Note when each neck opens.
3. Run `siphon`: 1,500 rpm for a minute, then 300. Note when the siphon fills.
4. Do 10 runs of each neck width. Rinse, dry and check the coating between runs.

We expect these opening speeds, in rpm, across loads of 80 to 98 µL:

| Neck | Dyed water | Blood |
|---|---|---|
| 0.50 mm | 521 to 916 | 444 to 781 |
| 0.35 mm | 561 to 1,024 | 479 to 874 |
| 0.20 mm | 651 to 1,256 | 556 to 1,071 |

**Pass:** at least one width stays shut at 350 rpm for a minute and opens by 1,500, in all 10 runs. The siphon holds at 1,500 and fills within 20 seconds at 300, in all 10.

### Test 4. It measures 25 µL of water

1. Check the pipette on the scale. 50 µL of water should weigh 50 mg, give or take 1.
2. Using the best neck width, load 80, 89 or 98 µL. Load the same amount in all three lanes. Do 10 runs of each. A lane needs at least 74 µL to work.
3. Run `measure`. It reaches 2,400 rpm in about a second and holds for 20, spins at 3,000 for 30 seconds, slows to 250 for 20, then returns to 1,500.
4. Photograph the pocket during the last 30 seconds.
5. Measure the liquid's area with a free tool such as [Fiji](https://fiji.sc). Set the scale from the disc's 80 mm width. The pocket is 1 mm deep, so **25 mm² is 25 µL**.

**Pass:** the average is 23.75 to 26.25 µL, results vary by 5% or less, and the amount loaded shifts the average by no more than 1.25 µL.

**Stop here and decide.** If tests 1 to 4 pass, order the pig blood and more discs. If not, fix the disc and repeat.

### Test 5. It makes clear plasma from pig blood

1. Let some blood settle overnight in the fridge. Mix the layers to make samples with about 25%, 40% and 55% red cells.
2. Run 10 lanes of each. Use every disc once.
3. Load 89 µL and run `plasma`: 2,400 rpm for 20 seconds, 3,000 for 12 minutes, then 250 for 20 seconds.
4. When it returns to 1,500 rpm, photograph the pocket.
5. Count leftover red cells under the microscope. Compare the color with plasma that settled on its own.

**Pass:** all 30 lanes deliver 23.75 to 26.25 µL, fewer than 0.2% of the red cells remain, and the plasma is no redder than the settled sample.

Thirty out of 30 would mean the true success rate is very likely at least 90%. It would not prove any blood test, the dried chemicals, cell counting or human blood.

## If a test fails

| What you see | Likely cause | Try next |
|---|---|---|
| Neck opens below 350 rpm | Weak coating, wettable film or neck too wide | Recoat, try a more water-repellent film, then a narrower neck. If that fails, a wax plug melted by a heater |
| Neck stays shut past 1,500 rpm | Coating spread too far, or a burr | Check under the microscope, then widen the neck |
| Siphon won't fill at 300 rpm | PVA too thin, or the film repels water there | Coat the film above the siphon too |
| Siphon fills during the speed-up | Neck opens while the siphon can still fill | Speed up faster, or move the top of the siphon closer to the center |
| Volume changes with the amount loaded | Overflow too slow or partly blocked | Spin longer at 2,400 rpm, then widen the overflow |
| Pink plasma | Broken red cells, or old blood | Use blood under a week old. Look for sharp edges in the neck |
| Red cells in the pocket | Siphon mouth too close to the cell layer | Spin longer, then make the cell trap bigger |
| Two redesigns fail test 3 | Coated valves aren't reliable enough | Drop them. Use siphons driven by trapped air, which depend less on coatings |

## Then share it

Open an issue with your photos, numbers and failures. A clear failure is as useful as a pass. Next: [the roadmap](ROADMAP.md).
