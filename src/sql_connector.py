import pandas as pd
from ETL import get_sql_engine




def load_data_from_sql():

    engine = get_sql_engine()

    query = """
    SELECT 
        f.Datetime_local,
    f.Actual_Load_MW,
    f.Forecast_PSE_MW,
    f.Temp_Avg,
    d.Year,
    d.Month,
    d.Day,
    d.Hour,
    d.DayOfWeekName,
    d.IsHoliday
    FROM Fact_Energy_Hourly f
    JOIN Dim_Date d ON f.DateKey = d.DateKey
    ORDER BY f.DateKey

    """
    print("Downloading data from SQL...")

    df = pd.read_sql(query, engine)
    print(f"Download {len(df)} rows.")
    return df



def save_predictions_to_sql(y_pred, dates_series, model_name):
    """
    Saves the model results to the Fact_Predictions table.
    """
    engine = get_sql_engine()
    

    df_upload = pd.DataFrame({
        'Datetime_local': dates_series.values,
        'Model_Name': model_name,
        'Predicted_MW': y_pred
    })


    temp_dates = pd.to_datetime(df_upload['Datetime_local'])
    df_upload['DateKey'] = temp_dates.dt.strftime('%Y%m%d%H').astype('int64')

    print(f"Saving {len(df_upload)} rows to model: '{model_name}'...")
    
    try:
        # cleaning up old results
        with engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text(f"DELETE FROM Fact_Predictions WHERE Model_Name = '{model_name}'"))
            conn.commit()

        # Save to SQL
        df_upload.to_sql('Fact_Predictions', con=engine, if_exists='append', index=False)
        print(f" Success! Results: '{model_name}' are in database.")
        
    except Exception as e:
        print(f" Error saving SQL: {e}")