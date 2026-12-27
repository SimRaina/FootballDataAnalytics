# ⚽ Football Analytics Dashboard

A multi-page Streamlit dashboard for football analytics with support for Indian Super League. The app currently includes a full sample dataset for the Indian Super League (ISL). The sidebar league selector is backed by `config/league_config.json`, so additional leagues can be enabled with their own data directories.

## ✨ What’s included

- Multi-page experience for overview, teams, players, seasons, analytics, standings, fixtures, scouting, and extra charts
- Team and player stats, recent form, head-to-head history, and league trend analysis

## 🧭 Current app structure

- Entry point: app.py
- Pages are organized in the pages/ folder
- Shared UI helpers live in utils/
- League config lives in config/league_config.json
- League-specific data is stored under data/isl

## 📂 Data layout

Each league folder should contain these files:

- teams.csv
- players.csv
- matches.csv
- seasons.csv
- teams_socials.csv

The app also supports optional league-specific files such as isl_table.json for chart pages.

## Updating to a new season

1. Set `current_league.default_season` and `current_league.season` in `config/league_config.json` to the new season (for example, `2026-27`).
2. Add `2026-27,,,` or final season metadata to `data/isl/seasons.csv`.
3. Add 2026-27 rows to `data/isl/matches.csv` using `match_status` values of `completed` or `upcoming`.
4. Add 2026-27 player rows to `data/isl/players.csv` and set the `season` column for every row.
5. Delete `data/isl/processed.pkl` once, or call `load_data(force_csv=True)`, so the Streamlit cache is rebuilt from the CSV files.

## 🏆 Supported leagues

- ISL
- EPL

The EPL sample currently contains the 2025-26 team roster and a small match fixture set. Replace or extend the CSV files under `data/epl` with verified historical or live-season records.

## Adding another league

1. Create a new directory under `data/`, such as `data/epl`.
2. Add `teams.csv`, `players.csv`, `matches.csv`, and `seasons.csv` to that directory.
3. Add a league entry under `"leagues"` in `config/league_config.json` with its `league_name`, `default_season`, `data_dir`, and optional metadata.
4. Restart or rerun the Streamlit app. The league appears in the sidebar dropdown and its CSV data is loaded on every page.

## 🚀 Getting started

### Prerequisites
- Python 3.10+
- Streamlit
- Pandas
- Plotly

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the app

```bash
streamlit run app.py
```

The dashboard will open at http://localhost:8501.

## 🧪 Testing

### Run smoke tests locally

The project includes comprehensive smoke tests that validate:
- The landing page loads
- Every page under `pages/` loads
- Streamlit elements and tabs execute without uncaught exceptions

```bash
python tests/smoke_test.py
```

### Automated testing with GitHub Actions

Smoke tests automatically run on every push to `main`, `master`, or `develop`, on pull requests, and through manual workflow dispatch. Tests run on Python 3.11.

View test status:
- Check the badge at the top of this README
- View detailed results in the [Actions](../../actions/workflows/smoke-tests.yml) tab on GitHub

## 📁 Project structure

```text
FootballAnalyticsDashboard/
├── app.py
├── config/
│   └── league_config.json
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Teams.py
│   ├── 3_Players.py
│   ├── 4_Seasons.py
│   ├── 5_Analytics.py
│   ├── 6_Standings.py
│   ├── 8_Fixtures.py
│   ├── 10_Player_Scouting.py
│   └── 11_MPLSoccer_Charts.py
├── utils/
│   ├── loader.py
│   ├── standings.py
│   ├── stats.py
│   ├── components.py
│   ├── sidebar.py
│   └── styles.py
├── tests/
│   ├── smoke_test.py
│   └── __pycache__/
├── data/
│   └── isl/
├── .github/
│   └── workflows/
│       └── smoke-tests.yml
└── assets/
    └── logos/
```

## 🎯 Future ideas

- Connect to live football APIs
- Expand scouting metrics and advanced analytics
- Add player photos and improved visuals

---

Last updated: July 2026

