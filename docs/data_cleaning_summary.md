# Kaggle Bengaluru House Price Data — Cleaning Summary

- Original rows: **13,320**
- Exact duplicate rows removed: **529**
- Rows removed for missing location, unparseable area, or invalid price: **2**
- Rows in cleaned dataset: **12,789**
- Original columns: **9**
- Cleaned columns: `property_id`, `location`, `area_sqft`, `bedrooms`, `bathrooms`, `area_type`, `price_inr`, `location_code`, `area_type_code`.

## Cleaning operations

1. Removed exact duplicate records.
2. Standardized location whitespace and capitalization.
3. Converted `total_sqft` numeric values and ranges to square feet; converted explicitly labelled square metres, square yards, acres, cents, guntha, perch, and grounds to square feet.
4. Extracted bedroom counts from values such as `2 BHK` and `4 Bedroom`.
5. Converted Kaggle `price` values from lakh rupees to INR (`price × 100,000`).
6. Imputed missing bedroom and bathroom counts using their medians; imputed missing `area_type` using its mode.
7. Removed records with missing location, unparseable/non-positive area, or invalid/non-positive price.
8. Applied IQR-based capping to area and price outliers, retaining the records.
9. Encoded location and area type as integer category codes.

## Outlier caps

| Field | Lower bound | Upper bound | Values capped |
|---|---:|---:|---:|
| Area (sq ft) | 210.50 | 2582.50 | 1,164 |
| Price (INR) | -5650000.00 | 22750000.00 | 1,257 |

**Important:** Kaggle's `area_type` describes the area measurement category (Super built-up Area, Built-up Area, Plot Area, Carpet Area), not the actual dwelling type. The dashboard labels this field accurately as *Area type*.
