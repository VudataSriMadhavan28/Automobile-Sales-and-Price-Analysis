from pathlib import Path
import json, sqlite3, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DB = ROOT / 'database' / 'automobile.db'
CHARTS = ROOT / 'frontend' / 'static' / 'charts'
RAW_URL = 'https://raw.githubusercontent.com/YBIFoundation/Dataset/main/Car%20Price.csv'
RAW_FILE = DATA / 'car_price_raw.csv'
CLEAN_FILE = DATA / 'car_price_cleaned.csv'


def load_data():
    if not RAW_FILE.exists():
        print('Downloading the public dataset...')
        df = pd.read_csv(RAW_URL)
        DATA.mkdir(parents=True, exist_ok=True)
        df.to_csv(RAW_FILE, index=False)
    else:
        df = pd.read_csv(RAW_FILE)
    return df


def clean_data(df):
    df.columns = [c.strip() for c in df.columns]
    required = ['Brand','Model','Year','Selling_Price','KM_Driven','Fuel','Seller_Type','Transmission','Owner']
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f'Dataset is missing required columns: {missing_cols}')
    df = df[required].copy()
    for col in ['Brand','Model','Fuel','Seller_Type','Transmission','Owner']:
        df[col] = df[col].astype('string').str.strip().replace({'': pd.NA, 'nan': pd.NA, 'None': pd.NA})
    for col in ['Year','Selling_Price','KM_Driven']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = before - len(df)
    # Remove rows missing essential identifiers; fill remaining categorical gaps with mode and numeric gaps with median.
    df = df.dropna(subset=['Brand','Model','Selling_Price'])
    for col in ['Fuel','Seller_Type','Transmission','Owner']:
        mode = df[col].mode(dropna=True)
        df[col] = df[col].fillna(mode.iloc[0] if not mode.empty else 'Unknown')
    for col in ['Year','KM_Driven']:
        df[col] = df[col].fillna(df[col].median())
    # Correct impossible values before outlier treatment.
    df = df[(df['Selling_Price'] > 0) & (df['KM_Driven'] >= 0) & (df['Year'].between(1980, 2025))]
    # IQR capping preserves records while limiting extreme influence.
    outlier_counts = {}
    for col in ['Selling_Price','KM_Driven']:
        q1, q3 = df[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        low, high = max(0, q1 - 1.5 * iqr), q3 + 1.5 * iqr
        outlier_counts[col] = int(((df[col] < low) | (df[col] > high)).sum())
        df[col] = df[col].clip(lower=low, upper=high)
    # Standardize inconsistent categorical labels.
    for col in ['Brand','Fuel','Seller_Type','Transmission','Owner']:
        df[col] = df[col].astype(str).str.strip().str.title()
    df['Vehicle_Age'] = (2020 - df['Year']).clip(lower=0).astype(int)
    df['Price_Per_KM'] = (df['Selling_Price'] / df['KM_Driven'].replace(0, np.nan)).replace([np.inf, -np.inf], np.nan).fillna(0)
    # Encode nominal categories for downstream analysis while retaining readable originals.
    for col in ['Fuel','Seller_Type','Transmission','Owner']:
        mapping = {v:i for i,v in enumerate(sorted(df[col].dropna().unique()))}
        df[col + '_Encoded'] = df[col].map(mapping).astype(int)
    df['Year'] = df['Year'].round().astype(int)
    df['Selling_Price'] = df['Selling_Price'].round(2)
    df['KM_Driven'] = df['KM_Driven'].round().astype(int)
    metadata = {
        'source': RAW_URL, 'raw_rows': int(before), 'clean_rows': int(len(df)),
        'duplicates_removed': int(duplicates_removed), 'outliers_capped': outlier_counts,
        'missing_values_after_cleaning': int(df.isna().sum().sum()),
        'encoding': {c: {str(k): int(v) for k,v in sorted({x:i for i,x in enumerate(sorted(df[c].unique()))}.items())} for c in ['Fuel','Seller_Type','Transmission','Owner']}
    }
    return df, metadata


def create_charts(df):
    CHARTS.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style='whitegrid')
    # 1: average price by brand (top 10 by record count)
    top = df['Brand'].value_counts().head(10).index
    p = df[df['Brand'].isin(top)].groupby('Brand')['Selling_Price'].mean().sort_values()
    plt.figure(figsize=(9,5)); p.plot(kind='barh'); plt.title('Average Used-Car Price by Brand (Top 10)'); plt.xlabel('Average selling price (INR)'); plt.ylabel('Brand'); plt.tight_layout(); plt.savefig(CHARTS/'avg_price_brand.png', dpi=150); plt.close()
    # 2: fuel mix
    plt.figure(figsize=(7,5)); df['Fuel'].value_counts().plot(kind='bar', rot=0); plt.title('Listings by Fuel Type'); plt.xlabel('Fuel type'); plt.ylabel('Number of listings'); plt.tight_layout(); plt.savefig(CHARTS/'fuel_type.png', dpi=150); plt.close()
    # 3: price vs vehicle age
    plt.figure(figsize=(8,5)); sns.scatterplot(data=df.sample(min(1200,len(df)), random_state=42), x='Vehicle_Age', y='Selling_Price', hue='Transmission', alpha=.65); plt.title('Selling Price vs Vehicle Age'); plt.xlabel('Vehicle age (years, relative to 2020 dataset reference)'); plt.ylabel('Selling price (INR)'); plt.tight_layout(); plt.savefig(CHARTS/'price_age.png', dpi=150); plt.close()
    # 4: transmission average price
    p = df.groupby('Transmission')['Selling_Price'].mean().sort_values()
    plt.figure(figsize=(7,5)); p.plot(kind='bar', rot=0); plt.title('Average Selling Price by Transmission'); plt.xlabel('Transmission'); plt.ylabel('Average selling price (INR)'); plt.tight_layout(); plt.savefig(CHARTS/'transmission_price.png', dpi=150); plt.close()
    # 5: mileage distribution
    plt.figure(figsize=(8,5)); sns.histplot(df['KM_Driven'], bins=30, kde=True); plt.title('Distribution of Kilometres Driven'); plt.xlabel('Kilometres driven'); plt.ylabel('Number of listings'); plt.tight_layout(); plt.savefig(CHARTS/'mileage_distribution.png', dpi=150); plt.close()


def run():
    raw = load_data()
    clean, metadata = clean_data(raw)
    DATA.mkdir(exist_ok=True, parents=True)
    clean.to_csv(CLEAN_FILE, index=False)
    DB.parent.mkdir(exist_ok=True, parents=True)
    with sqlite3.connect(DB) as con:
        clean.to_sql('automobiles', con, if_exists='replace', index=False)
    create_charts(clean)
    (DATA/'cleaning_report.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(f"Done. Raw rows: {metadata['raw_rows']}; cleaned rows: {metadata['clean_rows']}; database: {DB}")
    return metadata

if __name__ == '__main__':
    run()
