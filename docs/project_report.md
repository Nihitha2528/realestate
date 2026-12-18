# Real Estate Price Analysis — Project Report

## Abstract
This project analyzes residential property prices using location, floor area, bedroom count and property type. A Python preprocessing pipeline prepares the data, SQLite stores the cleaned records, SQL queries extract insights, and a Flask web application displays summary metrics, charts and property records.

## Objectives
1. Study the relationship between floor area and property price.
2. Compare average prices across locations.
3. Examine how bedroom count relates to price.
4. Compare property types.
5. Build an end-to-end data analytics dashboard.

## Methodology
CSV data is loaded with Pandas. Duplicate records are removed, text values are standardized, missing numeric values are filled using medians, missing categories are filled using modes, implausible non-positive values are excluded, and extreme values are capped using the IQR method. Categorical values are encoded as integer category codes. Clean data is stored in SQLite.

## SQL analysis
The project includes queries for overall summary, average price by location, highest-priced listings, average price by property type, three-or-more-bedroom properties, average price per square foot, and area-band summaries.

## Visualizations
- Scatter plot: area versus price, with property type.
- Bar chart: average price by location.
- Box plot: price distribution by bedroom count.
- Bar chart: average price by property type.

## System architecture
CSV → Pandas cleaning → cleaned CSV → SQLite → Flask routes → HTML/CSS dashboard.

## Results and conclusion
Use the generated dashboard and SQL output to describe the patterns in the chosen real dataset. Do not write numerical conclusions until the real dataset has been loaded and the charts regenerated. The included sample data is synthetic and only demonstrates the software workflow.

## Future scope
Add a properly validated price prediction model, map-based location display, user authentication, and deployment to a hosting platform.
