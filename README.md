# MarketPulse

Interactive dashboard comparing BNP Paribas and Société Générale with the
CAC 40, using one year of daily prices from Yahoo Finance.

## Installation

Python 3.12 or later and Git are required.

```bash
git clone https://github.com/eminboghos/esilv-marketpulse-if6-t02.git
cd esilv-marketpulse-if6-t02
python3 -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```bash
python -m src.dashboard.app
```

Open http://127.0.0.1:8050 (internet connection required). Ctrl+C to stop.

## Usage

- **Dashboard / Analytics**: choose the page.
- **3 months / 6 months / 1 year**: choose the period.
- **Refresh data**: download the prices again.

## Tests and code quality

```bash
python -m pytest -q
ruff check .
ruff format --check .
```

## CI and release

Ruff and pytest run on every push and pull request. Pushing a version tag
such as `v1.0.0` creates a GitHub release once the checks pass.

## Documentation

- [Data](docs/DATA.md)
- [Analytics](docs/ANALYTICS.md)
- [Dashboard](docs/DASHBOARD.md)
