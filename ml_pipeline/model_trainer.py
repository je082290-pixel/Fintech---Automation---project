import pandas as pd
import numpy as np
from xgboost import XGBRegressor
from sklearn.linear_model import Ridge
from sklearn.ensemble import VotingRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from data_wrangling import fetch_financial_data, clean_and_engineer_features


def prepare_data_for_modeling(df: pd.DataFrame) -> tuple:
	df['Target_Next_Day'] = df['Target_Return'].shift(-1)
	df = df.dropna()
	features = ['SMA_10', 'SMA_50', 'Volatility_10', 'Is_Outlier']
	X = df[features]
	y = df['Target_Next_Day']
	return X, y


def train_ensemble_model(X: pd.DataFrame, y: pd.Series):
	split_index = int(len(X) * 0.8)
	X_train, X_test = X.iloc[:split_index], X.iloc[split_index:]
	y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]

	model_xgb = XGBRegressor(n_estimators=100, learning_rate=0.05, max_depth=3, random_state=42)
	model_ridge = Ridge(alpha=1.0)

	ensemble = VotingRegressor(estimators=[
		('xgb', model_xgb),
		('ridge', model_ridge)
	])

	print("Entrenando el ensamble (XGBoost + Ridge)...")
	ensemble.fit(X_train, y_train)

	predictions = ensemble.predict(X_test)
	rmse = root_mean_squared_error(y_test, predictions)
	mae = mean_absolute_error(y_test, predictions)

	print("\nMétricas de Evaluación en Datos No Vistos (Test Set):")
	print(f"RMSE (Raíz del Error Cuadrático Medio): {rmse:.5f}")
	print(f"MAE (Error Absoluto Medio): {mae:.5f}")

	return ensemble


if __name__ == "__main__":
	print("Iniciando pipeline E2E...")
	raw_data = fetch_financial_data(ticker="QQQ", start_date="2020-01-01", end_date="2026-08-01")
	processed_data = clean_and_engineer_features(raw_data)

	X, y = prepare_data_for_modeling(processed_data)
	trained_model = train_ensemble_model(X, y)
