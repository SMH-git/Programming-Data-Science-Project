# Monte Carlo Assessment of Operating Margin and Shutdown Risk for an SMR Hydrogen Plant

CHE-226 Programming and Data Science, NUST SCME. Monte Carlo analysis of the operating margin and shutdown risk of a steam methane reforming (SMR) hydrogen plant under volatile Pakistani RLNG and electricity tariffs.

**Submission deadline:** 31 December 2026. The course guide puts the final video and code at the start of Week 17 and the individual vivas in that same week, so confirm the exact viva dates with the instructor.  
**What is submitted:** this repository (code, notebook, README, `requirements.txt`) and a **video of at most 10 minutes** in which every group member appears or speaks and the code is shown running. There is no written report or slide deck, so the notebook, this README and the video carry the explanation and the results. Each student also takes an individual viva.

**Video link:** _to add once recorded_ (see [The video](#the-video)).  
**Ontology unit:** the guide asks the proposal and video to name a knowledge area and unit, and the submitted proposal does not. _To confirm from the course ontology page_ (candidates near our topic: KU-03.03 material balance with reaction, KU-11.04 engineering economics).

## The idea in four lines

```
margin per kg   u = c_H - q_g*g - q_e*e              ($/kg)
running month   Z = m*u - F                           (m = 410,625 kg, F = fixed cost)
shut month      Z = -F                                (the fixed cost is still paid)
annual profit   P = sum of 12 months
```

| Symbol | Meaning | Unit |
|---|---|---|
| c_H | hydrogen value | $/kg |
| q_g | gas use per kg hydrogen (HHV) | MMBtu/kg |
| g | RLNG price | $/MMBtu |
| q_e | electricity use per kg hydrogen | kWh/kg |
| e | electricity price (energy charge + fuel adjustment) | $/kWh |
| m, F | output of a running month, monthly fixed cost | kg, $ |

We simulate 10,000 plausible 12-month price paths by resampling the real month-to-month price ratios (a bootstrap), starting from the latest price. Each month the plant decides on **last month's** price (the one already announced) and earns its profit at **this month's** actual price. We report, for yearly profit, the **mean, the 10th and 90th percentile (P10, P90)** and the **average number of months shut**, and repeat the run for hydrogen values from $2 to $4 per kg. Break-even gas price: g* = (c_H - q_e*e) / q_g.

## Decisions made

| Decision | Choice | Basis |
|---|---|---|
| Plant size | 15 t/day | Diesel desulphurisation demand at Attock Refinery's 12,500 barrel/day unit |
| Hydrogen value c_H | Sweep $2 to $4/kg, headline $3.00 | Our judgment. US price $2.65/kg in Q1 2026 ([Expert Market Research](https://www.expertmarketresearch.com/price-forecast/hydrogen-price-trends), commercial source). The latest month breaks even at about $2.62/kg |
| Decision rule | One rule: decide on last month's notified price, earn the profit at the actual price | OGRA notifies prices during or after the month. (A perfect-information comparison was dropped to keep the code short) |
| Price simulation | Resample the real monthly price ratios, with the average rise removed ("detrended"). Set `detrend` to `False` in `config.py` to keep the rise | The 12 real gas changes average +1.6% a month, about x1.21 a year |
| Electricity rate | B-3 average energy rate: Rs 27.00 from 11 Feb 2026, Rs 31 before. Range: off-peak Rs 23.67 to peak Rs 35.68 | [Dawn](https://www.dawn.com/news/1973828) |
| Exchange rate | Rs 276/USD | [SBP customer rates, 2 Dec 2026](https://www.sbp.org.pk/assets/document/weighted-average-customer-exchange-rates-02-Decemeber-2026.pdf): 276.06 and 276.52 |
| Electricity use, fixed cost, capacity factor | q_e 0.13 kWh/kg, F scaled from $0.11/kg, 90% | US EIA, AEO2026 Hydrogen Market Module assumptions, Tables 1 and 2 (SMR column). F is scaled up for our smaller plant: our assumption |
| Gas use q_g | Starter value 0.1532 MMBtu/kg from `process_model.gas_needed()`. Member 2 replaces it once the heat numbers have sources | Proposal assumed 0.16, US EIA 0.18 (EIA counts feedstock, heat and power) |
| Outputs | Mean, P10, P90 of yearly profit and months shut; hydrogen price sweep; four figures | Kept deliberately short |
| Deliverable | Repository plus a video of at most 10 minutes. No written report or slides. Individual viva | Course guide and group |
| Member numbers | Decided by the group | See the table below |

The full reasoning, the issues found in the proposal, and the sources are in [`Project Plan/CHE-226 Project Plan.pdf`](Project%20Plan/CHE-226%20Project%20Plan.pdf). The settings live in `config.py`.

## Changes from the proposal

The proposal was submitted on 5 December. The course guide grades the final work on its own criteria, but we list the differences so nobody is surprised (and the group may wish to tell the instructor by email):

- **Price changes:** 12, not about 14, because April 2026 has no notified price.
- **Plant size:** the proposal's "[X] t/day" is now 15 t/day.
- **Decision rule:** the proposal says OGRA notifies each price before the month begins. We found notifications can come during or after the month, so the plant decides on last month's price.
- **Electricity:** the proposal draws electricity from the same historical month as the gas change. The NEPRA monthly table covers fewer months than the gas table, so the two are drawn separately. Electricity is under 1% of the cost per kg, so this hardly matters. Pairing them needs NEPRA data for Sep 2025 to Mar 2026.
- **Gas use q_g:** calculated by a mass and heat balance (starter 0.1532) instead of the proposal's typical 0.16.
- **Outputs not built:** margin as a percentage, the probability of at least one shutdown month, the tornado chart, the system-gas comparison case and the distribution-stage scenario. The hydrogen price sweep, break-even gas price and the shutdown comparison are built.
- **Checks built:** hand calculation, sign change at the break-even gas price, constant-price test, shutdowns fall as hydrogen price rises, sampling error at N = 10,000, and q_g against the proposal and EIA. CO2 per kg is calculated but not yet compared with published figures.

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

Once Member 1 has built `data/prices.csv`, run `python main.py`. It prints the headline numbers and saves tables to `results/` and figures to `figures/`.

## Folder layout

```
config.py            every constant, with its unit in the comment
inputs.py            Member 1 - Muhammad Sanaullah          read and check the price table
process_model.py     Member 2 - Muhammad Hamza              gas use per kg hydrogen (q_g) and CO2
margin_model.py      Member 3 - Syed Munif Hussain          margin, run-or-shut rule, yearly results, run_case()
montecarlo.py        Member 4 - Umnah Ilyas                 price paths and summary numbers
sensitivity.py       Member 5 - Muhammad Talha bin Rafaqat  hydrogen price sweep
plots.py             Member 6 - Ayesha Ahmed                four figures
main.py              run the pipeline once, print the headline numbers, save tables and figures
smr_hydrogen_montecarlo_V5.py   the same logic in one file, with the real prices typed in
data/                price tables (see data/README.md)
tests/               one test file per module, plus one that checks the single file agrees
notebooks/           Member 6 - Ayesha Ahmed                the final notebook
figures/  results/   generated outputs
Project Plan/        proposal, project plan, role guide and one plan per member (PDF)
```

`smr_hydrogen_montecarlo_V5.py` is a single-file version that was used to settle the design. A test checks that it gives the same answer as the modules on the same data, so the two cannot drift apart unnoticed. Use the modules for development; the single file is handy for a quick demonstration.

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
2. Each member works on their own branch, named in the table above, and **commits their own work from their own account**. The guide says the commit history can be used in the viva to check who did what, so do not send files to someone else to commit.
   ```bash
   git checkout -b member4-montecarlo
   git add montecarlo.py tests/test_montecarlo.py
   git commit -m "Add simulate_paths with detrending"
   git push -u origin member4-montecarlo
   ```
3. Open a pull request into `main` and request your reviewer. The template lists the handover checks.
4. Someone other than the author approves it, then **Member 3 (Syed Munif Hussain) merges**.
5. Before opening a pull request, and after each merge, bring your branch up to date: `git pull origin main`.
6. Never change a function's name, inputs or outputs without telling the group. Everyone imports them. The interface table below is the contract.

## Order of work

1. Group meeting settles the shared choices (done: see Decisions made).
2. Member 3 sets up the repository and shared interfaces (done: this layout).
3. Everyone else starts in parallel. Only two things need real research: Member 1's `data/prices.csv` and Member 2's q_g. Member 4 can use the draft gas file. Member 5 writes the sweep against the working model. Member 6 plots made-up arrays.
4. First end-to-end run: `python main.py --demo`.
5. Swap in real data (Member 1) and the sourced q_g (Member 2).
6. Member 6 plugs in real results, runs the notebook with "Restart and run all", and finishes the README. Every member writes a short note on their module (what it does, assumptions, sources) into the notebook's Markdown cells, and Member 6 assembles them.

## The video

The guide asks for a video of **at most 10 minutes** (content after 10:00 may not be assessed). Every group member must appear or speak. Record a screen capture with voice-over and show the code running, not only slides. Share it as a link (Google Drive or unlisted YouTube) with viewing access switched on. The group lead emails the video link, the repository link, the project title, the members and the section by the deadline.

Suggested plan, following the structure the guide suggests (ours, to adjust; aim for about 9:30 in total):

| Time | Who | What |
|---|---|---|
| 0:00 to 1:30 | Member 3 - Syed Munif Hussain | The problem, why it matters in chemical engineering, the ontology unit, the model in four lines |
| 1:30 to 4:00 | Members 1 to 6, about 25 seconds each | Each says what their module does and one assumption, in the order of the pipeline: data, process, money model, simulation, sweep, graphs |
| 4:00 to 8:00 | Member 3 and Member 6 | Live: `python -m pytest`, then `python main.py`, then the figures and the check against the hand calculation and EIA gas use |
| 8:00 to 10:00 | Member 5 and Member 6 | What the results mean, the limitations, what we would do next |

Tips: record after the final run so the numbers match the notebook, show the terminal output on screen, and keep each person to their time.

**Where to put the video.** GitHub blocks files larger than 100 MiB and warns above 50 MiB ([GitHub docs](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)), and a 10-minute video is likely to be bigger than that. Upload it elsewhere, put the link at the top of this README, and confirm with the instructor how they want to receive it.

## The viva

Each student takes an individual viva of about 8 to 10 minutes in Week 17. You will be asked to explain parts of your code, trace what it does for a given input, and make or describe a small change. You will be asked about the chemical engineering: the equations, the assumptions and what the results mean. Expect to be asked what you personally contributed. Any tool, including AI assistants, is allowed as long as you can explain every part of the work (the starter code in this repository was drafted with an AI assistant, so everyone must read their own module closely).

Before the viva, each member should be able to:
- explain their own module line by line, and say how it connects to the next module;
- trace one month by hand: the margin u, whether the plant runs or shuts, and the profit, with numbers;
- explain in two sentences how the simulation works (random real price ratios, detrending) and why the shutdown rule bends the average;
- say which inputs are our assumptions (hydrogen value, fixed cost, heat recovery) and which are data;
- make a small change and rerun: for example a different `c_H`, `q_g` or `N` in `config.py`.

## Interfaces

| Function | Takes | Returns | Used by |
|---|---|---|---|
| `load_prices(path, fx)` | CSV file | table: month, gas $/MMBtu, electricity $/kWh | `margin_model` |
| `gas_needed(conv, recov, y, ...)` | process assumptions | dictionary with every step, `q_g` and CO2 per kg H2 | `config.py` (value copied in) |
| `simulate_paths(prices, N, seed, detrend, gas_start, elec_start)` | price table | two arrays of shape (N, 12): gas, electricity | `margin_model` |
| `run_years(gas, elec, cfg, can_shut)` | arrays and settings | Z (N, 12) and running flags (N, 12) | `run_case` |
| `summarise(Z, running)` | results | dictionary: mean, P10, P90 profit, mean months shut | `run_case` |
| `run_case(cfg, paths)` | one settings dictionary | metrics and arrays | `sensitivity`, `main`, notebook |
| `sweep_cH(cfg)` | one settings dictionary | table, one row per hydrogen value | `main`, `plots` |

## Status

- [x] Repository layout, shared interfaces, tests, README
- [ ] Member 1 - Muhammad Sanaullah: price table checked against OGRA and NEPRA (`data/prices.csv`)
- [ ] Member 2 - Muhammad Hamza: sources for the heat capacities and the heat-recovery guess in `gas_needed`, then the sourced q_g in `config.py`
- [ ] Member 3 - Syed Munif Hussain: pipeline reviewed and merged end to end with real data
- [ ] Member 4 - Umnah Ilyas: simulation reviewed
- [ ] Member 5 - Muhammad Talha bin Rafaqat: hydrogen price sweep reviewed and saved to `results/`
- [ ] Member 6 - Ayesha Ahmed: figures, notebook (with every member's module note and the limitations), README
- [ ] Group: name the ontology unit, tell the instructor about the changes from the proposal, confirm the viva dates
- [ ] Group: record the video (at most 10 minutes), upload it, add the link at the top of this README

## Known limitations

State these in the notebook and the video too, since there is no separate report.

- The simulation resamples only 12 monthly price changes (April 2026 has no notified price), so the spread comes from a very small sample. The paths are not forecasts.
- The hydrogen value ($3.00) is our judgment, and the average yearly profit is about zero near $2.90 per kg (between $2.75 and $3.00 in the sweep it turns from negative to positive). The plant size is a representative 15 t/day, not a specific plant. The fixed cost F is scaled from US reference data and is rough.
- `q_g` depends on a guessed heat recovery and on average heat capacities that have no source yet (it ranges from 0.150 to 0.164 MMBtu/kg for 70% to 30% heat recovery).
- Gas and electricity changes are drawn separately, and the gas prices come from news reports of OGRA notifications that Member 1 still has to check against OGRA's own pages.
- A refinery cannot stop desulphurising just because hydrogen is costly, so the plant is modelled as a merchant supplier whose customer has another hydrogen source. Restart costs, minimum downtime and take-or-pay gas contracts are neglected.
