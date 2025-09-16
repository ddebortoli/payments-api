from fastapi import FastAPI
from routers import mp_router

app = FastAPI(title="Payments API")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(mp_router.router)
