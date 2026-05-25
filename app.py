"""
Two-country, two-sector growth toy model --- companion to Lecture 2 of the
Globalisation course at Orebro University.

Both sectors use labour-augmenting tech (Uzawa-consistent, Solow/Romer canon)
AND symmetric absorptive-capacity spillover (Benhabib--Spiegel 1994):

  - Country 1 = sector Y (also carries Krugman scale extension)
        Y(t)     = K_Y(t)^alpha * [A_Y(t) * L_Y(t)]^(1-alpha)
        A_Y(t+1) = A_Y(t) * [ 1 + g + lam * L_Y(t)
                                + phi_Y * max(0, A_X(t)/A_Y(t) - 1) ]

  - Country 2 = sector X
        X(t)     = K_X(t)^beta * [A_X(t) * L_X(t)]^(1-beta)
        A_X(t+1) = A_X(t) * [ 1 + g
                                + phi_X * max(0, A_Y(t)/A_X(t) - 1) ]

Each absorptive-capacity term is non-negative: the leader gets zero, the
follower absorbs a fraction phi of the percentage tech gap.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

# -----------------------------------------------------------------------
# Page setup
# -----------------------------------------------------------------------
st.set_page_config(
    page_title="Growth toy model -- Globalisation Lec 2",
    page_icon="🌍",
    layout="wide",
)

ORE_DARKBLUE = "#1B3A5C"
ORE_TEAL     = "#2E7D6F"
ORE_ORANGE   = "#E8873A"
ORE_GRAY     = "#B0B0B0"

DELTA = 0.05
T     = 100


# -----------------------------------------------------------------------
# Defaults + scenarios. All rate sliders use PERCENT units in session_state.
#   lam_pct  = "% extra TFP growth at L = 100"   (lam = lam_pct/10000)
#   phi*_pct = "% of tech gap absorbed per year" (phi = phi_pct/100)
# -----------------------------------------------------------------------
DEFAULTS = dict(
    # Country 1 (sector Y, Krugman scale + absorptive capacity)
    L0=100, K0=100, AY0=1.0, alpha=0.33,
    s_pct=20, g_pct=1.0, n_pct=0.5,
    lam_pct=0.0, phi_pct=0,
    # Country 2 (sector X, absorptive capacity only)
    L02=100, K02=100, AX0=1.0, beta=0.33,
    s2_pct=20, g2_pct=1.0, n2_pct=0.5,
    phi2_pct=0,
)

SCENARIOS = {
    "twins": dict(
        label="👯 Twin sisters",
        question="Two identical economies. What is their long-run growth rate, "
                 "and does saving more change it?",
        focus="growth",
        params={},
    ),
    "smart": dict(
        label="🧠 The R&D country",
        question="Country 1 turns on the Krugman scale effect (more workers → "
                 "more ideas). How does its growth path differ from country 2?",
        focus="growth",
        params=dict(lam_pct=2.0, phi_pct=0, phi2_pct=0),
    ),
    "catchup": dict(
        label="🚀 The follower catches up",
        question="Country 2 starts ahead in technology ($A_X = 1$ vs $A_Y = 0.6$). "
                 "With absorptive capacity, can country 1 close the gap?",
        focus="ypl",
        params=dict(AY0=0.6, AX0=1.0, g_pct=0.5, g2_pct=1.5,
                    lam_pct=0.0, phi_pct=10, phi2_pct=0),
    ),
    "trap": dict(
        label="🕳️ The forgotten country",
        question="Country 1 races ahead via scale; country 2 stagnates. "
                 "Now turn on country 2's absorptive capacity $\\varphi_X$ — "
                 "can the trap be defused?",
        focus="ypl",
        params=dict(lam_pct=1.5, phi_pct=0, g_pct=0.5, g2_pct=0.2,
                    phi2_pct=0),
    ),
}


def reset_scenario(scenario_key: str) -> None:
    """Write DEFAULTS + the chosen scenario's overrides into session_state."""
    sc = SCENARIOS.get(scenario_key)
    if sc is None:
        return
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    for k, v in sc["params"].items():
        st.session_state[k] = v
    st.session_state.scenario_key = scenario_key


