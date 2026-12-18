from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "real_estate.db"
OUT = ROOT / "frontend" / "static" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid")

with sqlite3.connect(DB) as conn:
    df = pd.read_sql("SELECT * FROM properties", conn)

# 1. Relationship between floor area and price, coloured by the dataset's area_type.
plt.figure(figsize=(8, 5))
sns.scatterplot(data=df, x="area_sqft", y="price_inr", hue="area_type", alpha=.65, s=28)
plt.title("Property Price vs Area")
plt.xlabel("Area (sq ft)")
plt.ylabel("Price (INR)")
plt.legend(title="Area type", fontsize=8)
plt.tight_layout()
plt.savefig(OUT / "price_vs_area.png", dpi=150)
plt.close()

# 2. Show locations with at least 10 records to avoid misleading one-listing averages.
loc = (df.groupby("location")["price_inr"].agg(["mean", "count"])
       .query("count >= 10").sort_values("mean").tail(15))
plt.figure(figsize=(9, 6))
plt.barh(loc.index, loc["mean"])
plt.title("15 Higher-Average-Price Locations (10+ Listings)")
plt.xlabel("Average price (INR)")
plt.ylabel("Location")
plt.tight_layout()
plt.savefig(OUT / "price_by_location.png", dpi=150)
plt.close()

# 3. Bedroom groups with enough observations for a readable box plot.
counts = df["bedrooms"].value_counts()
valid_bedrooms = sorted(counts[counts >= 20].index.tolist())
plot_bedrooms = df[df["bedrooms"].isin(valid_bedrooms)]
plt.figure(figsize=(9, 5))
sns.boxplot(data=plot_bedrooms, x="bedrooms", y="price_inr", color=None)
plt.title("Property Price by Number of Bedrooms")
plt.xlabel("Bedrooms")
plt.ylabel("Price (INR)")
plt.tight_layout()
plt.savefig(OUT / "price_by_bedrooms.png", dpi=150)
plt.close()

# 4. Area measurement category (not dwelling/property type).
kind = df.groupby("area_type")["price_inr"].mean().sort_values(ascending=False)
plt.figure(figsize=(8, 5))
plt.bar(kind.index, kind.values)
plt.title("Average Price by Area Type")
plt.xlabel("Area type")
plt.ylabel("Average price (INR)")
plt.xticks(rotation=12, ha="right")
plt.tight_layout()
plt.savefig(OUT / "price_by_type.png", dpi=150)
plt.close()

print(f"Charts saved in {OUT}")
