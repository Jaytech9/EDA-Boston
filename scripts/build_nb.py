import nbformat as nbf
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))

md("""# Boston Housing – Exploratory Data Analysis

**Author:** Jones Yaw Kwamehene

What drives house prices across 506 Boston-area census tracts (1970 data)? This notebook profiles the data, checks its quality, and answers four questions:

1. How are prices distributed, and is anything odd about them?
2. Which features move with price?
3. How strong are the two biggest drivers, rooms and neighbourhood status?
4. Does being on the Charles River matter?

Charts are saved to `images/`. Prices (`medv`) are median home values in **$1,000s**.""")

code("""from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score

ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
IMG = ROOT / 'images'; IMG.mkdir(exist_ok=True)
BLUE, ORANGE, AQUA, TEXT, TEXT2, GRID, GREY = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#e6e6e6', '#bdbdbd'
plt.rcParams.update({'figure.dpi': 110, 'savefig.dpi': 200, 'font.size': 10, 'axes.edgecolor': GRID, 'axes.labelcolor': TEXT2,
    'axes.titlecolor': TEXT, 'axes.titleweight': 'bold', 'axes.titlesize': 12, 'axes.titlelocation': 'left',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID,
    'xtick.color': TEXT2, 'ytick.color': TEXT2, 'legend.frameon': False, 'text.parse_math': False})
def save(fig, name, y=-0.06):
    fig.text(0.01, y, 'Source: Harrison & Rubinfeld (1978), Boston Housing data · Analysis: Jones Yaw Kwamehene', fontsize=7.5, color=TEXT2)
    fig.savefig(IMG / name, bbox_inches='tight', facecolor='white'); plt.show()

d = pd.read_csv(ROOT / 'data' / 'BostonHousing.csv')
d['chas'] = d['chas'].astype(int)
print(d.shape); d.head()""")

md("""## 0. A note on the `b` column

The original dataset includes `b`, a variable derived from the share of Black residents in each town. It was built on an assumption about race and house prices that is not acceptable today, and scikit-learn removed the dataset for this reason. **This analysis leaves `b` out.**""")
code("""d = d.drop(columns='b')
LABELS = {'crim': 'Crime rate', 'zn': 'Large-lot zoning', 'indus': 'Industrial land', 'chas': 'On Charles River',
          'nox': 'Air pollution (NOx)', 'rm': 'Rooms per home', 'age': 'Pre-1940 homes', 'dis': 'Distance to job centres',
          'rad': 'Highway access', 'tax': 'Property tax rate', 'ptratio': 'Pupil-teacher ratio', 'lstat': 'Lower-status population %'}""")

md("## 1. Data quality")
code("""print('Missing values:', int(d.isna().sum().sum()))
print('Duplicate rows:', int(d.duplicated().sum()))
print('Homes at exactly $50k:', int((d.medv == 50).sum()))
d.describe().T.round(2)""")
md("""No missing values or duplicates. But **16 tracts sit at exactly $50k** – the original survey capped values there, so the true prices of the most expensive areas are unknown. That ceiling is visible in the distribution below and should be kept in mind for any model.""")

code("""fig, ax = plt.subplots(figsize=(8, 3.6))
ax.hist(d.medv, bins=range(5, 52, 2), color=BLUE, edgecolor='white', linewidth=2)
ax.axvline(d.medv.median(), color=TEXT, lw=1.2, ls='--')
ax.text(d.medv.median() + 0.6, ax.get_ylim()[1] * 0.92, f'median ${d.medv.median():.1f}k', fontsize=9, color=TEXT)
ax.annotate('16 tracts capped at $50k', xy=(49.5, 16), xytext=(38, 50), fontsize=9, color=TEXT,
            arrowprops=dict(arrowstyle='->', color=TEXT2))
ax.grid(axis='x', visible=False); ax.set_xlabel('Median home value ($1,000s)'); ax.set_ylabel('Census tracts')
ax.set_title(f'Most homes are worth $17k–$25k; the data is capped at $50k')
save(fig, '01_price_distribution.png')""")

md("## 2. Which features move with price?")
code("""corr = d.corr(method='spearman')['medv'].drop('medv').sort_values()
pear = d.corr()['medv'].drop('medv')
print(pd.DataFrame({'spearman': corr, 'pearson': pear}).round(2).sort_values('spearman'))
fig, ax = plt.subplots(figsize=(8, 4.4))
cols = [ORANGE if v < 0 else BLUE for v in corr]
ax.barh([LABELS[i] for i in corr.index], corr, color=cols, height=0.62)
for i, v in enumerate(corr):
    ax.text(v + (0.02 if v > 0 else -0.02), i, f'{v:+.2f}', va='center', ha='left' if v > 0 else 'right', fontsize=9, color=TEXT)
ax.axvline(0, color=TEXT2, lw=0.8); ax.set_xlim(-1, 1); ax.grid(axis='y', visible=False)
ax.set_xlabel('Spearman correlation with median home value')
ax.set_title('Neighbourhood status and home size matter most')
save(fig, '02_correlation_with_price.png', -0.05)""")
md("""Spearman (rank) correlation is used because several features are skewed. Lower-status population share (−0.85) and rooms per home (+0.63) lead; school crowding, pollution, industrial land and crime all pull prices down.""")

