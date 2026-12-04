-- 1. Global title sales across recorded platform releases.
SELECT g.Name, ROUND(SUM(f.Global_Sales), 2) AS Million_Units
FROM Fact_Game_Sales f JOIN Dim_Game g USING (Game_ID)
GROUP BY g.Game_ID ORDER BY Million_Units DESC, g.Name LIMIT 10;

-- 2. Leading genre per region. Keep ties.
WITH totals AS (
    SELECT r.Region, g.Genre, SUM(r.Regional_Sales) AS Sales
    FROM Fact_Region_Sales r JOIN Fact_Game_Sales f USING (Sales_ID)
    JOIN Dim_Genre g USING (Genre_ID)
    GROUP BY r.Region, g.Genre
), ranks AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY Region ORDER BY Sales DESC) AS Position FROM totals
)
SELECT Region, Genre, ROUND(Sales, 2) AS Million_Units FROM ranks WHERE Position = 1;

-- 3. Publisher concentration and cumulative share.
WITH totals AS (
    SELECT p.Publisher, SUM(f.Global_Sales) AS Sales
    FROM Fact_Game_Sales f JOIN Dim_Publisher p USING (Publisher_ID)
    GROUP BY p.Publisher
)
SELECT Publisher, ROUND(Sales, 2) AS Million_Units,
       Sales / SUM(Sales) OVER () AS Market_Share,
       SUM(Sales) OVER (ORDER BY Sales DESC, Publisher ROWS UNBOUNDED PRECEDING)
           / SUM(Sales) OVER () AS Cumulative_Share
FROM totals ORDER BY Sales DESC, Publisher;

-- 4. Release-cohort sales and year-over-year growth for adjacent observed years.
WITH totals AS (
    SELECT y.Release_Year, COUNT(*) AS Releases, SUM(f.Global_Sales) AS Sales
    FROM Fact_Game_Sales f JOIN Dim_Year y USING (Year_ID)
    WHERE y.Release_Year BETWEEN 1980 AND 2016
    GROUP BY y.Release_Year
)
SELECT cur.Release_Year, cur.Releases, ROUND(cur.Sales, 2) AS Million_Units,
       (cur.Sales - prev.Sales) / NULLIF(prev.Sales, 0) AS YoY
FROM totals cur LEFT JOIN totals prev ON prev.Release_Year = cur.Release_Year - 1
ORDER BY cur.Release_Year;

-- 5. Release volume and median-independent sales intensity by genre.
SELECT g.Genre, COUNT(*) AS Releases, ROUND(SUM(f.Global_Sales), 2) AS Million_Units,
       ROUND(AVG(f.Global_Sales), 3) AS Million_Units_Per_Release
FROM Fact_Game_Sales f JOIN Dim_Genre g USING (Genre_ID)
GROUP BY g.Genre ORDER BY Million_Units_Per_Release DESC;