# initialise on first run
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)
st.session_state.setdefault("scenario_key", "twins")


# -----------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------
st.title("🌍 Two-country growth toy model")
st.markdown(
    "Companion to **Lecture 2 (Trade, FDI and growth)** --- "
    "Globalisation course, Orebro University. "
    "Both countries have **absorptive capacity** for the other's frontier "
    "(only the follower absorbs); country 1 also carries the **Krugman scale** "
    "extension. Who *leads* depends on the parameters you set."
)


# -----------------------------------------------------------------------
# Scenario buttons
# -----------------------------------------------------------------------
st.subheader("Pick a scenario")
cols = st.columns(4)
for i, (key, sc) in enumerate(SCENARIOS.items()):
    with cols[i]:
        is_active = (st.session_state.scenario_key == key)
        if st.button(
            sc["label"],
            use_container_width=True,
            type=("primary" if is_active else "secondary"),
            key=f"btn_{key}",
        ):
            reset_scenario(key)
            st.rerun()

active = SCENARIOS[st.session_state.scenario_key]
st.info(f"**Guiding question:** {active['question']}")


# -----------------------------------------------------------------------
# Sidebar -- quick controls + advanced
# -----------------------------------------------------------------------
ss = st.session_state

st.sidebar.header("Country 1 (sector Y)")
st.sidebar.markdown("Carries Krugman scale **and** absorptive capacity.")

with st.sidebar.expander("Quick controls", expanded=True):
    st.slider("Savings rate (% of output)", 5, 50, step=1, key="s_pct",
              help="Fraction of output invested each year.")
    st.slider("TFP growth $g$ (% per year)", 0.0, 5.0, step=0.1, key="g_pct",
              help="Baseline productivity growth, before scale or spillover.")
    st.slider("Scale effect $\\lambda$ — extra TFP growth at $L=100$ (% pts)",
              0.0, 3.0, step=0.05, key="lam_pct",
              help="If set to 2.0, the scale term adds 2 percentage points of "
                   "TFP growth at today's labour force L=100. Rises further as L grows.")
    st.slider("Absorptive capacity $\\varphi_Y$ — % of gap absorbed/year",
              0, 30, step=1, key="phi_pct",
              help="If country 2 is 50% ahead, this absorbs φ_Y × 50% per year. "
                   "Term is zero whenever country 1 is at or above country 2.")

with st.sidebar.expander("Advanced (initial conditions, factor shares)"):
    st.slider("L₀ (initial labour)", 10, 500, step=10, key="L0",  format="%d")
    st.slider("K₀ (initial capital)", 10, 500, step=10, key="K0",  format="%d")
    st.slider("$A_{Y,0}$ (initial productivity)", 0.1, 5.0, step=0.1,
              key="AY0", format="%.1f")
    st.slider("$\\alpha$ (capital share)", 0.20, 0.50, step=0.01,
              key="alpha", format="%.2f")
    st.slider("Population growth $n$ (% per year)", 0.0, 3.0, step=0.1, key="n_pct")

st.sidebar.divider()
st.sidebar.header("Country 2 (sector X)")
st.sidebar.markdown("Absorptive capacity only — no scale effect.")

with st.sidebar.expander("Quick controls", expanded=True):
    st.slider("Savings rate (% of output)", 5, 50, step=1, key="s2_pct")
    st.slider("TFP growth $g$ (% per year)", 0.0, 5.0, step=0.1, key="g2_pct")
    st.slider("Absorptive capacity $\\varphi_X$ — % of gap absorbed/year",
              0, 30, step=1, key="phi2_pct",
              help="If country 1 is 50% ahead, this absorbs φ_X × 50% per year. "
                   "Term is zero whenever country 2 is at or above country 1.")

with st.sidebar.expander("Advanced (initial conditions, factor shares)"):
    st.slider("L₀ (initial labour)", 10, 500, step=10, key="L02",  format="%d")
    st.slider("K₀ (initial capital)", 10, 500, step=10, key="K02",  format="%d")
    st.slider("$A_{X,0}$ (initial productivity)", 0.1, 5.0, step=0.1,
              key="AX0", format="%.1f")
    st.slider("$\\beta$ (capital share)", 0.20, 0.50, step=0.01,
              key="beta", format="%.2f")
    st.slider("Population growth $n$ (% per year)", 0.0, 3.0, step=0.1, key="n2_pct")


