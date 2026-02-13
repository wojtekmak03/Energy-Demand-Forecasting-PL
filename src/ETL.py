
from sqlalchemy import create_engine
import urllib
import pandas as pd
import holidays
from dotenv import load_dotenv
from config import ENV_FILE_PATH
import os
from load_and_clean_data import get_energy_data, get_weather_data, merge_data

load_dotenv(dotenv_path=ENV_FILE_PATH)

def get_sql_engine():

    server = os.getenv('DB_SERVER', 'localhost') 
    database = os.getenv('DB_DATABASE', 'EnergyProject')
    driver = os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server')

    connection_string = (
        f"mssql+pyodbc://@{server}/{database}?"
        f"driver={driver}&"
        "Trusted_Connection=yes"
    )
    
    engine = create_engine(connection_string)
    return engine

def Energy_ETL_sql(data: pd.DataFrame):
    print("--- Starting to load Fact_Energy_Hourly ---")
    
    
    data['DateKey'] = data['UTC+1'].dt.strftime('%Y%m%d%H').astype(int)


    
    data_to_sql = data.rename(columns={

        'Actual Total Load (MW)': 'Actual_Load_MW',
        'Day-ahead Total Load Forecast (MW)': 'Forecast_PSE_MW',
        'mean_temp': 'Temp_Avg'
    })


    if 'Datetime_local' not in data_to_sql.columns and 'time' in data_to_sql.columns:
         data_to_sql.rename(columns={'time': 'Datetime_local'}, inplace=True)

    # Columns from SQL
    cols_to_keep = ['DateKey', 'Datetime_UTC', 'Datetime_local', 'Actual_Load_MW', 'Forecast_PSE_MW', 'Temp_Avg']
    
    # Checking if columns exist (Debug)
    missing_cols = [c for c in cols_to_keep if c not in data_to_sql.columns]
    if missing_cols:
        print(f"Error: Columns are missing in the DataFrame: {missing_cols}")
        print("Available columns:", data_to_sql.columns)
        return

    data_to_sql = data_to_sql[cols_to_keep]

    engine = get_sql_engine()

    try:
        #  chunksize helps with large uploads
        data_to_sql.to_sql('Fact_Energy_Hourly', con=engine, if_exists='append', index=False, chunksize=1000)
        print(f"Sucess! Load {len(data_to_sql)} rows to Fact_Energy_Hourly.")
    except Exception as e:
        print(f"Error SQL (Fact): {e}")

def Date_ETL_sql():
    print("--- Starting to load Dim_Date ---")
    
    # Range configuraton
    start_date = "2015-01-01"
    end_date = "2026-12-31 23:00"

    
    dates = pd.date_range(start=start_date, end=end_date, freq='h')
    df_dim = pd.DataFrame({'Datetime': dates})

    
    df_dim['DateKey'] = df_dim['Datetime'].dt.strftime('%Y%m%d%H').astype('int64')
    
    #  Calendar features
    df_dim['Year'] = df_dim['Datetime'].dt.year
    df_dim['Month'] = df_dim['Datetime'].dt.month
    df_dim['Day'] = df_dim['Datetime'].dt.day
    df_dim['Hour'] = df_dim['Datetime'].dt.hour
    

    df_dim['DayOfWeekName'] = df_dim['Datetime'].dt.day_name()

    # Holidays
    pl_holidays = holidays.Poland()
    df_dim['IsHoliday'] = df_dim['Datetime'].apply(lambda x: 1 if x in pl_holidays else 0)

 
    cols_to_sql = ['DateKey', 'Year', 'Month', 'Day', 'Hour', 'DayOfWeekName', 'IsHoliday']
    df_upload = df_dim[cols_to_sql]

    engine = get_sql_engine()

    try:
        df_upload.to_sql('Dim_Date', con=engine, if_exists='append', index=False, chunksize=2000)
        print(f"Sucess! Load {len(df_upload)} rows to Dim_Date.")
    except Exception as e:
        print(f"Error SQL (Dim): {e}")

def main():
    # 1. Download and merge data
    energy = get_energy_data()
    weather = get_weather_data()
    final_df = merge_data(energy, weather)
    

    Date_ETL_sql()     
    Energy_ETL_sql(final_df)

if __name__ == "__main__":
    main()