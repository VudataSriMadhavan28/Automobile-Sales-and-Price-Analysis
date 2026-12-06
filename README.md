# AutoScope — Automobile Sales & Price Analysis

FDE mini-project: a Python data pipeline, SQLite database, SQL insight queries, Flask API and responsive web dashboard for exploring Indian used-car listing prices.

## Dataset
- **Source:** YBI Foundation public `Car Price.csv` dataset on GitHub.
- **Direct CSV:** https://raw.githubusercontent.com/YBIFoundation/Dataset/main/Car%20Price.csv
- **Fields:** Brand, Model, Year, Selling_Price, KM_Driven, Fuel, Seller_Type, Transmission, Owner.
- The dataset contains historical used-car listings. It is not a live feed and does not represent confirmed transaction prices or current market prices.

## Features
- Data collection from a public CSV URL (downloaded automatically on first run).
- Cleaning: duplicate removal, essential-field validation, numeric conversion, missing-value imputation, category standardization, impossible-value filtering, IQR outlier capping and categorical encoding.
- Derived fields: Vehicle_Age and Price_Per_KM.
- SQLite storage in `database/automobile.db`.
- Eight SQL insight queries in `database/queries.sql`.
- Five Matplotlib/Seaborn visualizations.
- Flask backend endpoints: `/api/summary`, `/api/insights`, `/api/cars`, `/api/cleaning-report`.
- Responsive frontend with KPI cards, charts, SQL insights and searchable vehicle table.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP file and open Command Prompt in the project folder.
3. Create and activate a virtual environment:
   ```bat
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install dependencies:
   ```bat
   pip install -r requirements.txt
   ```
5. Start the application:
   ```bat
   python backend\app.py
   ```
6. Open `http://127.0.0.1:5000` in your browser.

The first run downloads the CSV, cleans it, creates the SQLite database and generates charts. An internet connection is needed for this first download. If you already downloaded the CSV manually, save it as `data/car_price_raw.csv` before starting.

## Run preprocessing separately
```bat
python preprocessing\clean_data.py
```

## SQL
Open `database/queries.sql` in DB Browser for SQLite or execute it against `database/automobile.db`. The table name is `automobiles`.

## Project structure
```text
Automobile_Sales_Price_Analysis/
├── backend/app.py
├── data/                         # raw/cleaned CSV and cleaning report created on first run
├── database/queries.sql          # SQLite database is generated on first run
├── frontend/templates/index.html
├── frontend/static/css/style.css
├── frontend/static/js/app.js
├── frontend/static/charts/       # generated PNG charts
├── preprocessing/clean_data.py
├── requirements.txt
└── README.md
```

## Methodology notes
- Missing Brand, Model or Selling_Price rows are excluded because these fields are essential to the analysis. Other categorical missing values are filled with the mode; missing Year and KM_Driven values use the median.
- Exact duplicate rows are removed.
- Invalid non-positive prices, negative mileage and out-of-range years are excluded.
- IQR outliers in Selling_Price and KM_Driven are capped at the calculated bounds instead of deleting the records.
- Fuel, Seller_Type, Transmission and Owner are label-encoded into additional columns; original readable labels are retained for dashboard display.
- `Vehicle_Age` uses 2020 as a reference year because the source dataset is historical. Update the reference year in `clean_data.py` if your instructor specifies another basis.

## Team submission checklist
- Replace team member names and PRN details in the presentation before submitting.
- Run the project on your own computer and capture screenshots of the working dashboard.
- Deploy only after local testing; the app needs a persistent location for its SQLite database and generated files.
