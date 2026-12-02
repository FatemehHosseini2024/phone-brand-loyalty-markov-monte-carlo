"""
Phone Brand Loyalty — Markov Chain simulation with Monte Carlo
Multi-Agent Systems course homework

States: A, B, C (phone brands)
Transition matrix P (from the slides in the photo):

            next A   next B   next C
  from A      0.7      0.2      0.1
  from B      0.1      0.8      0.1
  from C      0.2      0.2      0.6

Initial distribution (slide 3): A 20%, B 30%, C 50%
Theoretical steady state:        A 30%, B 50%, C 20%   (pi * P = pi)

Each customer is an independent agent. Every year (time step) each agent
draws a uniform random number in [0, 1) and moves according to the row of P
for its current brand — this is exactly the Monte Carlo sampling step
described in class:
  e.g. for a customer in A:  r < 0.7 -> stay in A
                             0.7 <= r < 0.9 -> move to B
                             r >= 0.9 -> move to C
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ---------------------------------------------------------------- config
BRANDS = ["A", "B", "C"]
P = np.array([
    [0.7, 0.2, 0.1],   # from A
    [0.1, 0.8, 0.1],   # from B
    [0.2, 0.2, 0.6],   # from C
], dtype=float)

INITIAL_SHARES = np.array([0.20, 0.30, 0.50])   # A, B, C
STEADY_STATE   = np.array([0.30, 0.50, 0.20])   # theoretical, from slides

N_CUSTOMERS = 1000      # agents
N_YEARS     = 50        # time steps for a single run
N_RUNS      = 1000      # independent Monte Carlo repetitions
SEED        = 42

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)

# sanity check: every row of P must sum to 1
assert np.allclose(P.sum(axis=1), 1.0), "Rows of P must sum to 1"


# ---------------------------------------------------------------- helpers
def initial_agents(rng: np.random.Generator, n: int) -> np.ndarray:
    """Create n agents with states drawn from the initial distribution."""
    counts = np.round(INITIAL_SHARES * n).astype(int)
    counts[-1] = n - counts[:-1].sum()          # fix rounding
    agents = np.repeat(np.arange(3), counts)
    rng.shuffle(agents)
    return agents


def step_agents(agents: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Advance every agent one year using Monte Carlo sampling from P."""
    r = rng.random(len(agents))                  # one uniform draw per agent
    cumulative = np.cumsum(P, axis=1)            # row-wise cumulative probs
    # new state = first column whose cumulative probability exceeds r
    new_agents = (r[:, None] > cumulative[agents]).sum(axis=1)
    return new_agents.astype(int)


def shares_of(agents: np.ndarray) -> np.ndarray:
    return np.array([(agents == i).mean() for i in range(3)])


# ---------------------------------------------------------------- 1) single agent-based run
def single_run(seed: int = SEED):
    rng = np.random.default_rng(seed)
    agents = initial_agents(rng, N_CUSTOMERS)
    history = [shares_of(agents)]
    for _ in range(N_YEARS):
        agents = step_agents(agents, rng)
        history.append(shares_of(agents))
    history = np.array(history)
    df = pd.DataFrame(history, columns=[f"Brand {b}" for b in BRANDS])
    df.insert(0, "Year", range(len(df)))
    df.to_csv(OUT / "single_run_history.csv", index=False)
    return df, history


# ---------------------------------------------------------------- 2) exact (deterministic) evolution
def expected_evolution():
    """pi_{t+1} = pi_t @ P — no randomness, the textbook curve."""
    pi = INITIAL_SHARES.copy()
    rows = [pi.copy()]
    for _ in range(N_YEARS):
        pi = pi @ P
        rows.append(pi.copy())
    rows = np.array(rows)
    df = pd.DataFrame(rows, columns=[f"Brand {b}" for b in BRANDS])
    df.insert(0, "Year", range(len(df)))
    df.to_csv(OUT / "expected_history.csv", index=False)
    return df, rows


# ---------------------------------------------------------------- 3) steady state, solved numerically
def solve_steady_state():
    """Solve pi P = pi with sum(pi) = 1 as a linear system."""
    # (P^T - I) pi = 0, replace last equation with sum(pi) = 1
    A = P.T - np.eye(3)
    A[-1, :] = 1.0
    b = np.array([0.0, 0.0, 1.0])
    pi = np.linalg.solve(A, b)
    return pi


# ---------------------------------------------------------------- 4) Monte Carlo: many independent runs
def monte_carlo(n_runs: int = N_RUNS, seed: int = SEED):
    """Repeat the whole 50-year simulation n_runs times.

    Returns the final-year market share of every run, so we can average
    them and see the Monte Carlo estimate converge to the steady state.
    """
    rng = np.random.default_rng(seed)
    finals = np.empty((n_runs, 3))
    for run in range(n_runs):
        agents = initial_agents(rng, N_CUSTOMERS)
        for _ in range(N_YEARS):
            agents = step_agents(agents, rng)
        finals[run] = shares_of(agents)
    df = pd.DataFrame(finals, columns=[f"Brand {b}" for b in BRANDS])
    df.insert(0, "Run", range(1, n_runs + 1))
    df.to_csv(OUT / "monte_carlo_final_shares.csv", index=False)
    return df, finals


