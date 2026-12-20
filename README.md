# Monte Carlo Assessment of Operating Margin and Shutdown Risk for an SMR Hydrogen Plant

A Monte Carlo study of how much a steam methane reforming (SMR) hydrogen plant would earn, and how often it would have to shut down, when Pakistani RLNG and electricity prices keep moving. It is our project for CHE-226 Programming and Data Science at NUST SCME. The sections below explain the model, where the numbers come from and how to run it.

## How the model works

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

The program simulates 10,000 possible 12-month price paths. To build each one, it takes the real month-to-month price ratios and resamples them at random (a bootstrap), starting from the latest price. Each month the plant decides whether to run based on last month's price, which has already been announced, and earns its profit at this month's actual price. For yearly profit we report the mean, the 10th and 90th percentiles (P10, P90) and the average number of months shut. Then we repeat the run for hydrogen values from $2 to $4 per kg, and we change each input in turn to see which one matters most. The break-even gas price is g* = (c_H - q_e*e) / q_g.

## Assumptions and sources

| Item | Choice | Basis |
|---|---|---|
| Plant size | 15 t/day | Hydrogen needed for diesel desulphurisation at Attock Refinery's 12,500 barrel/day unit |
| Hydrogen value c_H | Sweep $2 to $4/kg, headline $3.00 | Our judgment. The US price was $2.65/kg in Q1 2026 ([Expert Market Research](https://www.expertmarketresearch.com/price-forecast/hydrogen-price-trends), a commercial source). At the latest prices the plant breaks even at about $2.87/kg |
| Decision rule | Decide on last month's notified price, earn the profit at the actual price | OGRA announces prices during or after the month |
| Price simulation | Resample the real monthly price ratios after removing their average rise ("detrending"). With `detrend` set to `False` in `config.py`, the rise is kept | The 12 real gas changes average +1.6% a month, about x1.21 a year |
| Electricity rate | B-3 average energy rate: Rs 27.00 from 11 Feb 2026, Rs 31 before | [Dawn](https://www.dawn.com/news/1973828) |
| Exchange rate | Rs 276/USD | [SBP customer rates, 2 Dec 2026](https://www.sbp.org.pk/assets/document/weighted-average-customer-exchange-rates-02-Decemeber-2026.pdf): 276.06 and 276.52 |
| Electricity use, fixed cost, capacity factor | q_e 0.13 kWh/kg, F scaled from $0.11/kg, 90% | US EIA, AEO2026 Hydrogen Market Module assumptions, Tables 1 and 2 (SMR column). We scaled F up for our smaller plant, which is our own assumption |
| Gas use q_g | 0.1681 MMBtu/kg from `process_model.gas_needed()`. Methane conversion, hydrogen recovery, shift conversion and steam-to-carbon follow NREL/TP-570-27637, NETL 2022 and Colorado School of Mines slides (sources in the `process_model.py` docstring). Heat recovery (0.28) has no source and is fitted | US EIA gives 0.18 and NETL 0.175, both including heat and power. Both include steam export, which the model leaves out |
| Outputs | Mean, P10 and P90 of yearly profit, months shut, the hydrogen price sweep, the tornado and scenario tables, and six figures | |

All settings live in `config.py`.

## What the results show

At the headline hydrogen value of $3.00 per kg, the plant's mean yearly operating profit is -0.42 million dollars. The 10th percentile is -2.38 and the 90th is +3.03 million dollars, and the plant is shut for 5.11 months a year on average. In 80% of the simulated years it shuts at least one month. Mean profit crosses zero at about $3.15 per kg.

Six figures come out of `python main.py`, in `figures/`:

| File | Shows |
|---|---|
| `1_gas_prices_and_simulation.png` | the real RLNG price history and the simulated years, with the shut-down gas price |
| `2_profit_each_month.png` | profit or loss in each of the last real months |
| `3_yearly_profit.png` | the spread of yearly profit, with and without the shutdown rule |
| `4_effect_of_h2_price.png` | mean profit with its P10 to P90 band, and months shut, against the hydrogen price |
| `5_shutdown_probability.png` | the chance of at least one shut month against the hydrogen price |
| `6_tornado_mean_profit.png` | how far the mean profit moves when each input goes from its low to its high value |

The tornado shows that the starting gas price matters far more than anything else: moving it across the 2026 range moves the mean profit from +3.46 to -1.65 million dollars. The fixed cost and the gas use per kg come next, and the electricity inputs and the exchange rate barely matter. Shutdown probability is 1.0 up to $2.80 per kg: at the latest prices a kilogram costs $2.87 to make, so the first month is shut in every simulated year. These are results of our assumptions, not forecasts (see the limitations below).

## Running the project

You need Python 3.9 or newer. We tested with Python 3.13, numpy 2.5, pandas 3.0 and matplotlib 3.11. These commands install everything, run the tests and run the demo.

```bash
git clone https://github.com/SMH-git/Programming-Data-Science-Project.git
cd Programming-Data-Science-Project
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest                 # all tests should pass
python main.py --demo            # whole pipeline on dummy electricity data (numbers are NOT results)
python main.py                   # the real run on data/prices.csv
```

The real run reads `data/prices.csv` (see `data/README.md`), prints the headline numbers, and saves tables to `results/` and the six figures to `figures/`. The notebook runs the same steps with the explanations next to the code: `jupyter notebook notebooks/smr_monte_carlo.ipynb`, then Kernel, Restart and Run All.

## Folder layout

```
config.py            every constant, with its unit in the comment
inputs.py            reads and checks the price table
process_model.py     gas use per kg hydrogen (q_g) and CO2
margin_model.py      margin, run-or-shut rule, yearly results, run_case()
montecarlo.py        price paths and summary numbers
sensitivity.py       hydrogen price sweep, tornado tables and scenarios
plots.py             the six figures
main.py              runs the pipeline, prints the headline numbers, saves tables and figures
data/                price tables (see data/README.md)
tests/               one test file per module
notebooks/           smr_monte_carlo.ipynb, the whole project as a story
figures/  results/   generated outputs
```

## Interfaces

| Function | Takes | Returns | Used by |
|---|---|---|---|
| `load_prices(path, fx)` | CSV file | table: month, gas $/MMBtu, electricity $/kWh | `margin_model` |
| `gas_needed(conv, recov, y, ...)` | process assumptions | dictionary with every step, `q_g` and CO2 per kg H2 | `config.py` (value copied in) |
| `simulate_paths(prices, N, seed, detrend, gas_start, elec_start)` | price table | two arrays of shape (N, 12): gas, electricity | `margin_model` |
| `run_years(gas, elec, cfg, can_shut)` | arrays and settings | Z (N, 12) and running flags (N, 12) | `run_case` |
| `summarise(Z, running)` | results | dictionary: mean, P10, P90 profit, mean months shut | `run_case` |
| `run_case(cfg, paths)` | one settings dictionary | metrics and arrays | `sensitivity`, `main`, notebook |
| `sweep_cH(cH_values)` | list of hydrogen values (default $2 to $4 in $0.10 steps) | table, one row per hydrogen value | `save_tables` |
| `save_tables()` | nothing | the four tables (sweep, two tornados, scenarios), also written to `results/` | `main`, `plots` |

## Known limitations

- We only have 12 monthly gas price changes to resample, because April 2026 has no notified price. The spread rests on a very small sample, and the simulated paths are not forecasts.
- The hydrogen value ($3.00) is our own judgment. Mean yearly profit crosses zero at about $3.15 per kg: in the sweep it is negative at $3.10 and positive at $3.20, so at $3.00 the plant loses money on average. The 15 t/day plant size is representative, not a specific plant. We scaled the fixed cost F from US reference data, so treat it as a rough figure.
- `q_g` depends on the share of the feed and steam heating that comes from hot process gas, and no source gives that share. We fitted it (0.28) so total gas use lands close to published plant totals, and those totals include steam export, which our model leaves out. As the share goes from 70% down to 0%, `q_g` runs from 0.150 to 0.184 MMBtu/kg.
- We draw gas and electricity changes separately, from 12 gas changes and 11 electricity changes. Six of the 14 gas prices and six of the 14 fuel adjustments come from news or aggregator pages, because we could not find OGRA's or NEPRA's own documents for them. February and November 2026 have no electricity price (see `data/README.md`). We also could not find the August 2026 gas price in any report. Filling each of these gaps with a plausible value changed the mean yearly profit by at most about 0.04 M$ and the months shut by 0.15 or less (about the size of the seed-to-seed spread), so we treat them as small caveats.
- A refinery can't stop desulphurising just because hydrogen got expensive, so we model the plant as a merchant supplier whose customer has another hydrogen source. We leave out restart costs, minimum downtime and take-or-pay gas contracts.
