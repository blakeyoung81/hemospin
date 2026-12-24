# HemoSpin

**An open-source design for a home blood analyzer that spins like a CD.**

Prick a finger, fill a clear disc with about five drops, and close the lid. The disc spins to separate the blood, runs the tests and explains the results in plain words. The goal is a $149 reader and a $15 disc, with nothing mailed to a lab.

![The reader with its lid open and a disc loaded](fig-outside.jpg)

> [!WARNING]
> **This is a design. Nobody has built it or tested it.** It can't give anyone a health result. Don't put human blood in it, including your own. Read [SAFETY.md](SAFETY.md) before you build anything that spins.

## Where it stands

| Piece | Status |
|---|---|
| Whole analyzer, 3D model | Drawn. Known faults are listed in [the design notes](docs/DESIGN.md#known-problems). |
| Plasma test disc | Drawn, with files ready for a milling shop. Not made yet. |
| Test rig | Parts list, wiring and instructions written. Not built yet. |
| Rig software | Written. Tested only in simulation. |
| Valve speeds, stress, volumes | Calculated by hand formulas. Not simulated or measured. |
| Electronics, firmware, cell counting | Not started. |
| Any blood test result | None. |

Most of this was drafted with an AI assistant. No engineer has reviewed it. If you find a mistake, that's the most useful thing you can give us.

## Start here

- **Build the first test:** [docs/BUILD.md](docs/BUILD.md). A shielded spinner and four milled discs, about $1,185 to $2,225. [Every part and price](docs/PARTS.md). It answers one question: can the disc measure out 25 µL of clear plasma using only spin speed?
- **See how it becomes real:** [docs/ROADMAP.md](docs/ROADMAP.md). Seven stages, what each has to prove, and ways to pay for it.
- **Understand the design:** [docs/DESIGN.md](docs/DESIGN.md). How it works, what's unproven, what it costs, and our sources.
- **Help:** [CONTRIBUTING.md](CONTRIBUTING.md). Several jobs need no lab and no money.

## What's in here

| Folder | Contents |
|---|---|
| [`bench-test/disc`](bench-test/disc) | Test disc: STEP file, [viewable 3D model](bench-test/disc/test-disc.stl), [drawing](bench-test/disc/test-disc-drawing.pdf), [quote request](bench-test/disc/quote-request.txt) and source |
| [`analyzer`](analyzer) | Whole analyzer: [viewable 3D model](analyzer/analyzer.stl) and the source for every part |
| [`rig`](rig) | Wiring and software for the test spinner: motor, flash and safety cut-offs |
| [`calc`](calc) | The valve and stress formulas. Run `python3 calc/valve_speeds.py` |
| [`docs`](docs) | Instructions, roadmap and design notes |
| `index.html`, `bench-test/index.html` | Illustrated versions of the design and the test plan. Download the repo and open them in a browser. |

The `.part.txt` and `.asm.txt` files are the editable source, made with the 3D Builds tool in Claude. We'd welcome a version in FreeCAD, CadQuery or OpenSCAD.

## License

Hardware files and code: [CERN-OHL-S 2.0](LICENSE). You can make, change and sell this, but if you share or sell a changed version, you must share your design files too. Words and pictures: [CC BY 4.0](LICENSE-docs).

We haven't searched patents, so parts of this may already belong to someone. Check before you sell anything.

For research use only. Not for use in diagnostic procedures.
