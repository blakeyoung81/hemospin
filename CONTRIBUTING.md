# How to help

Open an issue before starting anything big, so two people don't do the same work. Say what you found, how you found it, and how sure you are.

## No lab, no money

- **Check the valve formulas.** Run `python3 calc/valve_speeds.py`, then try to prove it wrong. The three necks' opening ranges overlap. Will they behave differently enough to compare?
- **Simulate the plasma lane.** Any two-phase flow tool, such as OpenFOAM, on `test-disc.step`.
- **Redraw the disc** in FreeCAD, CadQuery or OpenSCAD, so nobody needs our tool to change it.
- **Read the papers in full.** Several sources in [DESIGN.md](docs/DESIGN.md#sources) were read only as summaries. Tell us where we got one wrong.
- **Search patents** on spinning-disc blood tests, and tell us what is still protected.

## Some skill needed

- **Strobe firmware** for a Raspberry Pi Pico: one 10 µs flash per turn, always at the same angle. Timing should vary by less than 10 µs, so use the Pico's PIO hardware instead of a normal interrupt.
- **Motor script** that runs the speed steps in [BUILD.md](docs/BUILD.md) and logs the real speed.
- **Photo measuring tool** that finds the liquid in a pocket and reports its volume.
- **Circuit board** for the reader: motor, heater, LEDs, camera and safety switches.

## A workshop or lab

- **Get a milling quote** and post the price, lead time and narrowest channel the shop can hold.
- **Do test 2, the coatings.** It needs no spinner, only acrylic scraps, coatings and a camera.
- **Build the rig** and post everything, above all the failures.

## Sharing results

Post raw photos and every run, including the bad ones. Don't drop outliers without saying so. Never post anyone's health information, and don't send results from human blood.

By contributing, you agree that your work is shared under this project's licenses.
