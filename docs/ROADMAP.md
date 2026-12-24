# From drawing to real device

Seven stages. Each one has to pass before the next is worth paying for. If a stage can't pass, say so publicly and change the design.

| Stage | Question | Rough cost | Who you need |
|---|---|---|---|
| [1. Plasma disc](#1-make-the-disc-work) | Can spin speed alone measure out clear plasma? | About $1,660 | One careful builder |
| [2. Three tests](#2-get-three-tests-right) | Can cheap LEDs read glucose, cholesterol and hemoglobin? | Not priced yet | Someone with lab chemistry experience |
| [3. Cell counting](#3-count-cells-with-a-cheap-lens) | Can a low-cost lens count blood cells? | Not priced yet | Optics and image software |
| [4. One reader](#4-put-it-in-one-box) | Does it all work in one box, safely? | About $400 in parts per prototype, plus discs | Electronics, firmware, mechanical |
| [5. Blind trials](#5-try-to-prove-it-wrong) | Does it hold up when nobody knows the answers? | Not priced yet | An independent lab |
| [6. People](#6-test-it-on-people-with-proper-oversight) | Do finger-prick results match a normal blood draw? | Get quotes | A clinical lab and an ethics board |
| [7. Clearance](#7-get-it-cleared-and-made) | Is it safe and accurate enough to sell? | FDA fee below, plus studies and molds | Regulatory and manufacturing experts |

## 1. Make the disc work

Follow [BUILD.md](BUILD.md). It starts with a water test for about $1,185 to $2,225, then $690 to $1,870 for pig blood, and $75 for an optional pouch test. [PARTS.md](PARTS.md) has every price.

**Passes when** 30 lanes out of 30 deliver 23.75 to 26.25 µL of clear plasma.

**If coated valves fail twice,** switch to siphons driven by trapped air, or wax plugs melted by a heater.

## 2. Get three tests right

Start on the bench, not on the disc. Chemistry problems are easier to see in an ordinary lab plate.

1. Buy standard color kits for glucose, cholesterol and hemoglobin.
2. Run them at the disc's real conditions: diluted ten times, 10 µL, through 3.5 mm of liquid.
3. Use control fluids with known values, sold for checking lab machines. Many are made from human blood, so handle them in a proper lab.
4. Read each sample twice: once with a lab plate reader, once with cheap LEDs and a light sensor.
5. Then dry the chemicals into wells, and check them again after a day, a week and a month.

**Passes when** 95% of readings are within 15% of the lab reader and 99% within 20%. That's the FDA's published goal for home glucose meters. Some tests, such as HbA1c, need tighter limits.

Add a new test only after the last one passes.

## 3. Count cells with a cheap lens

1. Start with an open design, such as the [OpenFlexure Microscope](https://openflexure.org/projects/microscope/). It is 3D-printed and has an optional fluorescence add-on.
2. Count fluorescent beads of a known number. This tests the lens and the window depth without any blood.
3. Move to stained animal blood, then to blood-count control fluid in a proper lab.
4. Swap in the cheap camera and plastic lens, and measure what gets worse.

**Passes when** white cell counts are within 15% of a lab analyzer.

## 4. Put it in one box

1. Design the circuit: motor, heater, LEDs, camera, and safety switches that work even if the software crashes.
2. Build one reader that spins, warms, photographs and reads a disc by itself.
3. Have a qualified engineer break discs on purpose at full speed, inside a proper test enclosure. Nobody uses the reader with an open room around it until the wall holds.
4. Make the software refuse to answer when a check fails. Test this harder than anything else.

**Passes when** it finishes 50 runs in a row without help, and every deliberately bad disc gets "no result."

## 5. Try to prove it wrong

Give an independent lab coded samples. They keep the answers until your results are locked in. Include bad samples: burst cells, clots, too little blood, expired discs, a hot room and a cold one.

Publish everything, including the misses. Theranos hid that its tests didn't work. This project's best protection is making that impossible.

## 6. Test it on people, with proper oversight

Don't start this alone, and don't start by testing yourself or friends.

1. Partner with a clinical lab or university hospital.
2. Get approval from an ethics board (an IRB) before collecting any samples.
3. Take a finger prick and a normal blood draw from the same person at the same visit. Compare them.
4. Don't use the device's results for anyone's care.

In the US, some studies of diagnostic devices are [exempt from the fuller device-study rules](https://www.law.cornell.edu/cfr/text/21/812.2). Among the conditions, sampling can't carry significant risk, and results can't be used as a diagnosis without confirmation by an established test. Let the IRB and a regulatory expert decide whether yours qualifies.

## 7. Get it cleared and made

You can't sell this for home use in the US without FDA clearance or approval.

1. **Ask early.** FDA's [Q-Submission program](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/requests-feedback-and-meetings-medical-device-submissions-q-submission-program) lets you get written feedback or a meeting before you spend money on studies.
2. **Start narrow.** A few tests that already have cleared home or clinic versions will be easier to defend than 30.
3. **Budget the fee.** For October 2026 to September 2027, [FDA lists](https://www.fda.gov/industry/fda-user-fee-programs/medical-device-user-fee-amendments-mdufa-fees):

   | Application | Standard | Qualified small business |
   |---|---|---|
   | 510(k), for something like an existing device | $28,653 | $7,163 |
   | De Novo, for a new low-to-moderate-risk type | $191,020 | $47,755 |

4. **Home use covers the lab rules.** Tests cleared for home use are [automatically "waived"](https://www.fda.gov/medical-devices/ivd-regulatory-assistance/clia-waiver-application), so users need no lab certificate.
5. **Move from milling to molding.** Pay for molds only when the disc's shape has stopped changing.

Other countries have their own rules.

## Shortcuts worth considering

- **Ship the disc first, as a lab tool.** A disc that makes 25 µL of clear plasma could help researchers by itself, with no health claims. That's far simpler than the full analyzer. Check the labeling rules first.
- **Drop the microscope from version one.** It's the biggest cost risk. A chemistry-only reader could still cover sugar, cholesterol, liver and kidney tests.
- **Don't start from zero.** Someone has already shared files for a [disc spinner and camera](https://data.mendeley.com/datasets/5rrc89f2kj).

## Three ways to run it

- **Volunteers.** Good for stages 1 to 3. Cheap and open, but slow. Works best if several people build the same rig and compare.
- **A university lab.** Good for stages 2 to 6. They have the equipment, safety approval and access to an ethics board. A student project on stage 1 is an easy first ask.
- **A company or nonprofit.** Needed for stage 7, since someone has to be legally responsible for the product. The license lets a company sell this, as long as it shares its design changes.

## Paying for it

- **Stage 1** is small enough to split among friends or cover through a makerspace.
- **SBIR and STTR grants** fund small US companies doing research. Congress [renewed them through September 2031](https://www.crowell.com/en/insights/client-alerts/sbirsttr-programs-reauthorized-after-six-month-lapse). Bring stage 1 data.
- **NIH's point-of-care network** (POCTRN) funds this kind of device. Its [2026 round](https://www.gaits.org/web/poctrn/solicitation-2026) closed on May 1, 2026. Watch for the next one.

## Do these this week

1. Send the [quote request](../bench-test/disc/quote-request.txt) to three milling shops.
2. Test the coatings on acrylic scraps ([test 2](BUILD.md#test-2-the-coatings-work)). No spinner needed.
3. Ask one engineer to check the [valve formulas](../calc/valve_speeds.py) and the shield.
4. Email one university microfluidics lab and ask what they'd change.
