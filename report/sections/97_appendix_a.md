## Appendix A. Reproducing the work

Everything in this report can be regenerated from the accompanying files. The programs are written in Python and need only the packages NumPy, SciPy and Matplotlib.

```
pip install -r requirements.txt
python scripts/run_all.py
```

The complete run takes about fifteen minutes on a laptop computer working at full performance, and much longer if the computer is in a power-saving mode. The results are fully repeatable: the same commands give the same numbers.

### A.1 The experiments

| Program | Purpose | Section |
|---|---|---|
| `00_parameters.py` | Tables of the śrutis and of every string and body; checks that every string is physically plausible | 2.4, 3 |
| `01_validation.py` | Verification of the solver; the plucked and bowed string compared | 6, 7.2 |
| `02_bow_calibration.py` | Bowing point and bow force for every string | 7.3 |
| `03_helmholtz.py` | Motion of the bowed string | 7.1 |
| `04_schelleng.py` | Regimes against bowing point and bow force | 7.5 |
| `05_body.py` | Resonances of the skin and of the seven bodies | 7.6 |
| `06_synthesis.py` | One note on every string; the measurements compared | 7.9 |
| `07_tarab.py` | Effect of the sympathetic strings | 7.7 |
| `08_gamaka.py` | A phrase with continuous glides | 7.8 |
| `09_stiffness.py` | Effect of bending stiffness on where a string can be bowed | 7.4 |
| `10_audio_check.py` | Checks on the sound files | 7.10 |

### A.2 The model

| File | Contents |
|---|---|
| `src/iks_bowed/shruti.py` | The twenty-two śrutis, the svara positions and the scales of the rāgas |
| `src/iks_bowed/strings.py` | Properties of a string; theory of the stiff string |
| `src/iks_bowed/bow.py` | The friction law and the bow stroke |
| `src/iks_bowed/fdstring.py` | The finite-difference solver for the bowed string |
| `src/iks_bowed/resonators.py` | The skin membrane, the air cavity, the wooden body, the sympathetic strings |
| `src/iks_bowed/instruments.py` | The seven instruments, each value marked as sourced, derived or estimated |
| `src/iks_bowed/calibration.py` | Finding the bowing conditions of each string |
| `src/iks_bowed/synthesis.py` | The complete instrument; production of sound |
| `src/iks_bowed/analysis.py` | Measurement of pitch, regime, spectrum and decay |
| `src/iks_bowed/plots.py` | The figures |

### A.3 The results

| Folder | Contents |
|---|---|
| `outputs/figures/` | The thirteen computed figures of this report |
| `outputs/data/` | The data behind every number quoted, as tables |
| `outputs/audio/` | One sound file for each of the eighteen strings; the sārangī with its resonance strings free and damped; the phrase with glides; and `demo_all_instruments.wav`, which plays the first string of each instrument in turn |

The report itself is produced from the files in `report/sections/` by `python report/make_tables.py` followed by `python report/build_report.py`. The accompanying presentation is produced by `python report/make_slides.py`, which reads every number it shows from `outputs/data/`.
