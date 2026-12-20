# Monte Carlo Assessment of Operating Margin and Shutdown Risk for an SMR Hydrogen Plant

This is our CHE-226 Programming and Data Science project at NUST SCME. We simulate a steam methane reforming (SMR) hydrogen plant that buys Pakistani RLNG and electricity at prices that change every month. The program works out how much the plant would earn in a year and how often it would be better off shut.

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
| q_g | gas used per kg of hydrogen (higher heating value) | MMBtu/kg |
| g | RLNG price | $/MMBtu |
| q_e | electricity used per kg of hydrogen | kWh/kg |
| e | electricity price (energy charge plus fuel adjustment) | $/kWh |
| m, F | kg made in a running month, fixed cost per month | kg, $ |

The shut-down gas price is the gas price where u = 0: g* = (c_H - q_e*e) / q_g.

The program simulates 10,000 years of prices. For each year it starts at the latest real price and, month by month, multiplies it by a month-to-month price ratio picked at random from the real ones (a bootstrap). Each month the plant decides whether to run using last month's price, which is already announced. It then earns its profit at this month's actual price. We report the mean of the yearly profit, the 10th and 90th percentiles (P10, P90) and the average number of months shut.

We then repeat the run for hydrogen prices from $2 to $4 per kg, and we change each input in turn to see which one matters most.

## Assumptions and sources

The links and the full source details are in `references.txt`. The numbers in square brackets point to it.

| Item | Choice | Basis |
|---|---|---|
| Plant size | 15 t/day | The hydrogen needed for diesel desulphurisation at Attock Refinery's 12,500 barrel/day unit |
| Hydrogen value c_H | Sweep $2 to $4/kg, headline $3.00 | Our own judgment. The US price was $2.65/kg in Q1 2026 [10], a commercial source. At the latest prices the plant breaks even at about $2.87/kg |
| Decision rule | Decide on last month's price, earn the profit at the actual price | OGRA announces prices during or after the month |
| Price simulation | Resample the real price ratios after removing their average rise ("detrending"). Setting `detrend` to `False` in `config.py` keeps the rise | The 12 real gas changes average +1.6% a month, about x1.21 a year |
| Electricity price | B-3 average energy rate: Rs 27.00 from 11 Feb 2026, Rs 31 before | [9] |
| Exchange rate | Rs 276/USD | [8]: 276.06 and 276.52 |
| Electricity use, fixed cost, capacity factor | q_e 0.13 kWh/kg, F scaled from $0.11/kg, 90% | [7], Tables 1 and 2 (SMR column). Scaling F up for our smaller plant is our own assumption |
| Gas use q_g | 0.1681 MMBtu/kg from `process_model.gas_needed()`. Methane conversion, hydrogen recovery, shift conversion and steam-to-carbon follow [1], [2] and [3]. The heat recovery share (0.28) has no source and is fitted | EIA gives 0.18 [7] and NETL 0.175 [2], both including heat and power. Both also include steam export, which our model leaves out |

All settings are in `config.py`.

## What the results show

At the headline hydrogen value of $3.00 per kg, the mean yearly operating profit is -0.42 million dollars. The 10th percentile is -2.38 and the 90th is +3.03 million dollars, and the plant is shut 5.11 months a year on average. In 80% of the simulated years it shuts for at least one month. Mean profit crosses zero at about $3.15 per kg.

`python main.py` saves six figures in `figures/`:

| File | Shows |
|---|---|
| `1_gas_prices_and_simulation.png` | the real RLNG price history and the simulated years, with the shut-down gas price |
| `2_profit_each_month.png` | profit or loss in each of the last real months |
| `3_yearly_profit.png` | the spread of yearly profit, with and without the shutdown rule |
| `4_effect_of_h2_price.png` | mean profit with its P10 to P90 band, and months shut, against the hydrogen price |
| `5_shutdown_probability.png` | the chance of at least one shut month against the hydrogen price |
| `6_tornado_mean_profit.png` | how far the mean profit moves when each input goes from its low to its high value |

The starting gas price matters far more than anything else. Moving it across the 2026 range moves the mean profit from +3.46 to -1.65 million dollars. The fixed cost and the gas use per kg come next, and the electricity inputs and the exchange rate hardly matter.

The chance of at least one shut month is 1.0 up to $2.80 per kg. At the latest prices a kilogram costs $2.87 to make, so below that value the first month is shut in every simulated year.

These results follow from our assumptions. They are not forecasts (see the limitations below).

## Running the project

You need Python 3.9 or newer. We tested with Python 3.13, numpy 2.5, pandas 3.0 and matplotlib 3.11.

```bash
git clone https://github.com/SMH-git/Programming-Data-Science-Project.git
cd Programming-Data-Science-Project
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest                 # all tests should pass
python main.py                   # runs the project on data/prices.csv
```

`python main.py` reads `data/prices.csv` (see `data/README.md`), prints the headline numbers, saves the tables to `results/` and the figures to `figures/`.

The notebook does the same steps with the explanations next to the code. Open it with `jupyter notebook "Notebook/SMR Monte Carlo Simulation.ipynb"`, then choose Kernel, Restart and Run All.

## Files

```
config.py            every setting of the project in one place, with its unit
inputs.py            reads and checks the price table (data/prices.csv)
process_model.py     chemical engineering: gas used per kg of hydrogen (q_g) and CO2
montecarlo.py        simulates 10,000 years of gas and electricity prices
margin_model.py      the economics: margin, run-or-shut rule, yearly profit
sensitivity.py       how far the answer depends on the inputs: price sweep, tornado, scenarios
plots.py             the six figures
main.py              runs the whole project, prints the headline numbers, saves tables and figures
references.txt       source of every number and assumption
data/                the real monthly price tables, with sources (see data/README.md)
tests/               one test file for each module, all on the real data
Notebook/            the project told step by step, with the explanations next to the code
results/             tables written by main.py (the notebook reads four of them)
figures/             the six figures written by main.py
```

## Limitations

- We only have 12 monthly gas price changes to resample, because April 2026 has no notified price. The spread rests on a very small sample, and the simulated paths are not forecasts.
- The hydrogen value ($3.00) is our own judgment. Mean yearly profit crosses zero at about $3.15 per kg: in the sweep it is negative at $3.10 and positive at $3.20, so at $3.00 the plant loses money on average. The 15 t/day plant size is representative, not a specific plant. We scaled the fixed cost F from US reference data, so treat it as a rough figure.
- `q_g` depends on the share of the feed and steam heating that comes from hot process gas, and no source gives that share. We fitted it (0.28) so total gas use lands close to published plant totals. Those totals include steam export, which our model leaves out. If the share goes from 70% down to 0%, `q_g` runs from 0.150 to 0.184 MMBtu/kg.
- We draw gas and electricity changes separately, from 12 gas changes and 11 electricity changes. Six of the 14 gas prices and six of the 14 fuel adjustments come from news or aggregator pages, because we could not find OGRA's or NEPRA's own documents for them. February and November 2026 have no electricity price (see `data/README.md`). We also could not find the August 2026 gas price in any report. Filling each of these gaps with a plausible value changed the mean yearly profit by at most about 0.04 M$ and the months shut by 0.15 or less (about the size of the seed-to-seed spread), so we treat them as small caveats.
- A refinery can't stop desulphurising just because hydrogen got expensive, so we model the plant as a merchant supplier whose customer has another hydrogen source. We leave out restart costs, minimum downtime and take-or-pay gas contracts.
