"""
ECO346 Data Visualization Techniques for Economists - Assignment 2 (Fall 2026, Section B)
Registration number: FA24-BED-082
Countries: Tanzania (TZA, focus), Cambodia (KHM), Nepal (NPL), Botswana (BWA),
           Belgium (BEL) + Pakistan (PAK, common benchmark)

Run from the repository root:   python code/assignment2.py
Requires: pandas, numpy, matplotlib, scipy, statsmodels
All data are read directly from the course repository (no local copies).
Figures are written as SVG to figures/; key numbers are printed and saved to
figures/results.txt.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
from statsmodels.tsa.filters.hp_filter import hpfilter

# ----------------------------------------------------------------------------
# 0. Set-up
# ----------------------------------------------------------------------------
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
wdi = pd.read_csv(BASE + "wdi_multi.csv")
ctry = pd.read_csv(BASE + "countries.csv")
mpd = pd.read_csv(BASE + "mpd2023.csv")

FOCUS = "TZA"
MINE = ["TZA", "KHM", "NPL", "BWA", "BEL", "PAK"]
NAMES = {"TZA": "Tanzania", "KHM": "Cambodia", "NPL": "Nepal",
         "BWA": "Botswana", "BEL": "Belgium", "PAK": "Pakistan"}
# Fixed colour per country (same colour in every figure)
COL = {"TZA": "#257de0", "KHM": "#f47230", "NPL": "#00b894",
       "BWA": "#d28e05", "BEL": "#e24d8b", "PAK": "#008a17"}

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#888888", "axes.grid": True, "grid.color": "#e7e7e7",
    "grid.linewidth": 0.6, "svg.fonttype": "none",
})

results = []
def report(line):
    print(line)
    results.append(line)

# ----------------------------------------------------------------------------
# 1. Cross-section (Questions 1-2)
#    latest non-missing value 2019-2024 for each indicator, all 8 required
# ----------------------------------------------------------------------------
IND8 = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet",
        "lfp_female", "fertility", "urban"]

w = wdi[(wdi["year"] >= 2019) & (wdi["year"] <= 2024)].sort_values(["iso3", "year"])
latest = {}
for v in IND8:
    s = w.dropna(subset=[v]).groupby("iso3")[v].last()   # last = latest year
    latest[v] = s
cs = pd.DataFrame(latest).dropna()
report(f"Cross-section countries with all eight indicators: {len(cs)}")   # 137

# Goalpost scores
GOAL = {"gdppc_ppp": (np.log(100), np.log(75000)),
        "life_exp": (20, 85),
        "u5mr": (200, 0),          # reversed: min = 200, max = 0
        "ter_gross": (0, 100),
        "internet": (0, 100),
        "lfp_female": (0, 100)}
SC = list(GOAL.keys())
LAB = {"gdppc_ppp": "GDP pc (log)", "life_exp": "Life exp.", "u5mr": "U5 mortality (rev.)",
       "ter_gross": "Tertiary enrol.", "internet": "Internet", "lfp_female": "Female LFP",
       "fertility": "Fertility", "urban": "Urban"}

score = pd.DataFrame(index=cs.index)
for v, (lo, hi) in GOAL.items():
    x = np.log(cs[v]) if v == "gdppc_ppp" else cs[v]
    score[v] = ((x - lo) / (hi - lo)).clip(0, 1)

five = SC[:5]
idx = pd.DataFrame(index=cs.index)
idx["I1"] = score[five].mean(axis=1)
idx["I2"] = np.exp(np.log(score[five]).mean(axis=1))   # geometric mean (0 if any score is 0)
idx["I3"] = score[SC].mean(axis=1)
for k in ["I1", "I2", "I3"]:
    idx["r" + k] = idx[k].rank(ascending=False, method="min").astype(int)

report("\nQ1 index values and world ranks (out of 137):")
report(idx.loc[MINE].round(3).to_string())
report(f"Focus country {FOCUS}: rank I1 = {idx.loc[FOCUS,'rI1']}, "
       f"I2 = {idx.loc[FOCUS,'rI2']}, I3 = {idx.loc[FOCUS,'rI3']}")
report("Mean absolute rank change, my six: I1->I2 = "
       f"{(idx.loc[MINE,'rI2']-idx.loc[MINE,'rI1']).abs().mean():.1f}, I1->I3 = "
       f"{(idx.loc[MINE,'rI3']-idx.loc[MINE,'rI1']).abs().mean():.1f}")
report("Mean absolute rank change, all 137: I1->I2 = "
       f"{(idx['rI2']-idx['rI1']).abs().mean():.1f}, I1->I3 = "
       f"{(idx['rI3']-idx['rI1']).abs().mean():.1f}")
report("Goalpost scores of my six countries:")
report(score.loc[MINE].round(3).to_string())

# --- Figure 1: slopegraph of ranks under I1, I2, I3 --------------------------
fig, ax = plt.subplots(figsize=(7.5, 6.5))
xs = [0, 1, 2]
def spread(vals, gap):
    """Nudge label positions apart so that no two are closer than `gap`."""
    order = sorted(vals, key=vals.get)
    out, prev = {}, -1e9
    for k in order:
        out[k] = max(vals[k], prev + gap)
        prev = out[k]
    return out

pos = {k: spread({c: idx.loc[c, k] for c in MINE}, 4.5) for k in ["rI1", "rI2", "rI3"]}
for c in MINE:
    r = idx.loc[c, ["rI1", "rI2", "rI3"]].values
    lw = 3 if c == FOCUS else 2
    bold = "bold" if c == FOCUS else "normal"
    ax.plot(xs, r, color=COL[c], lw=lw, marker="o", ms=8,
            markeredgecolor="white", markeredgewidth=1.5, zorder=3)
    ax.text(-0.08, pos["rI1"][c], f"{NAMES[c]}  {r[0]}", ha="right", va="center",
            fontsize=9.5, fontweight=bold)
    ax.text(2.08, pos["rI3"][c], f"{r[2]}  {NAMES[c]}", ha="left", va="center",
            fontsize=9.5, fontweight=bold)
    ax.text(1.06, pos["rI2"][c], f"{r[1]}", ha="left", va="center", fontsize=8.5,
            color="#444444")
ax.set_xticks(xs)
ax.set_xticklabels(["I1\narithmetic mean\n(5 scores)", "I2\ngeometric mean\n(5 scores)",
                    "I3\narithmetic mean\n(6 scores, + female LFP)"])
ax.invert_yaxis()
ax.set_ylim(140, -3)
ax.set_xlim(-0.75, 2.75)
ax.set_ylabel("World rank (1 = highest, out of 137)")
ax.grid(axis="x", visible=False)
ax.set_title("Figure 1. World ranks of my six countries under three composite indices",
             loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, 0.01, "Source: WDI (course repository), latest value 2019-2024. "
         "Tanzania (focus) in bold.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(FIG, "fig1_slopegraph_ranks.svg"))
plt.close(fig)

# ----------------------------------------------------------------------------
# 2. Correlations and profiles
# ----------------------------------------------------------------------------
cs2 = cs.copy()
cs2["gdppc_ppp"] = np.log(cs2["gdppc_ppp"])
rho = cs2[IND8].corr(method="spearman")
# reorder by hierarchical clustering on distance 1 - rho (things that move together sit together)
Z = linkage(squareform((1 - rho).values, checks=False), method="average")
order = [IND8[i] for i in leaves_list(Z)]
rho_o = rho.loc[order, order]

mean_abs = (rho.abs().sum() - 1) / (len(IND8) - 1)
report("\nQ2 Spearman correlation matrix (ordered):")
report(rho_o.round(2).to_string())
report("Mean |rho| with the other seven indicators:")
report(mean_abs.sort_values().round(3).to_string())
report(f"Least correlated indicator: {mean_abs.idxmin()}")

# --- Figure 2a: heatmap -----------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 6.2))
im = ax.imshow(rho_o.values, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(8)); ax.set_yticks(range(8))
ax.set_xticklabels([LAB[v] for v in order], rotation=40, ha="right")
ax.set_yticklabels([LAB[v] for v in order])
ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
for i in range(8):
    for j in range(8):
        val = rho_o.values[i, j]
        ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8.5,
                color="white" if abs(val) > 0.6 else "#222222")
cb = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
cb.set_label("Spearman rank correlation")
ax.set_title("Figure 2a. Spearman correlations, eight indicators (n = 137)",
             loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, 0.01, "Order from hierarchical clustering on 1 - rho. GDP per capita in logs. "
         "Source: WDI, latest 2019-2024.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(FIG, "fig2a_heatmap_spearman.svg"))
plt.close(fig)

# --- Figure 2b: small multiples of profiles ---------------------------------
world_med = score[SC].median()
fig, axes = plt.subplots(2, 3, figsize=(11, 6.6), sharex=True, sharey=True)
yy = np.arange(len(SC))[::-1]
for ax, c in zip(axes.flat, MINE):
    ax.barh(yy, world_med.values, color="none", edgecolor="#bbbbbb", height=0.62,
            linestyle="--", label="World median (137)")
    ax.barh(yy, score.loc[c, SC].values, color=COL[c], height=0.5)
    for y, v in zip(yy, score.loc[c, SC].values):
        ax.text(v + 0.02, y, f"{v:.2f}", va="center", fontsize=8)
    ax.set_title(NAMES[c] + (" (focus)" if c == FOCUS else ""), loc="left",
                 fontsize=10.5, fontweight="bold" if c == FOCUS else "normal")
    ax.set_yticks(yy); ax.set_yticklabels([LAB[v] for v in SC])
    ax.set_xlim(0, 1.15); ax.set_xticks([0, 0.5, 1])
    ax.grid(axis="y", visible=False)
fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper right", fontsize=8.5, frameon=False)
fig.suptitle("Figure 2b. Profiles on the six goalpost scores (0 = worst goalpost, 1 = best)",
             x=0.01, ha="left", fontsize=11, fontweight="bold")
fig.text(0.01, 0.01, "Dashed outline = world median score across 137 countries. "
         "Source: WDI, latest 2019-2024.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 0.96))
fig.savefig(os.path.join(FIG, "fig2b_profiles_small_multiples.svg"))
plt.close(fig)

# ----------------------------------------------------------------------------
# 3. Panel (Questions 3-4)
# ----------------------------------------------------------------------------
p = mpd[(mpd["year"] >= 1950) & (mpd["year"] <= 2022)]
p = p[~p["countrycode"].isin(["RUS", "SUN", "CSK", "YUG"])]
wide = p.pivot(index="year", columns="countrycode", values="gdppc")
wide = wide.reindex(range(1950, 2023)).dropna(axis=1, how="any")
report(f"\nPanel countries with gdppc in all 73 years: {wide.shape[1]}")   # 141
assert all(c in wide.columns for c in MINE)
lw_ = np.log(wide)

# --- Question 3: focus country, four views ----------------------------------
y = wide[FOCUS]
ly = np.log(y)
BASE_YEAR = 1961          # Tanganyika's independence
g = 100 * (ly[2022] - ly[1950]) / 72
ma5 = ly.rolling(5, center=True).mean()
cycle, trend = hpfilter(ly, lamb=100)
report(f"\nQ3 base year = {BASE_YEAR}")
report(f"Q3 average annual growth of GDP pc {FOCUS} 1950-2022 = {g:.2f}% per year")
report(f"Q3 GDP pc {FOCUS}: 1950 = {y[1950]:.0f}, {BASE_YEAR} = {y[BASE_YEAR]:.0f}, "
       f"min = {y.min():.0f} ({y.idxmin()}), 2022 = {y[2022]:.0f}")
report("Q3 last years, log GDP pc / centred MA(5) / HP trend:")
report(pd.DataFrame({"log_gdppc": ly, "MA5": ma5, "HP": trend}).loc[2014:2022].round(4).to_string())

fig, axes = plt.subplots(2, 2, figsize=(11, 7.6))
c = COL[FOCUS]
ax = axes[0, 0]
ax.plot(y.index, y.values, color=c, lw=2)
ax.set_title("(a) Level, linear axis", loc="left", fontweight="bold")
ax.set_ylabel("GDP per capita (2011 int. $)")
ax = axes[0, 1]
ax.plot(y.index, y.values, color=c, lw=2)
ax.set_yscale("log")
ticks = [500, 700, 1000, 1500, 2000, 3000]
ax.set_yticks(ticks); ax.set_yticklabels([f"{t:,}" for t in ticks])
ax.minorticks_off()
ax.set_title("(b) Level, log axis", loc="left", fontweight="bold")
ax.set_ylabel("GDP per capita (log scale)")
ax = axes[1, 0]
ind = 100 * y / y[BASE_YEAR]
ax.plot(ind.index, ind.values, color=c, lw=2)
ax.axhline(100, color="#888888", lw=1, ls="--")
ax.axvline(BASE_YEAR, color="#888888", lw=1, ls=":")
ax.text(BASE_YEAR + 1, ind.max() * 0.97, f"base year {BASE_YEAR}\n(independence)", fontsize=8.5,
        color="#444444", va="top")
ax.set_title(f"(c) Index, {BASE_YEAR} = 100", loc="left", fontweight="bold")
ax.set_ylabel("Index")
ax = axes[1, 1]
ax.plot(ly.index, ly.values, color="#9a9a9a", lw=1.2, label="log GDP pc")
ax.plot(ma5.index, ma5.values, color=c, lw=2, label="Centred 5-yr moving average")
ax.plot(trend.index, trend.values, color="#f47230", lw=2, ls="--", label="HP trend (lambda = 100)")
ax.set_title("(d) Log GDP pc with MA(5) and HP trend", loc="left", fontweight="bold")
ax.set_ylabel("ln(GDP per capita)")
ax.legend(fontsize=8, frameon=False, loc="upper left")
for a in axes.flat:
    a.set_xlim(1948, 2024)
fig.suptitle("Figure 3. Tanzania: GDP per capita 1950-2022, four views",
             x=0.01, ha="left", fontsize=12, fontweight="bold")
fig.text(0.01, 0.01, f"Source: Maddison Project Database 2023. "
         f"Average annual growth 1950-2022 = {g:.2f}% per year.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 0.96))
fig.savefig(os.path.join(FIG, "fig3_focus_four_views.svg"))
plt.close(fig)

# --- Question 4a: spaghetti ---------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 6.8))
for cc in wide.columns:
    if cc not in MINE:
        ax.plot(wide.index, wide[cc], color="#c8c8c8", lw=0.5, alpha=0.8, zorder=1)
ends = {}
for cc in MINE:
    ax.plot(wide.index, wide[cc], color=COL[cc], lw=3 if cc == FOCUS else 2, zorder=3)
    ends[cc] = wide[cc].iloc[-1]
# spread end labels so they do not overlap (in log space)
lab_y = dict(sorted({k: np.log10(v) for k, v in ends.items()}.items(), key=lambda kv: kv[1]))
keys, vals = list(lab_y), list(lab_y.values())
for i in range(1, len(vals)):
    if vals[i] - vals[i - 1] < 0.07:
        vals[i] = vals[i - 1] + 0.07
for k, v in zip(keys, vals):
    ax.annotate(f"{NAMES[k]}", xy=(2022, ends[k]), xytext=(2024.5, 10 ** v),
                va="center", fontsize=9.5, fontweight="bold" if k == FOCUS else "normal",
                arrowprops=dict(arrowstyle="-", color=COL[k], lw=1))
ax.set_yscale("log")
ticks = [300, 1000, 3000, 10000, 30000, 100000]
ax.set_yticks(ticks); ax.set_yticklabels([f"{t:,}" for t in ticks]); ax.minorticks_off()
ax.set_xlim(1950, 2034)
ax.set_xticks(range(1950, 2030, 10))
ax.set_ylabel("GDP per capita (2011 int. $, log scale)")
ax.set_title("Figure 4a. GDP per capita of 141 countries, 1950-2022 (my six highlighted)",
             loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, 0.01, "Grey: the other 135 countries. Source: Maddison Project Database 2023.",
         fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(FIG, "fig4a_spaghetti_log.svg"))
plt.close(fig)

# --- Question 4b: event time around the doubling year --------------------------
dbl = {}
for cc in MINE:
    s = wide[cc]
    hit = s[s >= 2 * s[1950]]
    dbl[cc] = int(hit.index[0]) if len(hit) else None
report("\nQ4 doubling years (first year GDP pc >= 2 x 1950 value):")
for cc in MINE:
    report(f"  {cc}: 1950 = {wide.loc[1950, cc]:.0f}, doubling year = {dbl[cc]}")

fig, ax = plt.subplots(figsize=(10, 6.4))
endpts = {}
for cc in MINE:
    t0 = dbl[cc]
    s = wide[cc]
    yrs = [yr for yr in range(t0 - 10, t0 + 26) if 1950 <= yr <= 2022]
    t = np.array(yrs) - t0
    v = 100 * s.loc[yrs].values / s[t0]
    ax.plot(t, v, color=COL[cc], lw=3 if cc == FOCUS else 2)
    endpts[cc] = (t[-1], v[-1])
order_e = sorted(endpts, key=lambda k: endpts[k][1])
prev = -1e9
for k in order_e:
    tx, vy = endpts[k]
    ly_ = max(vy, prev + 12)
    prev = ly_
    ax.annotate(f"{NAMES[k]} ({dbl[k]})", xy=(tx, vy), xytext=(tx + 1.2, ly_), va="center",
                fontsize=9, fontweight="bold" if k == FOCUS else "normal",
                arrowprops=dict(arrowstyle="-", color=COL[k], lw=0.8))
ax.axvline(0, color="#888888", lw=1, ls="--")
ax.axhline(100, color="#888888", lw=1, ls=":")
ax.set_xlim(-10.5, 31)
ax.set_xlabel("Years since GDP per capita first reached twice its 1950 level (t = 0)")
ax.set_ylabel("GDP per capita index (t = 0 = 100)")
ax.set_title("Figure 4b. Event time: growth around each country's doubling year",
             loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, 0.01, "Doubling year in brackets. Lines end at t = +25 or 2022, whichever "
         "comes first. Source: Maddison Project Database 2023.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(FIG, "fig4b_event_time_doubling.svg"))
plt.close(fig)

# --- Question 4c: sigma convergence -----------------------------------------
# sample standard deviation (n - 1), the default of R sd(), Stata and pandas
sd6 = lw_[MINE].std(axis=1, ddof=1)
sdw = lw_.std(axis=1, ddof=1)
report(f"\nQ4 SD of log GDP pc, my six (ddof=1): 1950 = {sd6[1950]:.2f}, 2022 = {sd6[2022]:.2f}")
report(f"Q4 SD of log GDP pc, all 141 (ddof=1): 1950 = {sdw[1950]:.2f}, 2022 = {sdw[2022]:.2f}")
report(f"   (population SD, ddof=0, my six: 1950 = {lw_[MINE].std(axis=1, ddof=0)[1950]:.2f}, "
       f"2022 = {lw_[MINE].std(axis=1, ddof=0)[2022]:.2f})")
report(f"   my six: min SD = {sd6.min():.2f} ({sd6.idxmin()}), max SD = {sd6.max():.2f} ({sd6.idxmax()})")

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(sd6.index, sd6.values, color=COL[FOCUS], lw=2.5)
ax.plot(sdw.index, sdw.values, color="#555555", lw=2, ls="--")
ax.text(2023, sd6.iloc[-1], "My six countries", color="#222222", va="center", fontsize=9.5)
ax.text(2023, sdw.iloc[-1], "All 141 countries", color="#222222", va="center", fontsize=9.5)
for yr in (1950, 2022):
    ax.plot(yr, sd6[yr], "o", color=COL[FOCUS], ms=8, mec="white", mew=1.5)
    ax.annotate(f"{sd6[yr]:.2f}", (yr, sd6[yr]), xytext=(0, 9), textcoords="offset points",
                ha="center", fontsize=8.5)
ax.set_xlim(1948, 2034)
ax.set_xticks(range(1950, 2030, 10))
ax.set_ylabel("Std. deviation of ln(GDP per capita)")
ax.set_title("Figure 4c. Sigma convergence: dispersion of log GDP per capita, 1950-2022",
             loc="left", fontsize=11, fontweight="bold")
fig.text(0.01, 0.01, "Rising line = divergence, falling line = convergence. Sample standard "
         "deviation. Source: Maddison Project Database 2023.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(FIG, "fig4c_sigma_convergence.svg"))
plt.close(fig)

with open(os.path.join(FIG, "results.txt"), "w") as f:
    f.write("\n".join(results) + "\n")
print("\nDone. Figures saved in figures/")
