from pathlib import Path
import sqlite3
import pandas as pd
from flask import Flask, render_template, request, jsonify

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "real_estate.db"
app = Flask(__name__, template_folder="../frontend/templates", static_folder="../frontend/static")

def query_db(sql, params=()):
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]

@app.route("/")
def dashboard():
    summary = query_db("""
        SELECT COUNT(*) total, ROUND(AVG(price_inr),0) avg_price,
               ROUND(MAX(price_inr),0) max_price, ROUND(AVG(area_sqft),0) avg_area
        FROM properties
    """)[0]
    locations = query_db("SELECT DISTINCT location FROM properties ORDER BY location")
    selected = request.args.get("location", "")
    if selected:
        properties = query_db("""SELECT * FROM properties WHERE location = ?
                               ORDER BY price_inr DESC LIMIT 100""", (selected,))
    else:
        properties = query_db("SELECT * FROM properties ORDER BY price_inr DESC LIMIT 100")
    insights = query_db("""SELECT location, ROUND(AVG(price_inr),0) avg_price
                           FROM properties GROUP BY location ORDER BY avg_price DESC LIMIT 1""")
    return render_template("index.html", summary=summary, locations=locations,
                           properties=properties, selected=selected, top_location=insights[0])

@app.route("/api/properties")
def api_properties():
    location = request.args.get("location", "")
    if location:
        rows = query_db("SELECT * FROM properties WHERE location = ? LIMIT 200", (location,))
    else:
        rows = query_db("SELECT * FROM properties LIMIT 200")
    return jsonify(rows)

@app.route("/api/insights")
def api_insights():
    return jsonify({
        "by_location": query_db("""SELECT location, ROUND(AVG(price_inr),0) avg_price
                                   FROM properties GROUP BY location ORDER BY avg_price DESC"""),
        "by_area_type": query_db("""SELECT area_type, ROUND(AVG(price_inr),0) avg_price
                                    FROM properties GROUP BY area_type""")
    })

if __name__ == "__main__":
    if not DB.exists():
        raise SystemExit("Database not found. Run preprocessing and database loading steps first.")
    app.run(debug=True)
