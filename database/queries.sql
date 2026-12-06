-- 1. Overall dataset KPIs
SELECT COUNT(*) AS total_listings, ROUND(AVG(Selling_Price),2) AS average_price,
       ROUND(MIN(Selling_Price),2) AS minimum_price, ROUND(MAX(Selling_Price),2) AS maximum_price
FROM automobiles;

-- 2. Top 10 brands by number of listings
SELECT Brand, COUNT(*) AS listing_count FROM automobiles
GROUP BY Brand ORDER BY listing_count DESC LIMIT 10;

-- 3. Average selling price by fuel type
SELECT Fuel, COUNT(*) AS listings, ROUND(AVG(Selling_Price),2) AS average_price
FROM automobiles GROUP BY Fuel ORDER BY average_price DESC;

-- 4. Average price by transmission
SELECT Transmission, COUNT(*) AS listings, ROUND(AVG(Selling_Price),2) AS average_price
FROM automobiles GROUP BY Transmission ORDER BY average_price DESC;

-- 5. Average price by ownership category
SELECT Owner, COUNT(*) AS listings, ROUND(AVG(Selling_Price),2) AS average_price
FROM automobiles GROUP BY Owner ORDER BY average_price DESC;

-- 6. Average price by vehicle age band
SELECT CASE WHEN Vehicle_Age <= 3 THEN '0-3 years'
            WHEN Vehicle_Age <= 7 THEN '4-7 years'
            WHEN Vehicle_Age <= 12 THEN '8-12 years' ELSE '13+ years' END AS age_band,
       COUNT(*) AS listings, ROUND(AVG(Selling_Price),2) AS average_price
FROM automobiles GROUP BY age_band ORDER BY average_price DESC;

-- 7. Top 10 models by average selling price (minimum 5 listings)
SELECT Brand, Model, COUNT(*) AS listings, ROUND(AVG(Selling_Price),2) AS average_price
FROM automobiles GROUP BY Brand, Model HAVING COUNT(*) >= 5
ORDER BY average_price DESC LIMIT 10;

-- 8. Average price by seller type
SELECT Seller_Type, COUNT(*) AS listings, ROUND(AVG(Selling_Price),2) AS average_price
FROM automobiles GROUP BY Seller_Type ORDER BY average_price DESC;
