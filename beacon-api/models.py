from pydantic import BaseModel
from typing import Optional

class BeaconRequest(BaseModel):
    referenceName: str
    referenceBases: Optional[str] = None
    alternateBases: Optional[str] = None
    start: int
    end: int
    datasetIds: list[str] = ["gcc-1000"]

class BeaconResponse(BaseModel):
    beaconId: str = "gcc-beacon"
    exists: bool
    alleleCount: int = 0
    error: Optional[str] = None