md("## 3. The two biggest drivers")
code("""fig, axs = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, col, c, t in [(axs[0], 'rm', BLUE, 'More rooms, higher price'), (axs[1], 'lstat', ORANGE, 'Price falls fast, then levels off')]:
    ax.scatter(d[col], d.medv, s=16, color=c, alpha=0.55, edgecolor='white', linewidth=0.4)
    ax.set_xlabel(LABELS[col]); ax.set_title(t, fontsize=11)
x = np.linspace(d.lstat.min(), d.lstat.max(), 100)
b = np.polyfit(np.log(d.lstat), d.medv, 1); axs[1].plot(x, b[0] * np.log(x) + b[1], color=TEXT, lw=1.6)
b2 = np.polyfit(d.rm, d.medv, 1); xr = np.linspace(4.2, d.rm.max(), 50); axs[0].plot(xr, b2[0] * xr + b2[1], color=TEXT, lw=1.6)
axs[0].set_ylabel('Median home value ($1,000s)')
fig.suptitle('Rooms and neighbourhood status explain most of the price gap', x=0.01, ha='left', fontweight='bold', fontsize=12, color=TEXT)
fig.tight_layout(); save(fig, '03_rooms_and_status_vs_price.png', -0.04)
print('Each extra room: +$%.1fk on average' % b2[0])
print('Pearson r with log(lstat): %.2f vs %.2f linear' % (np.corrcoef(np.log(d.lstat), d.medv)[0, 1], np.corrcoef(d.lstat, d.medv)[0, 1]))""")

code("""q = pd.qcut(d.lstat, 4, labels=['Lowest 25%', 'Second', 'Third', 'Highest 25%'])
g = d.groupby(q, observed=True).medv.median()
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.bar(g.index.astype(str), g.values, color=[BLUE, BLUE, BLUE, ORANGE], width=0.6)
for i, v in enumerate(g): ax.text(i, v + 0.6, f'${v:.1f}k', ha='center', fontsize=9, color=TEXT)
ax.grid(axis='x', visible=False); ax.set_ylabel('Median home value ($1,000s)'); ax.set_xlabel('Tracts grouped by lower-status population share')
ax.set_title(f'Tracts with the fewest lower-status residents are worth {g.iloc[0]/g.iloc[-1]:.1f}× those with the most')
save(fig, '04_price_by_status_group.png')
print(g)""")

md("## 4. Does the Charles River matter?")
code("""river = d.groupby('chas').medv.agg(['count', 'median', 'mean'])
u = stats.mannwhitneyu(d.medv[d.chas == 1], d.medv[d.chas == 0])
print(river.round(1)); print('Mann-Whitney p = %.4f' % u.pvalue)
fig, ax = plt.subplots(figsize=(8, 3.4))
parts = ax.boxplot([d.medv[d.chas == 0], d.medv[d.chas == 1]], orientation='horizontal', widths=0.5, patch_artist=True,
                   medianprops=dict(color=TEXT, lw=1.5), flierprops=dict(marker='o', markersize=4, markerfacecolor=GREY, markeredgecolor='white'))
for p, c in zip(parts['boxes'], [GREY, AQUA]): p.set_facecolor(c); p.set_edgecolor('white')
ax.set_yticks([1, 2], [f'Not on river ({river.loc[0, "count"]})', f'On river ({river.loc[1, "count"]})'])
ax.grid(axis='y', visible=False); ax.set_xlabel('Median home value ($1,000s)')
ax.set_title(f'River tracts: median ${river.loc[1, "median"]:.1f}k vs ${river.loc[0, "median"]:.1f}k (p = {u.pvalue:.3f})')
save(fig, '05_price_by_river.png')""")

md("## 5. How far do three features go?")
code("""X = d[['rm', 'ptratio']].assign(log_lstat=np.log(d.lstat))
cv = cross_val_score(LinearRegression(), X, d.medv, cv=KFold(5, shuffle=True, random_state=42), scoring='r2')
print('Cross-validated R² with rooms, pupil-teacher ratio and log(lower-status %%): %.2f ± %.2f' % (cv.mean(), cv.std()))""")

md("""## Summary

| | |
|---|---|
| Records | 506 census tracts, 13 features used (`b` excluded) |
| Data quality | no missing values or duplicates; 16 prices capped at $50k |
| Typical price | median $21.2k (mean $22.5k), right-skewed |
| Strongest link | lower-status population share, Spearman −0.85 (curved, not straight) |
| Rooms | each extra room ≈ +$9.1k on average |
| Status gap | lowest-status quarter $31.2k vs highest-status quarter $13.8k median |
| Charles River | median $23.3k vs $20.9k (p = 0.002), but only 35 tracts |
| Simple model | 3 features explain about 72% of price variation (5-fold cross-validated R²) |

**Caution:** this is 1970 data, correlation is not causation, and the $50k cap hides the top of the market.""")

nb = nbf.v4.new_notebook(); nb['cells'] = C
nb['metadata'] = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}}
nbf.write(nb, 'notebooks/boston_eda.ipynb'); print('written')
