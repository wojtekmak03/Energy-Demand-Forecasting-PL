import pytest 
import pandas as pd
import numpy as np
from src.load_and_clean_data import get_energy_data

# --- Fixture: Preparing the test environment ---
@pytest.fixture 
def mock_energy_folder(tmp_path):
    folder = tmp_path / "load_data"
    folder.mkdir()
    

    csv_content_2023 = """MTU (UTC),Area,Actual Total Load (MW), Day-ahead Total Load Forecast (MW)
01.01.2023 12:00 - 01.01.2023 13:00,Poland,20000, 19500
01.01.2023 13:00 - 01.01.2023 14:00,Poland,21000, 22000
"""
    p2023 = folder / "2023.csv"
    p2023.write_text(csv_content_2023, encoding='utf-8')


    csv_content_2025 = """MTU (UTC),Area,Actual Total Load (MW),Day-ahead Total Load Forecast (MW)
01.01.2025 10:00 - 01.01.2025 11:00,Poland,22000,21500
01.01.2025 11:00 - 01.01.2025 12:00,Poland,-,22000
"""
    p2025 = folder / "2025.csv"
    p2025.write_text(csv_content_2025, encoding='utf-8')

    return str(folder)


# --- Tests Proper ---

def test_data_columns_and_types(mock_energy_folder):
    """Checks if the resulting DataFrame has valid columns and data types."""
    df = get_energy_data(mock_energy_folder)


    assert isinstance(df, pd.DataFrame)
    assert not df.empty


    expected_columns = ['Datetime_UTC', 'Datetime_local', 'Actual Total Load (MW)', 'Day-ahead Total Load Forecast (MW)']
    for col in expected_columns:
        assert col in df.columns


    assert pd.api.types.is_datetime64_any_dtype(df['Datetime_local'])
    assert pd.api.types.is_numeric_dtype(df['Actual Total Load (MW)'])


def test_timezone_conversion(mock_energy_folder):
    """Key test: Does the conversion from UTC to Polish time work?
    For January 1st (winter), the difference should be +1 hour."""
    df = get_energy_data(mock_energy_folder)
    

    row = df[df['Datetime_UTC'].dt.year == 2023].iloc[0]


    assert row['Datetime_local'].hour == 13 


def test_2025_handling(mock_energy_folder):
    """Checks file-specific logic for 2025 (resampling/cleaning)"""
    df = get_energy_data(mock_energy_folder)
    
    df_2025 = df[df['Datetime_UTC'].dt.year == 2025]


    assert len(df_2025) == 1
    assert df_2025.iloc[0]['Actual Total Load (MW)'] == 22000


def test_missing_folder_handling():
    """What happens if the folder does not exist or is empty?"""

    with pytest.raises(ValueError):
        get_energy_data("folder does not exist")