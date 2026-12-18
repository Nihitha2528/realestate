from pathlib import Path
import pandas as pd
import numpy as np
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset" / "real_estate_raw.csv"
OUTPUT = ROOT / "dataset" / "real_estate_cleaned.csv"

def first_existing(df, choices):
    for col in choices:
        if col in df.columns:
            return col
    return None

def sqft_to_number(value):
    """Convert values such as 1000, '1000 - 1200', or '1,200' to a number."""
    if pd.isna(value):
        return np.nan
    s = str(value).replace(",", "").strip()
    nums = re.findall(r"\d+(?:\.\d+)?", s)
    if not nums:
        return np.nan
    vals = [float(x) for x in nums[:2]]
    return sum(vals) / len(vals)

def clean_data():
    df = pd.read_csv(SOURCE)
    # Map common Bengaluru House Data/Kaggle column names to project names.
    area_col = first_existing(df, ["area_sqft", "total_sqft", "area", "square_feet"])
    location_col = first_existing(df, ["location", "locality", "city"])
    price_col = first_existing(df, ["price_inr", "price", "Price"])
    room_col = first_existing(df, ["bedrooms", "bhk", "size", "rooms"])
    bath_col = first_existing(df, ["bathrooms", "bath", "baths"])
    type_col = first_existing(df, ["property_type", "type", "area_type"])

    required = {"area": area_col, "location": location_col, "price": price_col}
    missing = [name for name, col in required.items() if col is None]
    if missing:
        raise ValueError(f"Could not identify required columns: {missing}. Check the CSV headers.")

    out = pd.DataFrame()
    id_col = first_existing(df, ["property_id", "id"])
    out["property_id"] = df[id_col].astype(str) if id_col else [f"RE{i+1:05d}" for i in range(len(df))]
    out["location"] = df[location_col].astype("string").str.strip().str.title()
    out["area_sqft"] = df[area_col].apply(sqft_to_number)

    if room_col:
        out["bedrooms"] = pd.to_numeric(
            df[room_col].astype(str).str.extract(r"(\d+(?:\.\d+)?)", expand=False),
            errors="coerce"
        )
    else:
        out["bedrooms"] = np.nan

    out["bathrooms"] = pd.to_numeric(df[bath_col], errors="coerce") if bath_col else np.nan

    if type_col:
        raw_type = df[type_col].astype("string").str.strip().str.lower()
        def normalize_type(v):
            if pd.isna(v): return np.nan
            if "villa" in v: return "Villa"
            if "plot" in v or "independent" in v or "house" in v: return "Independent House"
            return "Apartment"
        out["property_type"] = raw_type.map(normalize_type)
    else:
        out["property_type"] = "Apartment"

    # Bengaluru House Data commonly expresses price in lakh rupees.
    price = pd.to_numeric(df[price_col], errors="coerce")
    if price_col == "price_inr":
        out["price_inr"] = price
    else:
        out["price_inr"] = price * 100000

    out = out.drop_duplicates()
    for col in ["area_sqft", "bedrooms", "bathrooms", "price_inr"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
        if out[col].notna().any():
            out[col] = out[col].fillna(out[col].median())
    for col in ["location", "property_type"]:
        if out[col].notna().any():
            out[col] = out[col].fillna(out[col].mode().iloc[0])
    out = out.dropna(subset=["location", "area_sqft", "price_inr"])
    out = out[(out["area_sqft"] > 0) & (out["price_inr"] > 0)]
    for col in ["area_sqft", "price_inr"]:
        q1, q3 = out[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        if iqr > 0:
            out[col] = out[col].clip(q1 - 1.5 * iqr, q3 + 1.5 * iqr)
    out["bedrooms"] = out["bedrooms"].fillna(0).astype(int)
    out["bathrooms"] = out["bathrooms"].fillna(0)
    out["location_code"] = out["location"].astype("category").cat.codes
    out["property_type_code"] = out["property_type"].astype("category").cat.codes
    out.to_csv(OUTPUT, index=False)
    print(f"Saved {len(out)} cleaned rows to {OUTPUT}")
    return out

if __name__ == "__main__":
    clean_data()
