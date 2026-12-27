# Boston Housing – Exploratory Data Analysis

**Live report:** https://jaytech9.github.io/EDA-Boston/

What drives house prices across 506 Boston-area census tracts? This project profiles the classic Boston Housing data, checks its quality, and answers four questions with clear charts.

`Python` `Pandas` `SciPy` `scikit-learn` `Matplotlib` `EDA`

## Key findings

| Question | Answer |
|---|---|
| How are prices distributed? | Median **$21.2k** (mean $22.5k), right-skewed. **16 tracts are capped at exactly $50k**, so the top of the market is hidden. |
| What moves with price? | Lower-status population share (Spearman **−0.85**) and rooms per home (**+0.63**) lead. Pupil-teacher ratio, pollution, industrial land and crime all pull prices down (about −0.56 each). |
| How strong are the top two drivers? | Each extra room adds about **$9.1k**. Tracts with the fewest lower-status residents have a median of **$31.2k**, 2.3× the $13.8k of tracts with the most. The status effect is curved: prices fall fast at first, then level off. |
| Does the Charles River matter? | Yes, modestly: median **$23.3k vs $20.9k** (Mann-Whitney p = 0.002), but only 35 tracts are on the river. |

Three features (rooms, pupil-teacher ratio, log of lower-status share) explain about **72%** of price variation in a 5-fold cross-validated linear model.

![Price distribution](images/01_price_distribution.png)
![Correlation with price](images/02_correlation_with_price.png)
![Rooms and status vs price](images/03_rooms_and_status_vs_price.png)
![Price by status group](images/04_price_by_status_group.png)
![Price by river](images/05_price_by_river.png)

## A note on the data

The original dataset includes `b`, a variable derived from the share of Black residents in each town. It rests on an assumption about race and house prices that is not acceptable, and scikit-learn removed the dataset for this reason. **This analysis leaves `b` out.** The data is also from 1970, and correlation here is not causation.

## Project structure

```
EDA-Boston/
├── data/BostonHousing.csv      # 506 tracts, 14 columns
├── notebooks/boston_eda.ipynb  # full analysis, executed
├── images/                     # the five charts
├── scripts/build_nb.py         # rebuilds the notebook
├── index.html                  # live report (GitHub Pages)
└── requirements.txt
```

## Run it

```bash
git clone https://github.com/Jaytech9/EDA-Boston.git
cd EDA-Boston
pip install -r requirements.txt
jupyter notebook notebooks/boston_eda.ipynb
```

## Data source

Harrison, D. and Rubinfeld, D.L. (1978), *Hedonic prices and the demand for clean air*, Journal of Environmental Economics and Management 5, 81–102. CSV copy from the [selva86/datasets](https://github.com/selva86/datasets) collection.

## Author

**Jones Yaw Kwamehene** · Data Analyst, Accra · [LinkedIn](https://www.linkedin.com/in/jones-kwamehene-885a6a25a) · [jaytech9.com](https://jaytech9.com) · [GitHub](https://github.com/Jaytech9)
