from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import json
from pathlib import Path
from typing import List, Optional
from schemas import BarangIn, BarangUpdate, BarangOut, PesanRespons

app = FastAPI(title="Warehouse / Stock Management API - Kelompok 2")

# Konfigurasi CORS agar frontend lokal & Vercel bisa mengakses API
origins = [
    "http://localhost:5173",
    "https://*.vercel.app",  # Ganti dengan URL Vercel spesifik setelah deploy
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Untuk tahap demo; ganti ke list origins spesifik saat final
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Muat data seed awal (dari data_seed.json PRD)
DATA_FILE = Path(__file__).parent / "data_seed.json"
barang_db: list[dict] = []

if DATA_FILE.exists():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        barang_db = json.load(f)

@app.get("/", response_model=PesanRespons)
def root():
    return {"pesan": "Backend FastAPI Warehouse Management Kelompok 2 berjalan"}

@app.get("/barang", response_model=List[BarangOut])
def get_barang(q: Optional[str] = Query(None, description="Cari nama atau kategori")):
    if q:
        q_lower = q.lower()
        return [
            b for b in barang_db
            if q_lower in b["nama"].lower() or q_lower in b["kategori"].lower()
        ]
    return barang_db

@app.post("/barang", response_model=BarangOut, status_code=201)
def create_barang(item: BarangIn):
    new_id = max([b["id"] for b in barang_db], default=0) + 1
    new_item = {"id": new_id, **item.model_dump()}
    barang_db.append(new_item)
    return new_item

@app.patch("/barang/{barang_id}", response_model=BarangOut)
def update_stok(barang_id: int, payload: BarangUpdate):
    for b in barang_db:
        if b["id"] == barang_id:
            b["jumlah_stok"] = payload.jumlah_stok
            return b
    raise HTTPException(status_code=404, detail="Barang tidak ditemukan")

@app.delete("/barang/{barang_id}", response_model=PesanRespons)
def delete_barang(barang_id: int):
    for i, b in enumerate(barang_db):
        if b["id"] == barang_id:
            barang_db.pop(i)
            return {"pesan": f"Barang dengan ID {barang_id} berhasil dihapus"}
    raise HTTPException(status_code=404, detail="Barang tidak ditemukan")