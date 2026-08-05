from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "API de automatización fintech funcionando"}
