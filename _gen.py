import os, json

base = r'F:\prjs\Projects\projects8\shifa'
dirs = ['src', 'beacon-api', 'variant-browser', 'configs', 'tests', 'schemas']
for d in dirs:
    os.makedirs(os.path.join(base, d), exist_ok=True)

def w(path, content):
    full = os.path.join(base, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print(f'  {path}')

# Root
w('.gitignore', 'venv/\n__pycache__/\n*.pyc\n.env\n*.db\n.vscode/\n.idea/\ndata/\n')
w('.env.example', '# Shifa Environment\nDATABASE_URL=postgresql://shifa:shifa@localhost:5432/shifa\nBEACON_URL=http://localhost:8000\nVARIANT_BROWSER_URL=http://localhost:3000\n')
w('README.md', '# Shifa - Genomic Data Commons\nGA4GH Beacon API + Variant Browser for the region.\n')
w('docker-compose.yml', '''version: "3.8"
services:
  beacon-api:
    build: ./beacon-api
    ports: ["8000:8000"]
    environment:
      - DATABASE_URL=${DATABASE_URL}
    volumes: [./data:/data]
  variant-browser:
    build: ./variant-browser
    ports: ["3000:3000"]
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: shifa
      POSTGRES_USER: shifa
      POSTGRES_PASSWORD: shifa
    ports: ["5432:5432"]
    volumes: [pgdata:/var/lib/postgresql/data]
volumes: {pgdata:}
''')

# Beacon API (GA4GH)
w('beacon-api/Dockerfile', '''FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
''')
w('beacon-api/requirements.txt', 'fastapi==0.109.0\nuvicorn==0.27.0\nsqlalchemy==2.0.25\npsycopg2-binary==2.9.9\npydantic==2.5.0\nhttpx==0.26.0\n')
w('beacon-api/main.py', '''from fastapi import FastAPI
from api import router as beacon_router

app = FastAPI(title="GA4GH Beacon API", version="2.0")
app.include_router(beacon_router, prefix="/api")
''')
w('beacon-api/models.py', '''from pydantic import BaseModel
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
''')
w('beacon-api/db.py', '''from sqlalchemy import create_engine, text
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./shifa.db")
engine = create_engine(DATABASE_URL)

def query_variants(ref_name: str, start: int, end: int, ref_bases: str = None, alt_bases: str = None):
    with engine.connect() as conn:
        sql = text("""
            SELECT COUNT(*) FROM variants
            WHERE reference_name = :ref
            AND start_pos >= :start
            AND end_pos <= :end
        """)
        result = conn.execute(sql, {"ref": ref_name, "start": start, "end": end})
        return result.scalar() > 0, result.scalar()
''')
w('beacon-api/api.py', '''from fastapi import APIRouter, HTTPException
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
''')
w('beacon-api/schemas/beacon-v2.json', json.dumps({
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "Beacon v2 Allele Request",
    "type": "object",
    "properties": {
        "referenceName": {"type": "string"},
        "referenceBases": {"type": "string", "pattern": "^[ACGT]+$"},
        "alternateBases": {"type": "string", "pattern": "^[ACGT]+$"},
        "start": {"type": "integer", "minimum": 0},
        "end": {"type": "integer", "minimum": 0}
    },
    "required": ["referenceName", "start", "end"]
}, indent=2))

# Variant Browser (Next.js)
w('variant-browser/package.json', json.dumps({
    "name": "variant-browser", "version": "0.1.0", "private": True,
    "scripts": {"dev": "next dev -p 3000", "build": "next build", "start": "next start"},
    "dependencies": {"next": "^14.1.0", "react": "^18.2.0", "react-dom": "^18.2.0", "axios": "^1.6.0", "react-igv": "^1.1.0"}
}, indent=2))
w('variant-browser/Dockerfile', '''FROM node:20-alpine
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
''')
w('variant-browser/next.config.js', '/** @type {import("next").NextConfig} */\nmodule.exports = { reactStrictMode: true };\n')
w('variant-browser/src/app/layout.js', 'export const metadata = { title: "Shifa Variant Browser" };\nexport default function RootLayout({ children }) { return <html lang="en"><body>{children}</body></html>; }\n')
w('variant-browser/src/app/page.js', '''
export default function VariantBrowser() {
  return <div className="min-h-screen bg-gray-50">
    <header className="bg-red-700 text-white p-4 text-xl font-bold">Shifa - Genomic Variant Browser</header>
    <main className="p-4 max-w-6xl mx-auto">
      <div className="bg-white rounded-lg shadow p-4 mb-4">
        <h2 className="font-semibold mb-2">GA4GH Beacon Query</h2>
        <div className="grid grid-cols-4 gap-2">
          <input className="border p-2 rounded" placeholder="chr (e.g. 17)" />
          <input className="border p-2 rounded" placeholder="Start" type="number" />
          <input className="border p-2 rounded" placeholder="End" type="number" />
          <button className="bg-red-600 text-white p-2 rounded hover:bg-red-700">Query</button>
        </div>
      </div>
      <div className="bg-white rounded-lg shadow p-4">
        <h3 className="font-semibold mb-2">Results</h3>
        <p className="text-gray-500">Submit a query to search variants across GCC populations</p>
      </div>
    </main>
  </div>;
}''')

# Tests
w('tests/test_beacon.py', '''from httpx import AsyncClient
from beacon-api.main import app

async def test_beacon():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.get("/api/beacon")
    assert resp.status_code == 200
    data = resp.json()
    assert "exists" in data

async def test_query():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.post("/api/query", json={
            "referenceName": "17", "start": 7570000, "end": 7590000,
            "datasetIds": ["gcc-1000"]
        })
    assert resp.status_code == 200
''')

w('schemas/genomic-vcf.schema.json', json.dumps({
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "chrom": {"type": "string"}, "pos": {"type": "integer"},
        "id": {"type": "string"}, "ref": {"type": "string"},
        "alt": {"type": "string"}, "qual": {"type": "number"},
        "filter": {"type": "string"}
    }
}, indent=2))

print('Shifa project created!')
