import pytest 
import pandas as pd
from pathlib import Path

from src.load_and_clean_data import get_weather_data 

# --- Fixture: Preparing the test environment ---
@pytest.fixture 
def mock_weather_folder(tmp_path):
    folder = tmp_path / "weather_data"
    folder.mkdir()
    

    csv_content = """time,temperature_C
2015-12-07T14:00,{}
2015-12-07T16:00,{}
"""

    (folder / "Warsaw.csv").write_text(csv_content.format(10, 20), encoding='utf-8')
    (folder / "Cracow.csv").write_text(csv_content.format(20, 20), encoding='utf-8')
    (folder / "Gdansk.csv").write_text(csv_content.format(30, 20), encoding='utf-8')

    return folder

# --- Tests Proper ---

def test_calculation_of_mean(mock_weather_folder):
    """Checks if the average temperature is calculated correctly."""
    df = get_weather_data(mock_weather_folder)


    row = df.iloc[0]
    assert row['mean_temp'] == 20.0

def test_datetime_conversion(mock_weather_folder):
    """Checks if the time column is a datetime column."""
    df = get_weather_data(mock_weather_folder)
    

    assert pd.api.types.is_datetime64_any_dtype(df['UTC+1'])

def test_columns_structure(mock_weather_folder):
    """Checks if the resulting DataFrame has proper columns"""
    df = get_weather_data(mock_weather_folder)
    

    expected_cols = ['UTC+1', 'mean_temp']
    for col in expected_cols:
        assert col in df.columns