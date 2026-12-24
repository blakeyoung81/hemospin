# How it works

This is a design, not a tested device. Numbers marked "we calculated" come from hand formulas.

![Every part of the reader pulled apart](../fig-exploded.jpg)

## The idea

Clinics already use two kinds of small machine. One spins about 100 µL of blood in a disc and reads color changes. The other photographs blood cells and counts them. This design puts both in one box and tries to make it cheap enough for a home.

**Does it need a centrifuge?** Yes, but not a separate one. Red cells get in the way of cholesterol, liver and kidney tests, so the disc spins at 4,000 rpm to separate them.

![The disc from above](../fig-disc.jpg)

Blood goes in under the green seal. Plasma separates at the upper left (yellow), mixes in the large chamber, then fills the wells at the rim. Each well holds a dried chemical that turns a color.

## One run, about 16 minutes

| Step | Disc speed | Time |
|---|---|---|
| Lock the lid, warm up, read the disc code, mix the cell sample | Rocking, under 300 rpm | 0:40 |
| Fill the two cell windows | 500 rpm | 0:10 |
| Let cells settle, then count them | Stopped, about 40 photos | 3:00 |
| Measure out the blood; extra spills over | 2,400 rpm | 0:20 |
| Separate plasma from cells | 4,000 rpm | 5:00 |
| Slow down so the siphons fill | Under 300 rpm | 0:20 |
| Mix by speeding up and slowing down | 1,500 to 3,000 rpm | 1:00 |
| Stop so the last siphon fills | Stopped | 0:10 |
| Fill the 22 plasma wells | 3,000 rpm | 0:20 |
| React at 37 °C and read colors | 1,000 rpm | 5:00 |

