# Phone Brand Loyalty — Markov Chain Simulation with Monte Carlo

**Course:** Multi-Agent Systems (سیستم‌های چندعاملی)
**Topic:** Simulating the states of the "Phone Brand Loyalty" example (Markov Chains by Example, slides 8–10) in Python, using Monte Carlo simulation.

---

## 1. The problem

Every year, each customer either keeps their phone brand or switches.
There are three brands — **A, B, C** — which are the three **states** of a Markov chain.

Transition matrix **P** (row = current brand, column = brand next year):

| from \ to | A | B | C |
|---|---|---|---|
| **A** | 0.7 | 0.2 | 0.1 |
| **B** | 0.1 | 0.8 | 0.1 |
| **C** | 0.2 | 0.2 | 0.6 |

Every row sums to 1. Initial market share (slide 10): **A 20%, B 30%, C 50%**.

## 2. Agent-based view

| Concept | In this model |
|---|---|
| Agent | one customer |
| State | the customer's current brand (A / B / C) |
| Environment | the phone market |
| Time step | one year |
| Behaviour | stochastic — next state is sampled from row of P for the current state |
| Interaction | agents are independent (no direct interaction) |

## 3. How Monte Carlo is used

For each agent, in each year, we draw one uniform random number `r ∈ [0, 1)`
and compare it with the cumulative probabilities of its current row of P.

Example — an agent currently in **A** (row: 0.7 / 0.2 / 0.1):

- `r < 0.7` → stays in **A**
- `0.7 ≤ r < 0.9` → moves to **B**
- `r ≥ 0.9` → moves to **C**

So if `r = 0.82`, that customer moves A → B.

A single run is noisy, so the whole simulation is repeated **1,000 times**
independently and the final market shares are averaged — that averaging is
the Monte Carlo estimate, and it removes the noise of any single run.

## 4. Steady state (theory)

Solving `πP = π` with `π = (a, b, c)` and `a + b + c = 1` (slide 9):

- Column A: `3a = b + 2c`
- Column C: `4c = a + b`
- → `c = 2a/3`, `b = 5a/3`, and `a + b + c = 10a/3 = 1`, so `a = 0.3`

**Steady state: A = 30%, B = 50%, C = 20%** — independent of the starting shares.
The code also solves this numerically (`solve_steady_state()`) and gets exactly the same vector.

## 5. Results (seed = 42, 1,000 agents, 50 years)

Single Monte Carlo run — market share (%):

| Year | A | B | C |
|---|---|---|---|
| 0 | 20.0 | 30.0 | 50.0 |
| 1 | 25.7 | 38.2 | 36.1 |
| 2 | 29.5 | 41.2 | 29.3 |
| 5 | 31.2 | 49.0 | 19.8 |
| 10 | 29.7 | 50.7 | 19.6 |
| 50 | 30.4 | 51.2 | 18.4 |

Monte Carlo over **1,000 independent runs** (final year = 50):

| Brand | MC mean (%) | MC std (%) | Steady state (%) | Abs. error (pp) |
|---|---|---|---|---|
| A | 29.99 | 1.44 | 30 | 0.01 |
| B | 49.99 | 1.56 | 50 | 0.01 |
| C | 20.02 | 1.24 | 20 | 0.02 |

**Conclusion:** the stochastic agent-based simulation converges to the
theoretical steady state. B starts second (30%) and ends first (50%);
C starts first (50%) and ends last (20%) — exactly as the slides predict.

## 6. Outputs

| File | Content |
|---|---|
| `outputs/single_run_history.csv` | year-by-year shares of one Monte Carlo run |
| `outputs/expected_history.csv` | exact evolution `πₜ₊₁ = πₜ P` (no randomness) |
| `outputs/monte_carlo_final_shares.csv` | final shares of all 1,000 runs |
| `outputs/monte_carlo_summary.csv` | MC mean / std vs. steady state |
| `outputs/market_share_over_time.png` | Monte Carlo run vs. exact curve over time |
| `outputs/trend_percent_by_year.png` | **trend chart: simulated % of each brand in every year, years 0–50, with % labels at years 0/10/25/50** |
| `outputs/stacked_area_market_share.png` | stacked-area view of the whole market composition per year (sums to 100%) |
| `outputs/yearly_stacked_bars.png` | stacked bars for selected years with the exact % of each brand printed inside |
| `outputs/monte_carlo_convergence.png` | running mean vs. number of runs |
| `outputs/monte_carlo_distribution.png` | histogram of final shares per brand |

### Trend of each brand's share per year (0–50)

![Trend percent by year](outputs/trend_percent_by_year.png)

![Market share over time](outputs/market_share_over_time.png)

![Stacked area market share](outputs/stacked_area_market_share.png)

![Yearly stacked bars](outputs/yearly_stacked_bars.png)

![Monte Carlo convergence](outputs/monte_carlo_convergence.png)
![Final share distribution](outputs/monte_carlo_distribution.png)

## 7. How to run

```bash
pip install -r requirements.txt
python markov_monte_carlo.py
```

All parameters (number of customers, years, Monte Carlo runs, seed) are
constants at the top of `markov_monte_carlo.py` and can be changed there.
Results are reproducible because the seed is fixed (42).