# -----------------------------------------------------------------------
# Convert percentage UI values to decimal model parameters
# -----------------------------------------------------------------------
s     = ss.s_pct / 100
g     = ss.g_pct / 100
n     = ss.n_pct / 100
lam   = ss.lam_pct / 10000     # phi*L=100 -> lam*100 = lam_pct/100
phi_y = ss.phi_pct / 100

s2    = ss.s2_pct / 100
g2    = ss.g2_pct / 100
n2    = ss.n2_pct / 100
phi_x = ss.phi2_pct / 100


# -----------------------------------------------------------------------
# Simulation -- symmetric lock-step (each uses the other's *previous* A)
# -----------------------------------------------------------------------
def simulate_both(L0_Y, K0_Y, A0_Y, s_Y, alpha, n_Y, g_Y, lam_, phi_Y,
                  L0_X, K0_X, A0_X, s_X, beta,  n_X, g_X,        phi_X):
    K_Y = np.zeros(T+1); L_Y = np.zeros(T+1); A_Y = np.zeros(T+1); Y = np.zeros(T+1)
    K_X = np.zeros(T+1); L_X = np.zeros(T+1); A_X = np.zeros(T+1); X = np.zeros(T+1)
    K_Y[0], L_Y[0], A_Y[0] = K0_Y, L0_Y, A0_Y
    K_X[0], L_X[0], A_X[0] = K0_X, L0_X, A0_X

    for t in range(T):
        # outputs
        Y[t] = K_Y[t]**alpha * (A_Y[t] * L_Y[t]) ** (1 - alpha)
        X[t] = K_X[t]**beta  * (A_X[t] * L_X[t]) ** (1 - beta)
        # capital + labour update
        K_Y[t+1] = (1 - DELTA) * K_Y[t] + s_Y * Y[t]
        L_Y[t+1] = L_Y[t] * (1 + n_Y)
        K_X[t+1] = (1 - DELTA) * K_X[t] + s_X * X[t]
        L_X[t+1] = L_X[t] * (1 + n_X)
        # productivity for Y: Krugman scale + spillover from X if X ahead
        gy = g_Y + lam_ * L_Y[t]
        if phi_Y > 0 and A_Y[t] > 0:
            gap_y = A_X[t] / A_Y[t] - 1.0
            if gap_y > 0:
                gy += phi_Y * gap_y
        A_Y[t+1] = A_Y[t] * (1 + gy)
        # productivity for X: exogenous + spillover from Y if Y ahead
        gx = g_X
        if phi_X > 0 and A_X[t] > 0:
            gap_x = A_Y[t] / A_X[t] - 1.0
            if gap_x > 0:
                gx += phi_X * gap_x
        A_X[t+1] = A_X[t] * (1 + gx)

    Y[T] = K_Y[T]**alpha * (A_Y[T] * L_Y[T]) ** (1 - alpha)
    X[T] = K_X[T]**beta  * (A_X[T] * L_X[T]) ** (1 - beta)
    return (dict(Y=Y, K=K_Y, L=L_Y, A=A_Y),
            dict(Y=X, K=K_X, L=L_X, A=A_X))


res1, res2 = simulate_both(
    ss.L0,  ss.K0,  ss.AY0, s,  ss.alpha, n,  g,  lam, phi_y,
    ss.L02, ss.K02, ss.AX0, s2, ss.beta,  n2, g2,      phi_x,
)
years = np.arange(T+1)


# -----------------------------------------------------------------------
# Headline KPIs
# -----------------------------------------------------------------------
ypl1_final = res1["Y"][-1] / res1["L"][-1]
ypl2_final = res2["Y"][-1] / res2["L"][-1]
gpl_ratio  = ypl1_final / ypl2_final if ypl2_final > 0 else float("nan")
avg_g1 = float(np.mean(np.diff(np.log(res1["Y"][50:101])))) * 100
avg_g2 = float(np.mean(np.diff(np.log(res2["Y"][50:101])))) * 100

