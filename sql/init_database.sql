
CREATE DATABASE EnergyProject;
GO
USE EnergyProject;
GO

CREATE TABLE Fact_Energy_Hourly (
	DateKey BIGINT PRIMARY KEY,
	Datetime_UTC Datetime NOT NULL,
	Datetime_local Datetime,
	Actual_Load_MW FLOAT,
	Forecast_PSE_MW FLOAT,
	Temp_Avg FLOAT,
)



CREATE TABLE Dim_Date (
	DateKey BIGINT PRIMARY KEY,
	Year INT,
	Month INT,
	Day INT,
	Hour INT,
	DayOfWeekName varchar(20),
	IsHoliday BIT)





CREATE TABLE Fact_Predictions (
    PredictionID INT IDENTITY(1,1) PRIMARY KEY,
    DateKey BIGINT NOT NULL,             
    Datetime_local DATETIME NOT NULL,
    Model_Name NVARCHAR(50) NOT NULL,
    Predicted_MW FLOAT NOT NULL,
    Execution_Date DATETIME DEFAULT GETDATE()
);


