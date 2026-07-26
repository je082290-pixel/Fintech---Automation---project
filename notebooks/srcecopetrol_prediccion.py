 src/ecopetrol_prediccion.py).

 import yfinance as yf
import matplotlib.pyplot as plt
from statsmodels.tsa.arima.model import ARIMA

# Descargar datos históricos de Ecopetrol
ecopetrol = yf.download("EC", start="2020-01-01", end="2026-01-01")

# Serie de precios de cierre
serie = ecopetrol['Close'].dropna()

# Graficar histórico
plt.figure(figsize=(12,6))
plt.plot(serie, label='Histórico')
plt.title("Evolución histórica de Ecopetrol")
plt.xlabel("Fecha")
plt.ylabel("Precio en USD")
plt.legend()
plt.show()

# Modelo ARIMA
modelo = ARIMA(serie, order=(5,1,0))
modelo_fit = modelo.fit()

# Predicción 30 días
prediccion = modelo_fit.forecast(steps=30)

# Graficar histórico + predicción
plt.figure(figsize=(12,6))
plt.plot(serie, label='Histórico')
plt.plot(range(len(serie), len(serie)+30), prediccion, label='Predicción ARIMA', color='red')
plt.title("Predicción de Ecopetrol con ARIMA")
plt.xlabel("Tiempo")
plt.ylabel("Precio en USD")
plt.legend()
plt.show()
