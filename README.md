# India Digital Spending & Tax Health Monitor

How digital payments, GST filing and prices relate across Indian states, 2018 to 2024.

**Live app:** <https://india-digital-spending-and-tax-health-monitor.streamlit.app/>

## Question
Do states where UPI spending grows fast also show matching growth in GST filings, after adjusting for inflation?

## What it does
A Streamlit app with 4 pages: Overview, State Explorer, Divergence Monitor, and About/Method. It covers 36 states and union territories, from 2018 Q1 to 2024 Q4.

- **Real growth** = UPI amount growth minus CPI inflation (approximate).
- **Divergence score** = z-score of UPI amount YoY growth minus z-score of GST (GSTR-3B) filings YoY growth, per state per quarter. A state is flagged when the score is above 1.5 or below -1.5.
- Across all years, 176 of 856 scored state-quarters (20.56%) are flagged.

<<ADD ONE SCREENSHOT OR GIF HERE>>

## Data sources
| Source | Used for | Level |
|---|---|---|
| PhonePe Pulse (GitHub, master branch) | UPI count and amount | State, quarterly |
| NDAP GST returns | Filing counts | State, monthly |
| MoSPI CPI (base 2012) | Inflation adjustment | State, monthly |
| `udit-001/india-maps-data` | State boundaries (built from the district file) | Map |

## Stack
Python, pandas, SQLAlchemy, PostgreSQL (local for development, Neon for the public app), SQL (star schema and views), Streamlit, Plotly, pytest.

## How it works
1. `src/clean/` cleans the three sources into `data/processed/*.parquet`. Missing values are never filled.
2. `src/db/` builds a star schema in PostgreSQL: 4 dimension tables, 4 fact tables, and 2 views.
3. `sql/analysis/` holds 12 analysis queries. The app reads only the two views.
4. `app/` is the Streamlit app. Its queries are cached for 1 hour.
5. The public app connects with a read-only database user.

## Run it yourself
1. `python -m venv venv`, then activate it.
2. `pip install -r requirements-dev.txt`
3. Copy `.env.example` to `.env` and fill in your own database URLs. Set `DB_TARGET` to `local`, `neon` or `readonly`.
4. Build the database from the cleaned files: `python -m src.db.create_schema`, then `python -m src.db.load_dimensions`, then `python -m src.db.load_facts`.
5. Start the app: `streamlit run app/main.py`
6. Run the tests: `python -m pytest`

Run the full pipeline with `python -m src.pipeline` (keep `DB_TARGET=local`). It cleans the raw files in `data/raw`, builds the database, and runs the 12 analysis queries. The full CPI Excel file (92 MB) is not in this repo. The pipeline reads a small committed copy at `data/snapshot/cpi_general_combined.csv`. See `docs/data_sources.md` to download the full file.

## Limitations
- Association, not causation.
- PhonePe is roughly 45% of UPI volume.
- GST registration state is not the spending state.
- GST data is filing counts, not rupees.
- PhonePe data used here ends at 2024 Q4.
- Real growth is approximate.
- Growth of small states is unstable, because a small earlier value makes growth look very large.
- One flag is common (about 20% of scored rows), so many flagged quarters in one state matter more than one flag.
- Ladakh has no CPI data and no GST data before 2020.

## License
MIT. Data belongs to its original publishers.

Author: Girish Shirsath, <girishshirsath2004@gmail.com>