The 500 rpm step is probably too fast. See [known problems](#known-problems).

## What it aims to measure

29 results from one disc, counting the calculated ones.

- **Blood count:** Hemoglobin, Hematocrit, Red cell count, Red cell size (MCV) (calculated), Hemoglobin per cell (MCH) (calculated), Hemoglobin density (MCHC) (calculated), Red cell variety (RDW), White cells, Neutrophils, Lymphocytes, Monocytes, Platelets
- **Sugar:** Glucose (fasting), HbA1c
- **Cholesterol:** Total cholesterol, LDL (calculated), HDL, Non-HDL (calculated), Triglycerides
- **Liver:** ALT, AST, ALP, Bilirubin, Albumin
- **Kidney:** Creatinine, Kidney function (eGFR) (calculated), Urea nitrogen (BUN), Uric acid
- **Inflammation:** CRP

**What it should refuse to report:** potassium (squeezing a finger bursts red cells, which leak it), thyroid, heart attack and clotting tests, cancer, named infections, vitamins, hormones, genetics and blood type.

It should also give no result when there's too little blood, a clot or bubble, pink plasma, a failed control well, an expired disc, or two measurements that disagree.

## What's proven, and what isn't

| Idea | What others have shown | What we still have to prove |
|---|---|---|
| Chemistry on a spinning disc | The Piccolo Xpress clinic analyzer does it with about 100 µL, in about 12 minutes | The same accuracy with cheap LEDs and a $15 disc |
| Blood count by camera | HemoScreen is FDA cleared for a full count from 40 µL. Monocytes and basophils were its weak spots | That a low-cost lens is sharp enough |
| Glowing stain for white cells | LeukoScope caught five of six abnormal neutrophil counts | Missing one in six isn't good enough |
| Finger-prick chemistry | HbA1c, creatinine and lipids came out close to vein blood. One study found ALT off by 10.6% | Every test, on our own disc. We found no finger-prick evidence for CRP |
| Pooling drops | Single drops vary a lot. Six to nine gave steady results | Whether five larger drops are enough |

## New ideas here

We haven't searched patents, so some may already belong to someone.

- **Freeze the spin with light.** An LED flashes for a few millionths of a second at the same angle every turn, so a cheap camera can watch the blood separate.
- **Measure red cells twice.** The camera counts them, and separately measures how much space the packed cells fill. If the two disagree, there's no result.
- **One camera, many jobs.** It counts cells, measures the packed layer, reads the disc's code and checks the fill.
- **Learn your normal.** The app keeps your own history on your phone.

## Known problems

- **A valve may open too early.** We calculated that the neck holding blood back opens at 400 to 720 rpm, but the run spins at 500 rpm before it should. The [first bench test](BUILD.md) checks this.
- **Stops and siphons rely on coatings**, and the speeds at which they open are close together.
- **The diluent pouch may not burst.** Published pouches need at least 20 kPa. Ours sees about 14.
- **The counting window must be exact.** A depth error of 0.02 mm shifts the count by 20%. Dried counting beads should correct for it.
- **The color beam is too wide:** about 2.3 mm entering a 1.9 mm well.
- **Nobody has tested what happens if a disc breaks.** At full speed it holds about 2 joules.
- **There's no circuit layout, firmware or trained cell counter.**

The analyzer's 3D model still has the original neck. The [test disc](../bench-test/disc) is newer.

## What it might cost

Our estimates, not supplier quotes.

**Reader: about $90 each at 10,000 units.** One hand-built prototype would take about $400 in parts.

| Part | Cost |
|---|---|
| Lens, focus motor, LEDs, two filters | $15.50 |
| Assembly, test, calibration | $12.00 |
| Assembled main board | $11.50 |
| Spindle motor, encoder, driver | $8.00 |
| Camera sensor | $8.00 |
| Housing, window, light ring | $8.00 |
| Color reader | $6.00 |
| Microscope sled | $5.00 |
| USB-C power supply | $5.00 |
| Heater, sensor, thermal cut-off | $3.00 |
| Lid latch and safety switches | $3.00 |
| Box and guide | $3.00 |
| Screws, gasket, feet | $2.00 |

**Disc: about $7.70 each at 100,000 units.**

| Part | Cost |
|---|---|
| Dried chemicals, 24 wells | $3.00 |
| Molded disc halves, bonded | $1.50 |
| Batch calibration and checks | $1.20 |
| Coatings, EDTA and heparin | $0.60 |
| Diluent pouch, foil bag | $0.60 |
| Stain, counting beads, 1 µL tip | $0.40 |
| Lancets, wipe, bandage | $0.40 |

These leave out molds, clinical studies and FDA work. The biggest cost risk is the microscope: one published low-cost design still came to about $613 at 10,000 units.

## Sources

Researched December 23, 2026. We read several only as summaries or abstracts, so check the full text before building on a figure.

- [Piccolo Xpress disc: volume, size and time](https://www.accessdata.fda.gov/cdrh_docs/reviews/K200865.pdf). FDA review and maker pages.
- [How a spinning blood disc measures and mixes, 8 cm rotor](https://pmc.ncbi.nlm.nih.gov/articles/PMC2548073). Schembri and others, search summary only.
- [Siphons that measure plasma on a spinning disc](https://patents.google.com/patent/US6235531). US patent, search summary only.
- [Pouches that burst open on a spinning disc](https://pubs.rsc.org/en/Content/ArticleLanding/2013/LC/C3LC50404B). Lab on a Chip, 2013, abstract only.
- [HemoScreen: FDA review of the finger-prick blood count](https://www.accessdata.fda.gov/cdrh_docs/reviews/K180020.pdf). FDA.
- [HemoScreen compared with a lab analyzer, 100 samples](https://pmc.ncbi.nlm.nih.gov/articles/PMC7798949). PMC.
- [LeukoScope: white cells from a finger prick](https://pubs.rsc.org/en/content/articlehtml/2019/ra/c9ra06433h). RSC Advances, 2019.
- [Low-cost plastic microscope: optics and $613 cost estimate](https://pmc.ncbi.nlm.nih.gov/articles/PMC4646550). Biomedical Optics Express, 2015.
- [Results vary from drop to drop](https://www.eurekalert.org/news-releases/650983). Rice University, 2015.
- [Finger-prick and vein blood compared for 34 tests](https://www.degruyterbrill.com/document/doi/10.1515/cclm-2024-0812/html). CCLM, abstract only.
- [Capillary device compared with a blood draw](https://becarispublishing.com/doi/10.57264/jpc-2026-0009). Search summary only.
- [Capillary blood and liver tests](https://academic.oup.com/jalm/article/8/3/535/6931879). JALM, search summary only.
- [Whole-blood chemistry on a disc](https://pubs.rsc.org/en/content/articlehtml/2011/lc/c0lc00205d). Lab on a Chip, 2011, abstract only.
- [Truvian adds a full blood count to its clinic analyzer](https://www.businesswire.com/news/home/20260121354762/en/Truvian-Health-Receives-another-FDA-Clearance-for-Complete-Blood-Count-CBC-on-TruVerus). January 2026.
- [Lipid disc retail price](https://www.vitalitymedical.com/piccolo-xpress-lipid-panel-quantitative-test-analyzer-discs.html). Vitality Medical.
- [Main chip price](https://www.lcsc.com/product-detail/C2913202.html). LCSC.
- [Camera board price](https://www.waveshare.com/product/modules/ov5640-camera-board-c.htm). Waveshare.
- [Molded cartridge cost estimate](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11946035). US patent, a different device.
- [Home-use tests and lab waiver rules](https://www.fda.gov/medical-devices/vitro-diagnostics/home-use-tests). FDA.
- [Glucose meter accuracy limits](https://pmc.ncbi.nlm.nih.gov/articles/PMC7753858). PMC.
