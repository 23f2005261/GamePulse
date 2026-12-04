PRAGMA foreign_keys = ON;

CREATE TABLE Dim_Game (Game_ID INTEGER PRIMARY KEY, Name TEXT NOT NULL UNIQUE);
CREATE TABLE Dim_Platform (Platform_ID INTEGER PRIMARY KEY, Platform TEXT NOT NULL UNIQUE);
CREATE TABLE Dim_Genre (Genre_ID INTEGER PRIMARY KEY, Genre TEXT NOT NULL UNIQUE);
CREATE TABLE Dim_Publisher (Publisher_ID INTEGER PRIMARY KEY, Publisher TEXT NOT NULL UNIQUE);
CREATE TABLE Dim_Developer (Developer_ID INTEGER PRIMARY KEY, Developer TEXT NOT NULL UNIQUE);
CREATE TABLE Dim_Rating (Rating_ID INTEGER PRIMARY KEY, Rating TEXT NOT NULL UNIQUE);
CREATE TABLE Dim_Year (Year_ID INTEGER PRIMARY KEY, Release_Year INTEGER NOT NULL UNIQUE);

CREATE TABLE Fact_Game_Sales (
    Sales_ID INTEGER PRIMARY KEY,
    Game_ID INTEGER NOT NULL REFERENCES Dim_Game,
    Platform_ID INTEGER NOT NULL REFERENCES Dim_Platform,
    Genre_ID INTEGER NOT NULL REFERENCES Dim_Genre,
    Publisher_ID INTEGER NOT NULL REFERENCES Dim_Publisher,
    Developer_ID INTEGER NOT NULL REFERENCES Dim_Developer,
    Rating_ID INTEGER NOT NULL REFERENCES Dim_Rating,
    Year_ID INTEGER NOT NULL REFERENCES Dim_Year,
    NA_Sales REAL NOT NULL CHECK (NA_Sales >= 0),
    EU_Sales REAL NOT NULL CHECK (EU_Sales >= 0),
    JP_Sales REAL NOT NULL CHECK (JP_Sales >= 0),
    Other_Sales REAL NOT NULL CHECK (Other_Sales >= 0),
    Global_Sales REAL NOT NULL CHECK (Global_Sales >= 0),
    Critic_Score REAL CHECK (Critic_Score BETWEEN 0 AND 100),
    User_Score REAL CHECK (User_Score BETWEEN 0 AND 10),
    Critic_Count INTEGER CHECK (Critic_Count >= 0),
    User_Count INTEGER CHECK (User_Count >= 0),
    Regional_Difference REAL NOT NULL,
    UNIQUE (Game_ID, Platform_ID, Year_ID)
);

CREATE INDEX sales_year_platform ON Fact_Game_Sales (Year_ID, Platform_ID);
CREATE INDEX sales_publisher_game ON Fact_Game_Sales (Publisher_ID, Game_ID);

CREATE VIEW Fact_Region_Sales AS
    SELECT Sales_ID, 'North America' AS Region, NA_Sales AS Regional_Sales FROM Fact_Game_Sales
    UNION ALL SELECT Sales_ID, 'Europe', EU_Sales FROM Fact_Game_Sales
    UNION ALL SELECT Sales_ID, 'Japan', JP_Sales FROM Fact_Game_Sales
    UNION ALL SELECT Sales_ID, 'Other', Other_Sales FROM Fact_Game_Sales;
