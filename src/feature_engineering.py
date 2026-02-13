import numpy as np
import pandas as pd

# --- 1. FEATURE ENGINEERING ---
def engineer_features(df, target_col='Actual_Load_MW'):
    """Creates features, cleans NaN, and prepares supporting columns."""
    df = df.copy()
    
    # DATE CONVERSTION
    if not np.issubdtype(df['Datetime_local'].dtype, np.datetime64):
        df['Datetime_local'] = pd.to_datetime(df['Datetime_local'])

    # Supporting time columns
    df['Hour'] = df['Datetime_local'].dt.hour
    df['Month'] = df['Datetime_local'].dt.month
    df['Year'] = df['Datetime_local'].dt.year  
    df['DayOfWeek'] = df['Datetime_local'].dt.dayofweek

    # -Cyclical Features-
    df['Hour_Sin'] = np.sin(2 * np.pi * df['Hour'] / 24)
    df['Hour_Cos'] = np.cos(2 * np.pi * df['Hour'] / 24)
    df['Month_Sin'] = np.sin(2 * np.pi * df['Month'] / 12)
    df['Month_Cos'] = np.cos(2 * np.pi * df['Month'] / 12)

    # --- Lags & Rolling ---
    df['Lag_24h'] = df[target_col].shift(24)
    df['Lag_168h'] = df[target_col].shift(168)
    df['Rolling_Mean_24h'] = df[target_col].shift(1).rolling(window=24).mean()

    # --- Cleaning ---
    # remove rows with NaN caused by lags (at the beginning of the collection).
    df = df.dropna().reset_index(drop=True)
    
    return df

# --- 2. CROSS VALIDATION (Expanding Window) ---
def create_year_based_cv(df_train):
    """
    Creates a list of tuples (train_idx, val_idx) based on years.
    Requires a 'Year' column in df_train.
    """
    years = sorted(df_train['Year'].unique())
    splits = []
    
    # Minimum 2 years of training, validation from the 3rd year
    if len(years) < 3:
        print("NOTE: Not enough years of data to create meaningful cross-validation based on years.")
        return []

    for i in range(2, len(years)):
        val_year = years[i]
        train_years = years[:i]
        
        train_idx = df_train[df_train['Year'].isin(train_years)].index.values
        val_idx = df_train[df_train['Year'] == val_year].index.values
        
        splits.append((train_idx, val_idx))
        
        print(f"CV Fold {i-1}: Train {min(train_years)}-{max(train_years)} | Val {val_year} "
              f"(n_train={len(train_idx)}, n_val={len(val_idx)})")
              
    return splits

# --- 3. MAIN FUNCTION ---
def prepare_model_data(df_raw, feature_cols, split_date='2024-01-01', target_col='Actual_Load_MW'):
    """
    Main function pipeline.
    Returns: X_train, y_train, X_test, y_test, cv_splits
    """
    # A. FEATURE ENEGINEERING
    df_processed = engineer_features(df_raw, target_col)
    
    # B. Masks divide
    train_mask = df_processed['Datetime_local'] < split_date
    test_mask = df_processed['Datetime_local'] >= split_date
    
    # C. Prepare sets
    
    df_train = df_processed[train_mask].reset_index(drop=True)
    df_test = df_processed[test_mask].reset_index(drop=True)
    
    
    X_train = df_train[feature_cols]
    y_train = df_train[target_col]
    
    X_test = df_test[feature_cols]
    y_test = df_test[target_col]
    
    # E. Generation CV (Only trainiing set)

    cv_splits = create_year_based_cv(df_train)
    
    print("-" * 30)
    print(f"Final Shapes:")
    print(f"X_train: {X_train.shape}, y_train: {y_train.shape}")
    print(f"X_test:  {X_test.shape}, y_test:  {y_test.shape}")
    print(f"CV Folds created: {len(cv_splits)}")
    print("-" * 30)

    return X_train, y_train, X_test, y_test, cv_splits