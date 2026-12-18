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

plt.figure(figsize=(8,5))
sns.scatterplot(data=df, x="area_sqft", y="price_inr", hue="property_type", alpha=.7)
plt.title("Property Price vs Area"); plt.xlabel("Area (sq ft)"); plt.ylabel("Price (INR)")
plt.tight_layout(); plt.savefig(OUT/"price_vs_area.png", dpi=150); plt.close()

loc = df.groupby("location")["price_inr"].mean().sort_values(ascending=True)
plt.figure(figsize=(9,5))
plt.barh(loc.index, loc.values)
plt.title("Average Property Price by Location"); plt.xlabel("Average price (INR)"); plt.ylabel("Location")
plt.tight_layout(); plt.savefig(OUT/"price_by_location.png", dpi=150); plt.close()

plt.figure(figsize=(8,5))
sns.boxplot(data=df, x="bedrooms", y="price_inr")
plt.title("Property Price by Number of Bedrooms"); plt.xlabel("Bedrooms"); plt.ylabel("Price (INR)")
plt.tight_layout(); plt.savefig(OUT/"price_by_bedrooms.png", dpi=150); plt.close()

kind = df.groupby("property_type")["price_inr"].mean().sort_values(ascending=False)
plt.figure(figsize=(8,5))
plt.bar(kind.index, kind.values)
plt.title("Average Price by Property Type"); plt.xlabel("Property type"); plt.ylabel("Average price (INR)")
plt.tight_layout(); plt.savefig(OUT/"price_by_type.png", dpi=150); plt.close()
print(f"Charts saved in {OUT}")
