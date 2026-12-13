# ECO346 – Assignment 2 (Fall 2026, Section B)

**Data Visualization Techniques for Economists** · COMSATS University Islamabad, Lahore Campus
Instructor: Dr. Rafi Amir-ud-Din

| | |
|---|---|
| **Registration number** | FA24-BED-082 |
| **Section** | B |
| **Focus country** | **Tanzania (TZA)** |
| **Other countries** | Cambodia (KHM), Nepal (NPL), Botswana (BWA), Belgium (BEL) |
| **Common benchmark** | Pakistan (PAK) |
| **Language** | Python 3 (pandas, numpy, matplotlib, scipy, statsmodels) |

---

## Repository structure

```
ECO346-A2-FA24-BED-082/
├── code/
│   └── assignment2.py          # one script that reproduces every number and figure
├── figures/                    # all figures as SVG
│   ├── fig1_slopegraph_ranks.svg
│   ├── fig2a_heatmap_spearman.svg
│   ├── fig2b_profiles_small_multiples.svg
│   ├── fig3_focus_four_views.svg
│   ├── fig4a_spaghetti_log.svg
│   ├── fig4b_event_time_doubling.svg
│   ├── fig4c_sigma_convergence.svg
│   └── results.txt             # printed output of the script (all reported numbers)
└── README.md                   # written answers (this file)
```

## How to reproduce

```bash
pip install pandas numpy matplotlib scipy statsmodels
python code/assignment2.py
```

The script reads the three data files **directly from the course repository** (no local copies):

- `https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/wdi_multi.csv`
- `https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/countries.csv`
- `https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/mpd2023.csv`

**Sample checks (both match the assignment):**
- Cross-section (latest value 2019–2024, all eight indicators present): **137 countries**
- Panel (Maddison 1950–2022, complete `gdppc`, RUS/SUN/CSK/YUG dropped): **141 countries**

---

## Summary of reported numbers (for the Google Form)

