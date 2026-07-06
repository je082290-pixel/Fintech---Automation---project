# fintech-automation-project

Descripción

Este proyecto tiene como objetivo automatizar la conexión entre sistemas bancarios, bases de datos y procesos repetitivos en atención al cliente para mejorar la eficiencia y reducir errores.

Tecnologías

Python

FastAPI

SQLAlchemy

PostgreSQL o MySQL

Celery

APIs bancarias (Open Banking)

Power Automate / Zapier

Estructura del proyecto

/app

main.py

endpoints.py

models.py

tasks.py

/tests

requirements.txt

Instalación

Clonar el repositorio

Crear y activar un entorno virtual

Instalar dependencias con pip install -r requirements.txt

Uso

Ejecutar la API con:

uvicorn app.main:app --reload

Contribuciones

Bienvenidas. Por favor abre un issue o pull request.

Licencia

MIT

app/main.py

from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "API de automatización fintech funcionando"}
