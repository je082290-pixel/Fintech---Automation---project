import yfinance as yf
import matplotlib.pyplot as plt

# Descargar datos históricos de Ecopetrol (ticker: EC en NYSE)
ecopetrol = yf.download("EC", start="2020-01-01", end="2026-01-01")

# Mostrar primeras filas
print("Datos descargados de Ecopetrol:")
print(ecopetrol.head())

# Graficar precios de cierre
plt.figure(figsize=(12,6))
plt.plot(ecopetrol['Close'], label='Precio de cierre Ecopetrol')
plt.title("Evolución histórica de Ecopetrol (NYSE)")
plt.xlabel("Fecha")
plt.ylabel("Precio en USD")
plt.legend()
plt.show()
