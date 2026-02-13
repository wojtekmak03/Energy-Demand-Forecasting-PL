import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import RobustScaler, StandardScaler
from sklearn.metrics import root_mean_squared_error, mean_absolute_error, r2_score, mean_absolute_percentage_error
from sklearn.model_selection import learning_curve


# Dictionary of  models 
def get_pipeline(model_class, **params):
    """Creates a pipeline for any model."""
    steps = [
        ('scaler', RobustScaler()), 
        ('model', model_class(**params))
    ]
    return Pipeline(steps)

def evaluate_model(y_true, y_pred, model_name="Model"):
    """Return dictionary with results """
    rmse = root_mean_squared_error(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    v = rmse / y_true.mean()
    mape = mean_absolute_percentage_error(y_true, y_pred)
    me = np.mean(y_true - y_pred)
    
    print(f"--- {model_name} Evaluation ---")
    print(f"RMSE: {rmse:.2f}")
    print(f"MAE:  {mae:.2f}")
    print(f"R2:   {r2:.4f}")
    print(f"V:   {v:.2f}")
    print(f"MAPE:   {mape:.2f}")
    print(f"ME:   {me:.2f}")
    
    return {"Model": model_name, "RMSE": rmse, "MAE": mae, "R2": r2, "V": v, "MAPE": mape, 'ME': me}



plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams.update({
    "font.size": 12,
    "axes.titlesize": 16,
    "axes.labelsize": 13,
    "legend.fontsize": 11,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "figure.dpi": 120
})

def plot_learning_curve(model, X, y, cv_folds, model_name):
    train_sizes, train_scores, valid_scores = learning_curve(
        model, X, y,
        cv=cv_folds,
        scoring='neg_root_mean_squared_error',
        n_jobs=-1
    )

    train_errors = -train_scores.mean(axis=1)
    valid_errors = -valid_scores.mean(axis=1)

    train_std = train_scores.std(axis=1)
    valid_std = valid_scores.std(axis=1)

    plt.figure(figsize=(10, 6))

    plt.plot(
        train_sizes, train_errors,
        label="Training RMSE",
        linewidth=2,
        marker='o'
    )
    plt.fill_between(
        train_sizes,
        train_errors - train_std,
        train_errors + train_std,
        alpha=0.15
    )

    plt.plot(
        train_sizes, valid_errors,
        label="Validation RMSE",
        linewidth=2,
        marker='s'
    )
    plt.fill_between(
        train_sizes,
        valid_errors - valid_std,
        valid_errors + valid_std,
        alpha=0.15
    )

    plt.title(f"Learning Curve - {model_name}")
    plt.xlabel("Training Set Size")
    plt.ylabel("RMSE [MW]")
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.show()

def plot_forecast_vs_actual(df, y_test, y_pred, pse_forecast, model_name, start_date='2025-07-01', days_to_plot=14):
    
    
    df['Datetime_local'] = pd.to_datetime(df['Datetime_local'])
    

    if len(y_test) > len(df):

        aligned_dates = df['Datetime_local']
    else:
        aligned_dates = df['Datetime_local'].iloc[-len(y_test):]


    results = pd.DataFrame({
        'Actual': y_test.values if hasattr(y_test, 'values') else y_test,
        'Model': y_pred,
        'PSE Forecast': pse_forecast.values if hasattr(pse_forecast, 'values') else pse_forecast
    }, index=aligned_dates)
    
    
    subset_filtered = results.loc[results.index >= start_date]
    
    
    limit = 24 * days_to_plot
    subset = subset_filtered.iloc[:limit]

    plt.figure(figsize=(15, 6))
    
    plt.plot(subset.index, subset['Actual'], label='Actual Load', color='black', linewidth=2.5, alpha=0.85)
    plt.plot(subset.index, subset['PSE Forecast'], label='PSE Forecast (Benchmark)', linestyle='--', linewidth=2, alpha=0.8)
    plt.plot(subset.index, subset['Model'], label=model_name, linewidth=1.8, alpha=0.9)
    
    plt.title(f"{model_name} vs PSE vs Actual\n"
              f"{subset.index[0].date()} - {subset.index[-1].date()}")
    plt.ylabel("Load [MW]")
    plt.xlabel("Date")
    plt.legend(frameon=False)
    plt.grid(alpha=0.25)
    plt.tight_layout()
    
    plt.show()