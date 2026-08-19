import yfinance as yf
import pandas as pd
import numpy as np

def fetch_financial_data(ticker="QQQ", start_date="2020-01-01", end_date="2026-08-01"):
    print(f"Descargando datos históricos para {ticker}...")
    # Descargar datos de Yahoo Finance
    df = yf.download(ticker, start=start_date, end=end_date, progress=False)
    return df

def clean_and_engineer_features(df):
    print("Procesando variables financieras y limpiando datos...")
    
    # Manejar el formato de columnas de la versión reciente de yfinance
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)
        
    # Crear las variables que tu modelo está esperando
    df['Target_Return'] = df['Close'].pct_change()
    df['SMA_10'] = df['Close'].rolling(window=10).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    df['Volatility_10'] = df['Target_Return'].rolling(window=10).std()
    
    # Detectar valores atípicos (3 desviaciones estándar)
    std_dev = df['Target_Return'].std()
    df['Is_Outlier'] = np.where(abs(df['Target_Return']) > (3 * std_dev), 1, 0)
    
    # Eliminar valores nulos producto de los cálculos
    df_cleaned = df.dropna()
    
    print(f"Datos listos: {len(df_cleaned)} registros preparados.")
    return df_cleaned