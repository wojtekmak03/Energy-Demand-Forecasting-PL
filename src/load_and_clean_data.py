import pandas as pd
import os 
from pathlib import Path
from config import LOAD_DATA_DIR, WEATHER_DATA_DIR

def get_energy_data(folder_path=LOAD_DATA_DIR):
    """Load energy data (Input: files CSV  (UTC))"""
    print("--- Loading Energy Data ---")
    folder = Path(folder_path) 
    data_frames = []

    #  2015 - 2024 
    for year in range(2015, 2025):
       
        file_path = folder / f"{year}.csv" 
        
        if file_path.exists(): 
            df = pd.read_csv(file_path)
            

            df['Datetime_UTC'] = pd.to_datetime(
                df['MTU (UTC)'].str.split(' - ').str[0], 
                dayfirst=True, 
                utc=True 
            )

            df.drop(columns=['Area', 'MTU (UTC)'], inplace=True, errors='ignore')
            data_frames.append(df)

    #2025 - 2026 (Format: 15-minutowy -> Resampling to 1h)
    for year in [2025, 2026]:
        file_path = folder / f"{year}.csv"
        if file_path.exists():
            df = pd.read_csv(file_path)
  
            df['Datetime_UTC'] = pd.to_datetime(
                df['MTU (UTC)'].str.split(' - ').str[0], 
                dayfirst=True, 
                utc=True
            )

            # Cleaning figures
            cols_to_fix = ['Actual Total Load (MW)', 'Day-ahead Total Load Forecast (MW)']
            for col in cols_to_fix:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

        
            df = df.set_index('Datetime_UTC')
            
        
            df_hourly = df.resample('1h').agg({
                'Actual Total Load (MW)': 'mean',
                'Day-ahead Total Load Forecast (MW)': 'mean'
            }).reset_index()

            df_hourly.dropna(inplace=True) 
            data_frames.append(df_hourly)

    # Merge
    full_data = pd.concat(data_frames, ignore_index=True)
    full_data.sort_values('Datetime_UTC', inplace=True)
    full_data.drop_duplicates(subset='Datetime_UTC', inplace=True)


    full_data['Datetime_local'] = full_data['Datetime_UTC'].dt.tz_convert('Europe/Warsaw').dt.tz_localize(None)

    full_data['UTC+1'] = full_data['Datetime_UTC'].dt.tz_localize(None) + pd.Timedelta(hours=1)


    full_data['Datetime_UTC'] = full_data['Datetime_UTC'].dt.tz_localize(None)

    print(f"Energy Loaded: {len(full_data)} rows.")
    return full_data


def get_weather_data(folder_path=WEATHER_DATA_DIR):
    """Load weather data (Input: CSV (GMT+0))"""
    print("--- Loading Weather Data ---")
     
    folder = Path(folder_path)
     
   
    temp_w = pd.read_csv(folder / "Warsaw.csv")
    temp_c = pd.read_csv(folder / "Cracow.csv")
    temp_g = pd.read_csv(folder / "Gdansk.csv")
    
    temp = pd.concat(
        [temp_c['time'], temp_c['temperature_C'], temp_g['temperature_C'], temp_w['temperature_C']], 
        axis=1,
        keys=['time', 'Cracow', 'Gdansk', 'Warsaw']
    )
    

    temp['Datetime_UTC'] = pd.to_datetime(temp['time'], utc=True)


    temp['UTC+1'] = temp['Datetime_UTC'].dt.tz_localize(None) + pd.Timedelta(hours=1)

    temp['Datetime_UTC'] = temp['Datetime_UTC'].dt.tz_localize(None)
    

    temp = temp[temp['Datetime_UTC'] <= "2026-02-08 23:00"]
    

    temp['mean_temp'] = temp[['Cracow', 'Gdansk', 'Warsaw']].mean(axis=1)
    

    final_weather = temp[['UTC+1', 'mean_temp']].copy()

    final_weather.dropna(inplace=True)

    print(f"Weather Loaded: {len(final_weather)} rows.")
    return final_weather


def merge_data(energy_df, weather_df):
    """Merger energy and weather data"""
    print("--- Merging Data ---")
    

    df = pd.merge(
        energy_df,
        weather_df,
        on='UTC+1',
        how='inner' 
    )
    
    return df