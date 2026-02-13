import pytest
import pandas as pd
from src.load_and_clean_data import merge_data

def test_merge_data_inner_join():
    """
    Checks whether the function correctly combines energy and weather data 
    based on the UTC+1 column (inner join).
    """
    

    shared_time = pd.to_datetime('2023-01-01 12:00:00')
    

    energy_mock = pd.DataFrame({
        'UTC+1': [shared_time, pd.to_datetime('2023-01-01 13:00:00')],
        'Actual Total Load (MW)': [20000, 21000],
        'Datetime_local': [pd.to_datetime('2023-01-01 12:00:00'), pd.to_datetime('2023-01-01 13:00:00')]
    })


    weather_mock = pd.DataFrame({

        'UTC+1': [shared_time, pd.to_datetime('2023-01-01 14:00:00')], 
        'mean_temp': [5.5, 6.0]
    })


    merged_df = merge_data(energy_mock, weather_mock)


    

    assert len(merged_df) == 1
    

    assert 'Actual Total Load (MW)' in merged_df.columns
    assert 'mean_temp' in merged_df.columns
    

    assert merged_df.iloc[0]['mean_temp'] == 5.5
    assert merged_df.iloc[0]['Actual Total Load (MW)'] == 20000

