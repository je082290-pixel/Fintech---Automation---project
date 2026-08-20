import pandas as pd
from fastapi import FastAPI
from xgboost import XGBRegressor
from sklearn.ensemble import VotingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

from data_wrangling import clean_and_engineer_features, fetch_financial_data


app = FastAPI(
    title="Fintech Open Banking API",
    description="API para predicción del Nasdaq 100 y automatización de tareas",
    version="1.0.0",
)


def prepare_data_for_modeling(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    data = df.copy()
    data["Target_Next_Day"] = data["Target_Return"].shift(-1)
    data = data.dropna()
    features = ["SMA_10", "SMA_50", "Volatility_10", "Is_Outlier"]
    return data[features], data["Target_Next_Day"]


def train_ensemble_model(X: pd.DataFrame, y: pd.Series) -> VotingRegressor:
    split_index = int(len(X) * 0.8)
    X_train, X_test = X.iloc[:split_index], X.iloc[split_index:]
    y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]

    ensemble = VotingRegressor(
        estimators=[
            ("xgb", XGBRegressor(
                n_estimators=100,
                learning_rate=0.05,
                max_depth=3,
                random_state=42,
            )),
            ("ridge", Ridge(alpha=1.0)),
        ]
    )

    print("Entrenando el ensamble (XGBoost + Ridge)...")
    ensemble.fit(X_train, y_train)

    predictions = ensemble.predict(X_test)
    print("\nMétricas de Evaluación en Datos No Vistos (Test Set):")
    print(f"RMSE (Raíz del Error Cuadrático Medio): {root_mean_squared_error(y_test, predictions):.5f}")
    print(f"MAE (Error Absoluto Medio): {mean_absolute_error(y_test, predictions):.5f}")
    return ensemble


@app.get("/")
def read_root() -> dict[str, str]:
    return {
        "status": "online",
        "mensaje": "¡Bienvenido a la API Financiera! El servidor está funcionando.",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "FastAPI"}


if __name__ == "__main__":
    print("Iniciando pipeline E2E...")
    raw_data = fetch_financial_data(
        ticker="QQQ", start_date="2020-01-01", end_date="2026-08-01"
    )
    processed_data = clean_and_engineer_features(raw_data)
    X, y = prepare_data_for_modeling(processed_data)
    train_ensemble_model(X, y)