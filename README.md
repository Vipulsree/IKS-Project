# Vibration and sound characteristics of Indian bowed stringed instruments

An Indian Knowledge Systems project: a mathematical model, a numerical solver
and a set of computer experiments on the bowed instruments of the Indian
tradition — **sarangi, dilruba, esraj, sarinda, ravanahatha, chikara** — with
the **Carnatic violin** for comparison.

## Start here

| If you want to… | Open |
|---|---|
| Understand the project in plain language, and prepare for questions | `report/IKS_Project_Explained.pdf` |
| Read or submit the full report | `report/IKS_Project_Report.pdf` (or the editable `.docx`) |
| Present the project in the RVCE review format | `report/IKS_Project_Presentation_RVCE.pptx` (33 slides, speaker notes, sound files embedded) |
| Present a shorter version in its own design | `report/IKS_Project_Presentation.pptx` (19 slides) |
| Hear the results | `outputs/audio/demo_all_instruments.wav` |
| See the figures | `outputs/figures/` |
| Check a number quoted in the report | `outputs/data/` |

## Running it

```bash
pip install -r requirements.txt
python scripts/run_all.py
```

This runs all eleven experiments and regenerates every figure, table and sound
file. It takes about fifteen minutes with the computer at full performance; in
a power-saving or "silent" mode the processor is throttled and the same run
can take hours, so switch to a balanced or performance mode first. The results
are repeatable. A single experiment
can be run by number, for example:

```bash
python scripts/run_all.py 03_
```

Experiment 2 writes the bowing conditions that experiments 3 and 6 to 8 read,
so it must have been run once before them.

To rebuild the report documents from `report/sections/`:

```bash
python report/make_tables.py
python report/build_report.py
python report/build_report.py report/PROJECT_EXPLAINED.md IKS_Project_Explained
python report/make_slides.py
python report/make_slides_rvce.py
```

The slides read every number they show from `outputs/data/`, so rebuilding
them after a run keeps them in step with the report. On Windows with
PowerPoint installed, `make_slides.py` also embeds the sound files; elsewhere
the slides name the files instead.

## What is in the folder

| Path | Contents |
|---|---|
| `src/iks_bowed/` | The model: strings, bow, finite-difference solver, body, sympathetic strings, the seven instruments, analysis and figures |
| `scripts/` | The eleven numbered experiments and `run_all.py` |
| `outputs/figures/` | Figures used in the report |
| `outputs/data/` | The data behind every number in the report |
| `outputs/audio/` | A sound file for each of the eighteen strings, and demonstrations |
| `report/sections/` | The report, one file per chapter |
| `report/REPORT.md` | The assembled report (generated; do not edit) |
| `report/PROJECT_EXPLAINED.md` | The plain-language guide |
| `report/make_slides.py` | Builds the presentation from the figures and data |
| `report/make_slides_rvce.py` | Builds the presentation in the RVCE review format, from `report/template/rvce_base.pptx` |

## The experiments

| No. | Program | Question |
|---|---|---|
| 0 | `00_parameters.py` | What are the instruments made of, and are the values physically plausible? |
| 1 | `01_validation.py` | Is the solver correct? What does bowing do to a stiff string's overtones? |
| 2 | `02_bow_calibration.py` | Where, and how hard, can each string be bowed? |
| 3 | `03_helmholtz.py` | How does a bowed string move? |
| 4 | `04_schelleng.py` | Does Raman's inverse-square law for bow force hold? |
| 5 | `05_body.py` | How does a skin belly differ from a wooden box? |
| 6 | `06_synthesis.py` | How do the rendered notes of the instruments compare? |
| 7 | `07_tarab.py` | What do the sympathetic strings contribute? |
| 8 | `08_gamaka.py` | Can the model slide continuously between notes? |
| 9 | `09_stiffness.py` | How does string stiffness limit where a string can be bowed? |
| 10 | `10_audio_check.py` | Are the sound files technically sound? |

## Where the numbers come from

No laboratory measurements were made. The sarangi is specified from Joep Bor's
monograph *The Voice of the Sarangi* (1986–87); the material constants of gut
and of goat skin come from published measurements. Cavity volumes, damping,
the strength of each body resonance, the coupling of the sympathetic strings
and the bowing speed are estimates. Every value in
`src/iks_bowed/instruments.py` is tagged `[S]` sourced, `[D]` derived or `[E]`
estimate, and Section 3.4 of the report summarises which conclusions rest on
which.