| Item | Value |
|---|---|
| Q1 – Tanzania world rank under **I1** | **127** |
| Q1 – Tanzania world rank under **I2** | **131** |
| Q1 – Tanzania world rank under **I3** | **118** |
| Q2 – Least correlated indicator | **`lfp_female`** (women's labor force participation) |
| Q3 – Base year | **1961** |
| Q3 – Average annual growth of GDP per capita, 1950–2022 | **2.10 %** per year |
| Q4 – Doubling year of Tanzania | **2003** |
| Q4 – SD of log GDP per capita across my six countries, 1950 | **1.04** |
| Q4 – SD of log GDP per capita across my six countries, 2022 | **1.07** |

*The standard deviation is the usual sample standard deviation (divisor n − 1, as in R's `sd()`, Stata and pandas). With divisor n it would be 0.95 (1950) and 0.97 (2022).*

---

## Question 1 – Ranking the world three ways

**Method.** Each indicator is converted to a 0–1 score with the fixed goalposts, `score = (x − min)/(max − min)`, clipped to [0, 1]. GDP per capita uses ln 100 and ln 75,000. Under-5 mortality is reversed (min = 200, max = 0). I1 is the arithmetic mean of the first five scores, I2 is their geometric mean, and I3 is the arithmetic mean of all six (I1's five plus women's labor force participation). Rank 1 is the highest score among 137 countries.

| Country | I1 | I2 | I3 | Rank I1 | Rank I2 | Rank I3 |
|---|---|---|---|---|---|---|
| **Tanzania** | 0.488 | 0.332 | 0.540 | **127** | **131** | **118** |
| Cambodia | 0.646 | 0.582 | 0.667 | 106 | 106 | 92 |
| Nepal | 0.584 | 0.525 | 0.533 | 114 | 113 | 119 |
| Botswana | 0.633 | 0.572 | 0.633 | 108 | 109 | 101 |
| Belgium | 0.939 | 0.937 | 0.866 | 14 | 13 | 20 |
| Pakistan | 0.548 | 0.457 | 0.497 | 116 | 117 | 128 |

![Figure 1](figures/fig1_slopegraph_ranks.svg)

**Written answer.**
For my countries, changing the indicators mattered far more than changing the formula: ranks moved 8.8 places on average from I1 to I3, but only 1.3 from I1 to I2. The five I1 indicators are strongly rank-correlated (ρ 0.72–0.88), so a country's scores are usually balanced and the geometric mean has little to penalise. Tanzania is the exception: its tertiary score of 0.04 drags it from 127 to 131. Women's participation is almost uncorrelated with the rest, so adding it reshuffles the table. Tanzania (80%) climbs to 118 and Cambodia to 92, while Pakistan (24%) falls to 128 and Belgium to 20. Caveat: a single league table reflects arbitrary choices, so small rank gaps (118 against 119) are not real differences in development.

---

## Question 2 – How the indicators move together

![Figure 2a](figures/fig2a_heatmap_spearman.svg)

![Figure 2b](figures/fig2b_profiles_small_multiples.svg)

**Method.** Figure 2a shows Spearman rank correlations across the 137 countries, with GDP per capita in logs. Rows and columns are ordered by hierarchical clustering (average linkage) on the distance 1 − ρ, so indicators that move together sit next to each other. The colour scale is a diverging red–blue palette centred on zero. Figure 2b draws one small-multiple panel per country with its six goalpost scores. The dashed outline in each panel is the world median score, used as a common reference.

Mean |ρ| of each indicator with the other seven: `lfp_female` 0.04, `urban` 0.56, `fertility` 0.63, `ter_gross` 0.64, `internet` 0.66, `life_exp` 0.69, `u5mr` 0.69, `gdppc_ppp` 0.70.

**Written answer.**
(i) Women's labor force participation: its average absolute correlation with the others is just 0.04. It measures a separate dimension, driven by farm work, culture and need as well as opportunity, so it adds information to an index but can swing ranks and muddy what a high score means.
(ii) The heatmap says development indicators rise together. Tanzania breaks this: child survival (0.81) and life expectancy (0.73) sit near the world median, yet tertiary enrolment (0.04) and internet use (0.31) lag far behind, while its female participation (0.80) is the highest in my group.
(iii) Small multiples show each country's shape against the world-median outline, so weak dimensions stand out. The cost is that comparing countries on one indicator is harder, because the bars sit in separate panels.

---

## Question 3 – One country, four views (Tanzania, 1950–2022)

![Figure 3](figures/fig3_focus_four_views.svg)

**Method.** (a) Level on a linear axis. (b) Level on a log axis. (c) Index with 1961 = 100. (d) ln(GDP per capita) with a centred 5-year moving average (two years on each side) and a Hodrick–Prescott trend with λ = 100 (annual data).

**Reported:** base year **1961**. Average annual growth = 100 × (ln 3057 − ln 676)/72 = **2.10 %** per year.

**Written answer.**
(i) Panel (b). On a log axis equal vertical distances mean equal growth rates. The linear axis flattens everything before 1995, hiding growth of 2.3% a year in 1961–76 and a 1.6% yearly fall in 1976–86, and it inflates the post-1995 surge (4.4% a year) because the dollar gains are larger.
(ii) 1961 is Tanganyika's independence, so the index reads as "growth since independence": by 2022 income was 4.35 times its 1961 level. Another base year rescales the line without changing its shape. Choosing 1995, the trough before take-off, would put most years below 100 and stress the recent boom, while the 1976 peak would make the next decade look like a collapse.
(iii) The centred average needs two later years, so it stops in 2020, and its last values already absorb the slower COVID years. The HP trend runs to 2022 but turns one-sided at the end and carries the earlier steep slope forward (8.048 against an actual 8.025): this is the endpoint problem.

---

## Question 4 – My countries among the world's trajectories

![Figure 4a](figures/fig4a_spaghetti_log.svg)

![Figure 4b](figures/fig4b_event_time_doubling.svg)

![Figure 4c](figures/fig4c_sigma_convergence.svg)

**Doubling years** (first year GDP per capita ≥ 2 × its 1950 value):

| Country | GDP pc 1950 | Doubling year | Index at last plotted year (t = 0 = 100) |
|---|---|---|---|
| **Tanzania** | 676 | **2003** | 223 (t = +19, 2022) |
| Cambodia | 768 | 1985 | 158 (t = +25) |
| Nepal | 802 | 1999 | 187 (t = +23, 2022) |
| Botswana | 489 | 1971 | 597 (t = +25) |
| Belgium | 8,706 | 1971 | 171 (t = +25) |
| Pakistan | 1,025 | 1983 | 203 (t = +25) |

**Standard deviation of ln(GDP per capita):**

| | 1950 | 2022 |
|---|---|---|
| My six countries | **1.04** | **1.07** |
| All 141 countries | 0.94 | 1.27 |

**Written answer.**
(i) Overall my six barely changed (SD 1.04 in 1950, 1.07 in 2022), but they first diverged to a peak of 1.28 in 1997, as Botswana and Belgium grew while Tanzania stalled. After 2000 they converged as Tanzania, Cambodia and Nepal grew fast. The world diverged steadily, from 0.94 to 1.27, and has been roughly flat since about 2005.
(ii) Figure 4a uses calendar time, which hides that the same milestone came decades apart (Belgium and Botswana in 1971, Tanzania in 2003) and what followed. Aligned on doubling, Botswana's income rose almost sixfold in 25 years and Cambodia stagnated for a decade, while Tanzania (index 223 after 19 years) outpaced the other four at the same stage.
(iii) Six assigned countries are not a random sample, and their standard deviation hinges on single members. Without Belgium, the other five diverged from 0.27 to 0.70. These results cannot be generalised.