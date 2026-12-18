from pathlib import Path
import re
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset" / "real_estate_raw.csv"
OUTPUT = ROOT / "dataset" / "real_estate_cleaned.csv"
REPORT = ROOT / "docs" / "data_cleaning_summary.md"

# Convert the unit expressions present in the Bengaluru Kaggle dataset to sq ft.
SQFT_FACTORS = {
    "sq meter": 10.7639104167,
    "sq meters": 10.7639104167,
    "sq. meter": 10.7639104167,
    "sq. meters": 10.7639104167,
    "square meter": 10.7639104167,
    "sq yard": 9.0,
    "sq yards": 9.0,
    "sq. yard": 9.0,
    "sq. yards": 9.0,
    "square yard": 9.0,
    "acre": 43560.0,
    "acres": 43560.0,
    "cent": 435.6,
    "cents": 435.6,
    "guntha": 1089.0,
    "perch": 272.25,
    "ground": 2400.0,
}


def sqft_to_number(value):
    """Parse plain sqft values, ranges, and explicitly named area units."""
    if pd.isna(value):
        return np.nan
    s = str(value).strip().lower().replace(",", "")
    # Ranges in this dataset are expressed in square feet; use their midpoint.
    range_match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*", s)
    if range_match:
        return (float(range_match.group(1)) + float(range_match.group(2))) / 2

    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(.*?)\s*", s)
    if match:
        amount = float(match.group(1))
        unit = match.group(2).strip()
        if not unit or unit in {"sqft", "sq ft", "square feet", "square foot"}:
            return amount
        for label, factor in SQFT_FACTORS.items():
            if unit == label:
                return amount * factor
        return np.nan
    return np.nan


def clean_data():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Raw dataset not found: {SOURCE}")

    df = pd.read_csv(SOURCE)
    required = {"area_type", "location", "size", "total_sqft", "bath", "price"}
    missing_columns = required - set(df.columns)
    if missing_columns:
        raise ValueError(f"Dataset is missing expected Kaggle columns: {sorted(missing_columns)}")

    original_rows = len(df)
    duplicate_rows = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    out = pd.DataFrame(index=df.index)
    out["property_id"] = [f"BLR{i:05d}" for i in range(1, len(df) + 1)]
    out["location"] = df["location"].astype("string").str.strip().str.replace(r"\s+", " ", regex=True).str.title()
    out["area_sqft"] = df["total_sqft"].apply(sqft_to_number)
    out["bedrooms"] = pd.to_numeric(
        df["size"].astype("string").str.extract(r"(\d+(?:\.\d+)?)", expand=False),
        errors="coerce",
    )
    out["bathrooms"] = pd.to_numeric(df["bath"], errors="coerce")
    # Kaggle's area_type describes the measurement basis, not the dwelling type.
    # Keep it accurately named instead of incorrectly calling it property_type.
    out["area_type"] = df["area_type"].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    out["price_inr"] = pd.to_numeric(df["price"], errors="coerce") * 100000

    out["location"] = out["location"].replace("", pd.NA)
    invalid_or_missing = out["location"].isna() | out["area_sqft"].isna() | out["price_inr"].isna()
    out = out.loc[~invalid_or_missing].copy()
    rows_after_required = len(out)

    # Impute incomplete room/bath counts with the median of valid observations.
    for col in ["bedrooms", "bathrooms"]:
        out[col] = out[col].replace([np.inf, -np.inf], np.nan)
        median = out[col].median()
        out[col] = out[col].fillna(median if pd.notna(median) else 0)

    out["area_type"] = out["area_type"].fillna(out["area_type"].mode().iloc[0])
    out = out[(out["area_sqft"] > 0) & (out["price_inr"] > 0)].copy()
    # IQR winsorization retains records while limiting extreme area/price influence.
    outlier_caps = {}
    for col in ["area_sqft", "price_inr"]:
        q1, q3 = out[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        count = int(((out[col] < lower) | (out[col] > upper)).sum())
        out[col] = out[col].clip(lower, upper)
        outlier_caps[col] = {"lower": lower, "upper": upper, "capped": count}

    out["bedrooms"] = out["bedrooms"].round().astype(int)
    out["bathrooms"] = out["bathrooms"].round(1)
    out["location_code"] = out["location"].astype("category").cat.codes
    out["area_type_code"] = out["area_type"].astype("category").cat.codes
    out = out.reset_index(drop=True)
    out.to_csv(OUTPUT, index=False)

    report = f'''# Kaggle Bengaluru House Price Data — Cleaning Summary\n\n\
- Original rows: **{original_rows:,}**\n- Exact duplicate rows removed: **{duplicate_rows:,}**\n- Rows removed for missing location, unparseable area, or invalid price: **{len(df.drop_duplicates()) - rows_after_required:,}**\n- Rows in cleaned dataset: **{len(out):,}**\n- Original columns: **{len(df.columns)}**\n- Cleaned columns: `property_id`, `location`, `area_sqft`, `bedrooms`, `bathrooms`, `area_type`, `price_inr`, `location_code`, `area_type_code`.\n\n## Cleaning operations\n\n1. Removed exact duplicate records.\n2. Standardized location whitespace and capitalization.\n3. Converted `total_sqft` numeric values and ranges to square feet; converted explicitly labelled square metres, square yards, acres, cents, guntha, perch, and grounds to square feet.\n4. Extracted bedroom counts from values such as `2 BHK` and `4 Bedroom`.\n5. Converted Kaggle `price` values from lakh rupees to INR (`price × 100,000`).\n6. Imputed missing bedroom and bathroom counts using their medians; imputed missing `area_type` using its mode.\n7. Removed records with missing location, unparseable/non-positive area, or invalid/non-positive price.\n8. Applied IQR-based capping to area and price outliers, retaining the records.\n9. Encoded location and area type as integer category codes.\n\n## Outlier caps\n\n| Field | Lower bound | Upper bound | Values capped |\n|---|---:|---:|---:|\n| Area (sq ft) | {outlier_caps['area_sqft']['lower']:.2f} | {outlier_caps['area_sqft']['upper']:.2f} | {outlier_caps['area_sqft']['capped']:,} |\n| Price (INR) | {outlier_caps['price_inr']['lower']:.2f} | {outlier_caps['price_inr']['upper']:.2f} | {outlier_caps['price_inr']['capped']:,} |\n\n**Important:** Kaggle's `area_type` describes the area measurement category (Super built-up Area, Built-up Area, Plot Area, Carpet Area), not the actual dwelling type. The dashboard labels this field accurately as *Area type*.\n'''
    REPORT.write_text(report, encoding="utf-8")
    print(f"Original rows: {original_rows:,}")
    print(f"Exact duplicates removed: {duplicate_rows:,}")
    print(f"Rows removed for required-field issues: {len(df.drop_duplicates()) - rows_after_required:,}")
    print(f"Saved {len(out):,} cleaned rows to {OUTPUT}")
    return out


if __name__ == "__main__":
    clean_data()
