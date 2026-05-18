from fastapi import APIRouter, HTTPException
from models import BeaconRequest, BeaconResponse
from db import query_variants

router = APIRouter()

@router.get("/beacon", response_model=BeaconResponse)
async def get_beacon():
    return BeaconResponse(exists=False, alleleCount=0)

@router.post("/query", response_model=BeaconResponse)
async def query_beacon(req: BeaconRequest):
    exists, count = query_variants(req.referenceName, req.start, req.end, req.referenceBases, req.alternateBases)
    return BeaconResponse(exists=exists, alleleCount=count)

@router.get("/datasets")
async def list_datasets():
    return {"datasets": ["gcc-1000"], "count": 1}
