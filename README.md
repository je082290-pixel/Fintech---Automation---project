# 📈 Fintech Open Banking API & Task Automation

Una API financiera construida con FastAPI que automatiza la extracción, análisis cuantitativo y almacenamiento persistente de datos de mercado (Ecopetrol, TRM, Petróleo Brent y S&P 500).

##  Características Principales

Motor Cuantitativo en Vivo: Calcula retornos diarios, volatilidad anualizada, RSI (14 días) y Beta vs S&P 500 en tiempo real.
Automatización de Tareas (Cron Jobs):** Utiliza `APScheduler` para ejecutar análisis de mercado en segundo plano de forma autónoma.
Persistencia de Datos:** Integra `SQLAlchemy` y `SQLite` para almacenar un registro histórico permanente de las métricas generadas por el robot.
Extracción de Datos:** Conexión directa con Yahoo Finance (`yfinance`) para obtener la cotización de los activos.

##  Tecnologías Utilizadas

* Framework Web: FastAPI, Uvicorn
* Data Science & Math: Pandas, NumPy, yfinance
* Automatización: APScheduler
* Base de Datos: SQLite, SQLAlchemy

##  Instalación y Uso Local

1. Clonar el repositorio:
   ```bash
   git clone [ https://github.com/juan-espana/fintech-open-banking-api-task-automation.git