# ---------------------------------------------------------------- plots
COLORS = {"A": "#1f7a6d", "B": "#d95f43", "C": "#d9a441"}


def plot_market_share(single_hist, expected_hist):
    """Trend chart: % of each brand in every year, years 0-50.

    Thin line = one Monte Carlo run (1,000 agents, actual simulated %).
    Thick line = exact evolution pi_{t+1} = pi_t P.
    Dotted line = steady state.
    """
    years = np.arange(len(single_hist))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for i, b in enumerate(BRANDS):
        ax.plot(years, single_hist[:, i] * 100, color=COLORS[b],
                linewidth=1.1, alpha=0.55, label=f"Brand {b} — Monte Carlo (1 run)")
        ax.plot(years, expected_hist[:, i] * 100, color=COLORS[b],
                linewidth=2.4, label=f"Brand {b} — exact")
        ax.axhline(STEADY_STATE[i] * 100, color=COLORS[b], linestyle=":", linewidth=1)
        # annotate the simulated % in the final year
        ax.annotate(f"{single_hist[-1, i]*100:.1f}%",
                    xy=(years[-1], single_hist[-1, i] * 100),
                    xytext=(4, 0), textcoords="offset points",
                    color=COLORS[b], fontsize=9, fontweight="bold", va="center")
    ax.set_xlabel("Year")
    ax.set_ylabel("Market share (%)")
    ax.set_title("Phone brand loyalty — market share over time (years 0–50)\n"
                 "starting from A 20%, B 30%, C 50%  (dotted = steady state)")
    ax.set_xlim(0, 53)
    ax.set_ylim(0, 60)
    ax.set_xticks(range(0, 51, 5))
    ax.grid(alpha=0.3)
    ax.legend(loc="center right", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "market_share_over_time.png", dpi=200)
    plt.close(fig)


def plot_trend_percent_by_year(single_hist):
    """Clean trend chart: only the simulated % of each brand per year.

    Markers every 5 years and value labels at years 0, 10, 25 and 50,
    so the % of each brand in a given year can be read directly.
    """
    years = np.arange(len(single_hist))
    fig, ax = plt.subplots(figsize=(11, 6))
    for i, b in enumerate(BRANDS):
        y = single_hist[:, i] * 100
        ax.plot(years, y, color=COLORS[b], linewidth=2.2, label=f"Brand {b}")
        ax.plot(years[::5], y[::5], "o", color=COLORS[b], markersize=5)
        for yr in (0, 10, 25, 50):
            # keep the year-50 label inside the axes (it sits on the edge)
            dx = -14 if yr == 50 else (8 if yr == 0 else 0)
            ax.annotate(f"{y[yr]:.1f}%", xy=(yr, y[yr]),
                        xytext=(dx, 9), textcoords="offset points",
                        color=COLORS[b], fontsize=8.5, fontweight="bold",
                        ha="center")
        ax.axhline(STEADY_STATE[i] * 100, color=COLORS[b], linestyle="--",
                   linewidth=1, alpha=0.6)
    ax.set_xlabel("Year")
    ax.set_ylabel("Customers (%)")
    ax.set_title("Trend of each brand's share — simulated % per year (0–50)\n"
                 "dashed = steady state: A 30%, B 50%, C 20%")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 62)
    ax.set_xticks(range(0, 51, 2))
    ax.tick_params(axis="x", labelsize=8)
    ax.grid(alpha=0.3)
    ax.legend(loc="center right", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "trend_percent_by_year.png", dpi=200)
    plt.close(fig)


def plot_stacked_area(expected_hist):
    """Stacked-area view (exact evolution): the 3 shares always sum to 100%,
    so this shows the composition of the whole market in each year."""
    years = np.arange(len(expected_hist))
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.stackplot(years, *[expected_hist[:, i] * 100 for i in range(3)],
                 labels=[f"Brand {b}" for b in BRANDS],
                 colors=[COLORS[b] for b in BRANDS], alpha=0.85)
    ax.set_xlabel("Year")
    ax.set_ylabel("Market share (%)")
    ax.set_title("Market composition per year — stacked (exact evolution, years 0–50)")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 100)
    ax.set_xticks(range(0, 51, 5))
    ax.grid(alpha=0.25)
    ax.legend(loc="center right", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "stacked_area_market_share.png", dpi=200)
    plt.close(fig)


