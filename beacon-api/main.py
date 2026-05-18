from fastapi import FastAPI
from api import router as beacon_router

app = FastAPI(title="GA4GH Beacon API", version="2.0")
app.include_router(beacon_router, prefix="/api")