k1, k2, k3 = st.columns(3)
with k1:
    st.metric("Country 1 — GDP per worker, year 100", f"{ypl1_final:.2f}")
with k2:
    st.metric("Country 2 — GDP per worker, year 100", f"{ypl2_final:.2f}")
with k3:
    delta_pct = (gpl_ratio - 1) * 100
    st.metric("Country 1 vs Country 2  (Y/L ratio)",
              f"{gpl_ratio:.2f}×",
              delta=f"{delta_pct:+.0f}%")
st.caption(
    f"Average annual growth, years 50–100:  "
    f"Country 1 = {avg_g1:.2f}% , Country 2 = {avg_g2:.2f}%"
)


# -----------------------------------------------------------------------
# Plots with focus highlight per scenario
# -----------------------------------------------------------------------
def style_axes(ax, is_focus=False):
    ax.grid(alpha=0.3, linewidth=0.5)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    if is_focus:
        for spine in ("left", "bottom"):
            ax.spines[spine].set_linewidth(2.5)
            ax.spines[spine].set_color(ORE_TEAL)


def chart_two(title, ylabel, y1, y2, is_focus=False, xs=None):
    fig, ax = plt.subplots(figsize=(6, 3.4))
    xx = xs if xs is not None else years
    ax.plot(xx, y1, color=ORE_DARKBLUE, linewidth=2.2, label="Country 1")
    ax.plot(xx, y2, color=ORE_ORANGE,   linewidth=2.2, label="Country 2",
            linestyle="--")
    ax.set_xlabel("Year"); ax.set_ylabel(ylabel)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    style_axes(ax, is_focus=is_focus)
    st.subheader(("⭐ " if is_focus else "") + title)
    st.pyplot(fig)


focus = active["focus"]
col1, col2 = st.columns(2)
with col1:
    chart_two("Output  Y(t)", "level",
              res1["Y"], res2["Y"], is_focus=(focus == "y"))
with col2:
    chart_two("Output per worker  Y/L", "Y / L",
              res1["Y"]/res1["L"], res2["Y"]/res2["L"], is_focus=(focus == "ypl"))

col3, col4 = st.columns(2)
with col3:
    chart_two("Capital  K(t)", "K", res1["K"], res2["K"], is_focus=(focus == "k"))
with col4:
    g1 = np.diff(np.log(np.where(res1["Y"] > 0, res1["Y"], np.nan))) * 100
    g2 = np.diff(np.log(np.where(res2["Y"] > 0, res2["Y"], np.nan))) * 100
    chart_two("Output growth rate (annual %)", "annual %",
              g1, g2, is_focus=(focus == "growth"), xs=years[1:])


# -----------------------------------------------------------------------
# Equations + references
# -----------------------------------------------------------------------
with st.expander("📖 The model in equations + references"):
    st.markdown("**Country 1 — sector Y (labour-augmenting, scale + spillover):**")
    st.latex(r"Y(t) = K_Y(t)^{\alpha}\,\bigl[A_Y(t)\,L_Y(t)\bigr]^{1-\alpha}")
    st.latex(r"A_Y(t+1) = A_Y(t)\Bigl[\,1 + g + \lambda\,L_Y(t)"
             r" + \varphi_Y\,\max\!\bigl(0,\;\tfrac{A_X(t)}{A_Y(t)} - 1\bigr)\,\Bigr]")
    st.markdown("**Country 2 — sector X (labour-augmenting, spillover only):**")
    st.latex(r"X(t) = K_X(t)^{\beta}\,\bigl[A_X(t)\,L_X(t)\bigr]^{1-\beta}")
    st.latex(r"A_X(t+1) = A_X(t)\Bigl[\,1 + g"
             r" + \varphi_X\,\max\!\bigl(0,\;\tfrac{A_Y(t)}{A_X(t)} - 1\bigr)\,\Bigr]")
    st.markdown(
        "Common: $K(t+1) = (1-\\delta)\\,K(t) + s\\,Y(t)$, "
        "$L(t+1) = L(t)(1+n)$, $\\delta = 5\\%$. "
        "Each spillover term is **non-negative** — the leader gets zero, the follower absorbs.\n\n"
        "**Why these forms?**\n"
        "- Labour-augmenting tech: canonical since Uzawa (1961); "
        "Acemoglu (2009, *Introduction to Modern Economic Growth*).\n"
        "- Spillover (gap form): Benhabib & Spiegel (1994, *JME*); "
        "Nelson & Phelps (1966, *AER*); surveyed in Keller (2004, *JEL*).\n"
        "- Scale effect: Romer (1990, *JPE*) idea production, simplified."
    )


