-- 1. Total properties and average price
SELECT COUNT(*) AS total_properties, ROUND(AVG(price_inr), 0) AS average_price
FROM properties;

-- 2. Average price by location (locations with at least 10 listings)
SELECT location, ROUND(AVG(price_inr), 0) AS avg_price, COUNT(*) AS property_count
FROM properties GROUP BY location HAVING COUNT(*) >= 10 ORDER BY avg_price DESC;

-- 3. Most expensive properties after documented IQR capping
SELECT property_id, location, area_sqft, bedrooms, area_type, price_inr
FROM properties ORDER BY price_inr DESC LIMIT 10;

-- 4. Average price by area measurement type
SELECT area_type, ROUND(AVG(price_inr), 0) AS avg_price, COUNT(*) AS count
FROM properties GROUP BY area_type ORDER BY avg_price DESC;

-- 5. Properties with at least 3 bedrooms
SELECT property_id, location, bedrooms, area_sqft, price_inr
FROM properties WHERE bedrooms >= 3 ORDER BY price_inr DESC;

-- 6. Average price per square foot by location
SELECT location, ROUND(AVG(price_inr / area_sqft), 0) AS avg_price_per_sqft
FROM properties GROUP BY location ORDER BY avg_price_per_sqft DESC;

-- 7. Area band summary
SELECT CASE WHEN area_sqft < 800 THEN 'Below 800'
            WHEN area_sqft < 1500 THEN '800-1499'
            WHEN area_sqft < 2500 THEN '1500-2499'
            ELSE '2500+' END AS area_band,
       COUNT(*) AS properties, ROUND(AVG(price_inr),0) AS avg_price
FROM properties GROUP BY area_band ORDER BY properties DESC;
