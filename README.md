# Monte Carlo Assessment of Operating Margin and Shutdown Risk for an SMR Hydrogen Plant

CHE-226 Programming and Data Science, NUST SCME. Monte Carlo analysis of the operating margin and shutdown risk of a steam methane reforming (SMR) hydrogen plant under volatile Pakistani RLNG and electricity tariffs.

**Submission deadline:** 31 December 2026.  
**What is submitted:** this repository (code, notebook, README, `requirements.txt`) and a **9 to 10 minute video** in which the group members show the code working and explain how it works. There is no written report or slide deck, so the notebook, this README and the video carry the explanation and the results.

**Video link:** _to add once recorded_ (see [The video](#the-video)).

## The idea in four lines

```
margin per kg   u = c_H - q_g*g - q_e*e              ($/kg)
running month   Z = m*u - F                           (m = 410,625 kg, F = fixed cost)
shut month      Z = -F                                (the fixed cost is still paid)
annual profit   P = sum of 12 months;  margin = P / (12*m*c_H)
```

| Symbol | Meaning | Unit |
|---|---|---|
| c_H | hydrogen value | $/kg |
| q_g | gas use per kg hydrogen (HHV) | MMBtu/kg |
| g | RLNG price | $/MMBtu |
| q_e | electricity use per kg hydrogen | kWh/kg |
| e | electricity price (energy charge + fuel adjustment) | $/kWh |
| m, F | output of a running month, monthly fixed cost | kg, $ |

We simulate 10,000 plausible 12-month price paths by resampling past monthly price changes (a bootstrap), apply the run-or-shut rule, and report the spread of annual profit and the number of shutdown months. Break-even gas price: g* = (c_H - q_e*e) / q_g.

## Decisions made

| Decision | Choice | Basis |
|---|---|---|
| Plant size | 15 t/day | Diesel desulphurisation demand at Attock Refinery's 12,500 barrel/day unit |
| Hydrogen value c_H | Sweep $2 to $4/kg, headline $3.00. Mark $2.65 and $2.73 on the sweep plot | Our judgment. US price $2.65/kg in Q1 2026 ([Expert Market Research](https://www.expertmarketresearch.com/price-forecast/hydrogen-price-trends), commercial source). Break-even $2.73/kg at the latest gas price |
| Decision rule | Rule B (decide on last month's notified price) as base case, Rule A as comparison | OGRA notifies prices during or after the month |
| Bootstrap | Detrended as base case, raw drift as a scenario | The 12 raw changes average +1.58% a month, about x1.21 a year |
| Electricity rate | B-3 average energy rate: Rs 27.00 from 11 Feb 2026, Rs 31 before. Range: off-peak Rs 23.67 to peak Rs 35.68 | [Dawn](https://www.dawn.com/news/1973828) |
| Exchange rate | Rs 276/USD, sensitivity case near Rs 288 | [SBP customer rates, 2 Dec 2026](https://www.sbp.org.pk/assets/document/weighted-average-customer-exchange-rates-02-Decemeber-2026.pdf): 276.06 and 276.52. [SBP one-year forward, 4 Dec 2026](https://www.sbp.org.pk/assets/document/mark-to-market-revaluation-exchange-rate-04-december-2026.pdf): 287.20 |
| Deliverable | The GitHub repository plus a 9 to 10 minute video of the group showing the code working and explaining it. No written report or slides | Confirmed by the group |
| Member numbers | Decided by the group | See the table below |

The full reasoning, the issues found in the proposal, and the sources are in [`Project Plan/CHE-226 Project Plan.pdf`](Project%20Plan/CHE-226%20Project%20Plan.pdf). The settings live in `config.py`.

## Setup

Needs Python 3.9 or newer. The code was tested with Python 3.13, numpy 2.5, pandas 3.0 and matplotlib 3.11.

```bash
git clone https://github.com/SMH-git/Programming-Data-Science-Project.git
cd Programming-Data-Science-Project
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest                 # all tests should pass
python main.py --demo            # whole pipeline on dummy electricity data (numbers are NOT results)
```

Once Member 1 has built `data/prices.csv`, run `python main.py`.

## Folder layout

```
config.py            every constant, with its unit in the comment
inputs.py            Member 1 - Muhammad Sanaullah          read and check the price table
process_model.py     Member 2 - Muhammad Hamza              gas use per kg hydrogen (q_g) and CO2
margin_model.py      Member 3 - Syed Munif Hussain          margin, run-or-shut rule, annual results, run_case()
montecarlo.py        Member 4 - Umnah Ilyas                 price paths and summary numbers
sensitivity.py       Member 5 - Muhammad Talha bin Rafaqat  sweep, tornado table, scenarios
plots.py             Member 6 - Ayesha Ahmed                figures
main.py              run the pipeline once and print the headline numbers
data/                price tables (see data/README.md)
tests/               one test file per module
notebooks/           Member 6 - Ayesha Ahmed                the final notebook
figures/  results/   generated outputs
Project Plan/        proposal, project plan, role guide and one plan per member (PDF)
```

## Who owns what

| Member | Name | Module | Branch name | Reviewer | Plan |
|---|---|---|---|---|---|
| Member 1 | Muhammad Sanaullah | `inputs.py`, `data/` | `member1-inputs` | Member 3 - Syed Munif Hussain | [PDF](Project%20Plan/Member%201%20-%20Data%20-%20inputs.pdf) |
| Member 2 | Muhammad Hamza | `process_model.py` | `member2-process` | Member 1 - Muhammad Sanaullah | [PDF](Project%20Plan/Member%202%20-%20Process%20-%20process_model.pdf) |
| Member 3 | Syed Munif Hussain | `margin_model.py`, `config.py`, `main.py`, repository | `member3-model` | Member 4 - Umnah Ilyas | [PDF](Project%20Plan/Member%203%20-%20Model%20and%20integration%20-%20margin_model.pdf) |
| Member 4 | Umnah Ilyas | `montecarlo.py` | `member4-montecarlo` | Member 2 - Muhammad Hamza | [PDF](Project%20Plan/Member%204%20-%20Simulation%20-%20montecarlo.pdf) |
| Member 5 | Muhammad Talha bin Rafaqat | `sensitivity.py` | `member5-sensitivity` | Member 6 - Ayesha Ahmed | [PDF](Project%20Plan/Member%205%20-%20Sensitivity%20-%20sensitivity.pdf) |
| Member 6 | Ayesha Ahmed | `plots.py`, `notebooks/`, README | `member6-plots` | Member 5 - Muhammad Talha bin Rafaqat | [PDF](Project%20Plan/Member%206%20-%20Figures%20and%20delivery%20-%20plots.pdf) |

## How we work on GitHub

1. `main` must always run. Nobody commits to it directly (the initial setup commit is the one exception).
2. Each member works on their own branch, named in the table above:
   ```bash
   git checkout -b member4-montecarlo
   git add montecarlo.py tests/test_montecarlo.py
   git commit -m "Add simulate_paths with detrending"
   git push -u origin member4-montecarlo
   ```
3. Open a pull request into `main` and request your reviewer. The template lists the handover checks.
4. Someone other than the author approves it, then **Member 3 (Syed Munif Hussain) merges**.
5. Before opening a pull request, and after each merge, bring your branch up to date: `git pull origin main`.
6. Never change a function's name, inputs or outputs without telling the group. Everyone imports them.

## Order of work

1. Group meeting settles the shared choices (done: see Decisions made).
2. Member 3 sets up the repository and shared interfaces (done: this layout).
3. Everyone else starts in parallel. Members 1 and 2 are research and take longest. Member 4 can use the draft gas file. Member 6 plots made-up arrays. Member 5 writes sweep and tornado code against the working model.
4. First end-to-end run with q_g = 0.16: `python main.py --demo`.
5. Swap in real data (Member 1) and the calculated q_g (Member 2), then run the sensitivity analysis (Member 5).
6. Member 6 plugs in real results, runs the notebook with "Restart and run all", and finishes the README. Every member writes a short note on their module (what it does, assumptions, sources) into the notebook's Markdown cells, and Member 6 assembles them.

## The video

The instructor asked for a 9 to 10 minute video, recorded by the group, that shows the code working and explains how it works. Everyone should appear, and each member should be able to explain their own module.

Suggested plan (ours, to adjust; a rough 9 minutes plus a margin):

| Minutes | Who | What |
|---|---|---|
| 1 | Member 3 - Syed Munif Hussain | The question, the model in four lines, the decisions table |
| 1 each (6) | Members 1 to 6 (names in the table above) | Their module: what it does, one assumption, one test, shown running |
| 1.5 | Member 3 - Syed Munif Hussain or Member 6 - Ayesha Ahmed | Run `python -m pytest` and `python main.py` live, then the notebook ("Restart and run all") and the main figures |
| 0.5 | Member 5 - Muhammad Talha bin Rafaqat or Member 6 - Ayesha Ahmed | What the results say, and the limitations |

Tips: record after the final run so the numbers match the notebook, show the terminal output on screen, and keep each person to their time.

**Where to put the video.** GitHub blocks files larger than 100 MiB and warns above 50 MiB ([GitHub docs](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)), and a 10-minute video is likely to be bigger than that. Upload it elsewhere (for example Google Drive or an unlisted YouTube video), put the link at the top of this README, and confirm with the instructor how they want to receive it.

## Interfaces

| Function | Takes | Returns | Used by |
|---|---|---|---|
| `load_prices(path, fx)` | CSV file | table: month, gas $/MMBtu, electricity $/kWh | `montecarlo` |
| `gas_use(duty_MJ, tail_MJ, ...)` | heat balance results | q_g and CO2 per kg H2 | `margin_model` (via `config.py`) |
| `simulate_paths(prices, N, seed, detrend, gas_start)` | price table | two arrays of shape (N, 12): gas, electricity | `margin_model` |
| `monthly_profit(gas, elec, cfg, rule)` | arrays and settings | Z (N, 12) and running flags (N, 12) | `summarise` |
| `summarise(Z, running, cfg)` | results | dictionary of metrics | `run_case` |
| `run_case(cfg)` | one settings dictionary | metrics and arrays | `sensitivity`, notebook |

## Status

- [x] Repository layout, shared interfaces, tests, README
- [ ] Member 1 - Muhammad Sanaullah: price table checked against OGRA and NEPRA (`data/prices.csv`)
- [ ] Member 2 - Muhammad Hamza: q_g from a heat and mass balance (replaces the proposal's 0.16 in `config.py`)
- [ ] Member 3 - Syed Munif Hussain: pipeline reviewed and merged end to end with real data
- [ ] Member 4 - Umnah Ilyas: simulation reviewed
- [ ] Member 5 - Muhammad Talha bin Rafaqat: sweep, tornado and scenarios saved to `results/`
- [ ] Member 6 - Ayesha Ahmed: figures, notebook (with every member's module note and the limitations), README
- [ ] Group: record the 9 to 10 minute video, upload it, add the link at the top of this README, confirm with the instructor how to submit

## Known limitations

State these in the notebook too, since there is no separate report.

- The simulation resamples only 12 monthly price changes (April 2026 has no notified price), so the spread comes from a very small sample. The paths are not forecasts.
- The plant size is a representative 15 t/day, not a specific plant. The fixed cost F is scaled from US reference data and is rough.
- A refinery cannot stop desulphurising just because hydrogen is costly, so the plant is modelled as a merchant supplier whose customer has another hydrogen source.
- `q_g` is the proposal's typical 0.16 MMBtu/kg until Member 2 replaces it.