# -----------------------------------------------------------------------
# Reflection prompts
# -----------------------------------------------------------------------
st.divider()
st.header("🤔 Reflect on what you see")
st.caption("Try the suggested change in the sidebar, then click to reveal the explanation.")

with st.expander("**Q1.** Twin sisters scenario. Try savings from 10 % to 40 %. Does the long-run growth rate change?"):
    st.markdown(
        "**Answer.** No. Both economies converge to $n + g$ (here $\\approx 1.5\\%$). "
        "Higher $s$ raises the steady-state *level* of capital and output but "
        "**not** the long-run growth *rate*. This is Solow's level-vs-growth "
        "distinction, and what motivates the search for endogenous growth (Romer 1990)."
    )

with st.expander("**Q2.** R&D country scenario. Why does country 1 outgrow country 2 *permanently*?"):
    st.markdown(
        "**Answer.** With $\\lambda > 0$, country 1's TFP growth gains "
        "$\\lambda \\cdot L_Y(t)$ every period. At the preset (+2 pp at $L=100$), "
        "country 1 sits at $\\approx 3$–$4\\%$ output growth while country 2 stays "
        "near $1.5\\%$. Because $L_Y$ keeps growing at rate $n$, the gap *widens* "
        "over time. This is Romer-style endogenous growth: workforce scale feeds "
        "idea production."
    )

with st.expander("**Q3.** Follower catches up. Why does country 1 stop just below country 2, not overtake?"):
    st.markdown(
        "**Answer.** Country 1's spillover term is $\\varphi_Y \\cdot \\max(0, A_X/A_Y - 1)$ — "
        "the Benhabib–Spiegel (1994) absorptive-capacity form. When country 1 is "
        "behind, it absorbs a share of the *percentage gap*; when it reaches parity "
        "the term is zero. No mechanical overshoot. Country 1 also has a lower base "
        "$g$ in the preset, so it asymptotes just under country 2 (ratio $\\approx 0.91$). "
        "Set $\\varphi_Y = 0$ to see country 1 fall behind permanently."
    )

with st.expander("**Q4.** Forgotten country. Country 1 races ahead via scale. Can country 2's absorptive capacity defuse the trap?"):
    st.markdown(
        "**Answer.** Yes — partially. Without $\\varphi_X$, country 2 stagnates "
        "at $g = 0.2\\%$ and falls behind forever. As you raise $\\varphi_X$ (country 2's "
        "absorptive capacity), country 2 absorbs $\\varphi_X$ times the percentage "
        "gap to country 1 each period, lifting its growth substantially. "
        "Note the asymmetry: $\\varphi_Y$ does nothing here because country 1 is the "
        "leader; only the *follower*'s absorptive capacity matters. This mirrors the "
        "Nelson–Phelps (1966) story: catch-up growth needs the laggard to *have* the "
        "machinery to absorb. Real-world examples: post-war Japan, Korea, China — "
        "they invested in human capital and openness *before* they caught up."
    )

with st.expander("**Q5.** Set $\\alpha = 0.5$ (Advanced expander). What happens to country 1's convergence?"):
    st.markdown(
        "**Answer.** Higher $\\alpha$ slows convergence: capital's diminishing "
        "returns are weaker, so $K$ accumulation keeps contributing to output for "
        "longer. In the limit $\\alpha \\to 1$ (the AK model) diminishing returns "
        "vanish entirely — no convergence; output keeps drifting up."
    )

st.divider()
st.caption(
    "Built for Globalisation Lec 2 by Magnus Lodefalk. "
    "Source code in the project repository."
)
