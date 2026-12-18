# Real Estate Price Analysis — Project Report

## Abstract

This project analyzes Bengaluru residential property listing prices using the Kaggle Bengaluru House Price Data dataset. Pandas and NumPy are used to clean and transform the source CSV, SQLite stores the prepared records, SQL queries extract analytical summaries, Matplotlib and Seaborn generate visualizations, and a Flask web application presents the results.

## Dataset

- **Name:** Bengaluru House Price Data
- **Publisher:** AmitabhaChakraborty
- **Source:** https://www.kaggle.com/amitabhajoy/bengaluru-house-price-data
- **Licence:** CC0 Public Domain (as displayed on the Kaggle dataset page)
- **Download date:** 18 December 2026
- **Original dimensions:** 13,320 rows and 9 columns
- **Fields:** `area_type`, `availability`, `location`, `size`, `society`, `total_sqft`, `bath`, `balcony`, `price`.

The source dataset contains historical listing data. Price values are expressed in lakh rupees. The `area_type` field represents the measurement category (Super built-up Area, Built-up Area, Plot Area or Carpet Area), not a dwelling category.

## Objectives

1. Study the relationship between floor area and property listing price.
2. Compare average listing prices across Bengaluru locations.
3. Examine how bedroom count relates to listing price.
4. Compare prices across area measurement categories.
5. Build an end-to-end data analytics dashboard.

## Methodology

The original CSV is loaded with Pandas and preserved unchanged. Exact duplicates are removed; location text is standardized; `total_sqft` values, ranges and supported named units are converted to square feet; bedroom counts are extracted from `size`; and `price` is converted from lakh rupees to INR by multiplying by 100,000. Missing bedroom and bathroom counts are imputed using medians, while missing area type is imputed using the mode. Records with missing locations, unparseable or non-positive areas, and invalid or non-positive prices are removed. IQR-based capping is applied to area and price outliers. Location and area type are encoded as integer category codes. The generated `docs/data_cleaning_summary.md` records the actual cleaning counts and thresholds.

## Database and SQL analysis

The cleaned records are stored in the SQLite table `properties`. Seven SQL queries are included for overall summary, average price by location, highest-priced listings, average price by area type, properties with at least three bedrooms, average price per square foot, and area-band summaries.

## Visualizations

- Scatter plot: area versus price, coloured by area type.
- Bar chart: 15 higher-average-price locations with at least 10 listings.
- Box plot: price distribution by bedroom count for bedroom groups with at least 20 records.
- Bar chart: average price by area type.

## System architecture

Kaggle CSV → Pandas/NumPy cleaning → cleaned CSV → SQLite → Flask routes → HTML/CSS dashboard and chart images.

## Results and conclusion

The final cleaned record count and outlier thresholds are recorded in `docs/data_cleaning_summary.md`. The dashboard summary cards, location filter, property table and four charts are generated from the SQLite database populated by the Kaggle dataset. Interpret findings as patterns in this historical listing dataset only; they do not represent current property valuations or confirmed sale prices.

## Limitations and future scope

The source is historical listing data and may not reflect current market conditions or final transaction prices. IQR capping affects extreme values, so the raw CSV is retained for reference. Future work may include a validated price-prediction model, map-based location display and more recent verified transaction data.
