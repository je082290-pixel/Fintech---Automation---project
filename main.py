from fastapi import FastAPI
from fastapi.responses import FileResponse  # <--- AQUÍ ESTÁ LA NUEVA HERRAMIENTA
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. BASE DE DATOS
DATABASE_URL = "sqlite:///./fintech_data.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ReporteMercado(Base):
    __tablename__ = "reportes_mercado"
    id = Column(Integer, primary_key=True, index=True)
    fecha_hora = Column(DateTime, default=datetime.now)
    activo = Column(String)
    precio_cierre = Column(Float)
    retorno_diario = Column(Float)
    volatilidad_anual = Column(Float)
    rsi = Column(Float)
    beta_sp500 = Column(Float, nullable=True)

Base.metadata.create_all(bind=engine)

# 2. MOTOR MATEMÁTICO
def calcular_mercado(dias=60):
    tickers = {"Ecopetrol": "EC", "TRM": "COP=X", "Brent": "BZ=F", "SP500": "^GSPC"}
    resultados = {}
    retornos_historicos = {} 
    
    for nombre, simbolo in tickers.items():
        activo = yf.Ticker(simbolo)
        df = activo.history(period=f"{dias}d") 
        if df.empty: continue
        
        df['Retorno'] = df['Close'].pct_change()
        retornos_historicos[nombre] = df['Retorno'].dropna()
        volatilidad = df['Retorno'].std() * np.sqrt(252) * 100
        
        delta = df['Close'].diff()
        ganancia = (delta.where(delta > 0, 0)).ewm(span=14, adjust=False).mean()
        perdida = (-delta.where(delta < 0, 0)).ewm(span=14, adjust=False).mean()
        rs = ganancia / perdida
        df['RSI'] = 100 - (100 / (1 + rs))
        
        ultimo_dato = df.iloc[-1]
        resultados[nombre] = {
            "Precio_Cierre": round(ultimo_dato['Close'], 2),
            "Retorno_Diario_%": round(ultimo_dato['Retorno'] * 100, 2) if not pd.isna(ultimo_dato['Retorno']) else 0,
            "Volatilidad_Anual_%": round(volatilidad, 2),
            "RSI_Actual": round(ultimo_dato['RSI'], 2) if not pd.isna(ultimo_dato['RSI']) else 0
        }

    if "Ecopetrol" in retornos_historicos and "SP500" in retornos_historicos:
        df_beta = pd.DataFrame({"EC": retornos_historicos["Ecopetrol"], "SP500": retornos_historicos["SP500"]}).dropna() 
        beta = df_beta.cov().iloc[0, 1] / df_beta["SP500"].var()
        resultados["Ecopetrol"]["Beta_vs_SP500"] = round(beta, 2)
    return resultados

# 3. TAREA AUTOMATIZADA
def reporte_cierre_mercado():
    print(f"\n--- 💾 GUARDANDO DATOS EN BD: [{datetime.now().strftime('%H:%M:%S')}] ---")
    datos = calcular_mercado()
    db = SessionLocal()
    try:
        for activo_nombre, metricas in datos.items():
            registro = ReporteMercado(
                activo=activo_nombre,
                precio_cierre=metricas["Precio_Cierre"],
                retorno_diario=metricas["Retorno_Diario_%"],
                volatilidad_anual=metricas["Volatilidad_Anual_%"],
                rsi=metricas["RSI_Actual"],
                beta_sp500=metricas.get("Beta_vs_SP500")
            )
            db.add(registro)
        db.commit()
        print("✅ Registros guardados exitosamente en SQLite.")
    except Exception as e:
        print(f"❌ Error al guardar en base de datos: {e}")
        db.rollback()
    finally:
        db.close()

# 4. TEMPORIZADOR
@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = BackgroundScheduler()
    scheduler.add_job(reporte_cierre_mercado, 'interval', minutes=1)
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(title="Fintech Quant API", version="1.7", lifespan=lifespan)

# 5. RUTAS WEB 
@app.get("/analisis/avanzado")
def analisis_en_vivo(dias: int = 60):
    datos = calcular_mercado(dias)
    return {"periodo_analizado_dias": dias, "datos_mercado": datos}

@app.get("/historial")
def consultar_historial():
    db = SessionLocal()
    registros_bd = db.query(ReporteMercado).order_by(ReporteMercado.fecha_hora.desc()).limit(20).all()
    historial_limpio = []
    for r in registros_bd:
        historial_limpio.append({
            "id": r.id,
            "fecha_hora": r.fecha_hora.strftime("%Y-%m-%d %H:%M:%S"),
            "activo": r.activo,
            "precio_cierre": r.precio_cierre,
            "retorno_diario": r.retorno_diario,
            "volatilidad_anual": r.volatilidad_anual,
            "rsi": r.rsi,
            "beta_sp500": r.beta_sp500
        })
    db.close()
    return {"total_registros_mostrados": len(historial_limpio), "historial": historial_limpio}

# 6. RUTA NUEVA PARA DESCARGAR EL CSV
@app.get("/exportar")
def exportar_datos():
    """Genera y descarga un archivo CSV con todo el historial de la base de datos."""
    # Pandas lee SQLite directamente
    query = "SELECT * FROM reportes_mercado"
    df = pd.read_sql(query, engine)
    
    # Guardamos el DataFrame como un archivo CSV físico
    nombre_archivo = "historial_mercado.csv"
    df.to_csv(nombre_archivo, index=False)
    
    # FastApi envía el archivo como descarga al navegador
    return FileResponse(nombre_archivo, media_type="text/csv", filename="reporte_fintech.csv")