def plot_yearly_stacked_bars(single_hist):
    """Stacked bars for selected years, with the exact % printed inside,
    for reading the share of each brand in a specific year at a glance."""
    chosen = [0, 1, 2, 3, 5, 10, 20, 30, 40, 50]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    bottom = np.zeros(len(chosen))
    for i, b in enumerate(BRANDS):
        vals = single_hist[chosen, i] * 100
        ax.bar([str(y) for y in chosen], vals, bottom=bottom,
               color=COLORS[b], label=f"Brand {b}")
        for x, (v, bot) in enumerate(zip(vals, bottom)):
            if v >= 7:
                ax.text(x, bot + v / 2, f"{v:.1f}%", ha="center", va="center",
                        color="white", fontsize=9, fontweight="bold")
        bottom += vals
    ax.set_xlabel("Year")
    ax.set_ylabel("Customers (%)")
    ax.set_title("Simulated share of each brand in selected years (Monte Carlo run)")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=10, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3)
    fig.tight_layout()
    fig.savefig(OUT / "yearly_stacked_bars.png", dpi=200)
    plt.close(fig)


def plot_monte_carlo_convergence(finals):
    cumulative_mean = np.cumsum(finals, axis=0) / np.arange(1, len(finals) + 1)[:, None]
    colors = ["#1f7a6d", "#d95f43", "#d9a441"]
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, b in enumerate(BRANDS):
        ax.plot(cumulative_mean[:, i] * 100, color=colors[i],
                label=f"Brand {b} — running mean")
        ax.axhline(STEADY_STATE[i] * 100, color=colors[i], linestyle="--",
                   linewidth=1.2, label=f"Brand {b} — steady state {STEADY_STATE[i]*100:.0f}%")
    ax.set_xlabel("Number of Monte Carlo runs")
    ax.set_ylabel("Mean final market share (%)")
    ax.set_title("Monte Carlo convergence — mean final share vs. number of runs")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(OUT / "monte_carlo_convergence.png", dpi=200)
    plt.close(fig)


def plot_final_distribution(finals):
    colors = ["#1f7a6d", "#d95f43", "#d9a441"]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), sharex=False)
    for i, (ax, b) in enumerate(zip(axes, BRANDS)):
        ax.hist(finals[:, i] * 100, bins=25, color=colors[i], alpha=0.8)
        ax.axvline(STEADY_STATE[i] * 100, color="black", linestyle="--",
                   label=f"Steady state {STEADY_STATE[i]*100:.0f}%")
        ax.axvline(finals[:, i].mean() * 100, color="red", linestyle="-",
                   label=f"MC mean {finals[:, i].mean()*100:.2f}%")
        ax.set_title(f"Brand {b} — final share over {len(finals)} runs")
        ax.set_xlabel("Share (%)")
        ax.legend(fontsize=7)
    axes[0].set_ylabel("Runs")
    fig.tight_layout()
    fig.savefig(OUT / "monte_carlo_distribution.png", dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------- main
if __name__ == "__main__":
    print("Transition matrix P:\n", P)
    print("Initial shares:", INITIAL_SHARES)

    pi_star = solve_steady_state()
    print(f"\nSteady state solved numerically : A={pi_star[0]:.4f}  B={pi_star[1]:.4f}  C={pi_star[2]:.4f}")
    print(f"Steady state from the slides    : A={STEADY_STATE[0]:.4f}  B={STEADY_STATE[1]:.4f}  C={STEADY_STATE[2]:.4f}")
    print("Check pi*P == pi:", np.allclose(pi_star @ P, pi_star))

    single_df, single_hist = single_run()
    print("\nSingle Monte Carlo run (1,000 agents) — first 11 years:")
    print((single_df.head(11).assign(**{c: (single_df[c] * 100).round(1)
                                        for c in single_df.columns if c != "Year"})
           ).to_string(index=False))
    print(f"Single run, year {N_YEARS}: "
          f"A={single_hist[-1,0]*100:.1f}%  B={single_hist[-1,1]*100:.1f}%  C={single_hist[-1,2]*100:.1f}%")

    _, expected_hist = expected_evolution()
    print(f"Exact evolution, year {N_YEARS}: "
          f"A={expected_hist[-1,0]*100:.2f}%  B={expected_hist[-1,1]*100:.2f}%  C={expected_hist[-1,2]*100:.2f}%")

    mc_df, finals = monte_carlo()
    means, stds = finals.mean(axis=0), finals.std(axis=0)
    summary = pd.DataFrame({
        "Brand": BRANDS,
        "Monte Carlo mean (%)": np.round(means * 100, 2),
        "Monte Carlo std (%)": np.round(stds * 100, 2),
        "Steady state (%)": STEADY_STATE * 100,
        "Abs. error (pp)": np.round(np.abs(means - STEADY_STATE) * 100, 2),
    })
    summary.to_csv(OUT / "monte_carlo_summary.csv", index=False)
    print(f"\nMonte Carlo over {N_RUNS} independent runs (final year = {N_YEARS}):")
    print(summary.to_string(index=False))

    plot_market_share(single_hist, expected_hist)
    plot_trend_percent_by_year(single_hist)
    plot_stacked_area(expected_hist)
    plot_yearly_stacked_bars(single_hist)
    plot_monte_carlo_convergence(finals)
    plot_final_distribution(finals)
    print(f"\nSaved CSVs and plots to: {OUT}")
