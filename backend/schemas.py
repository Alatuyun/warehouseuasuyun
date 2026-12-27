from pydantic import BaseModel, Field
from typing import Optional

class BarangIn(BaseModel):
    nama: str = Field(..., min_length=2)
    kategori: str = Field(..., min_length=2)
    jumlah_stok: int = Field(..., ge=0)
    lokasi_gudang: str = Field(..., min_length=2)
    min_stok: int = Field(default=10, ge=0)

class BarangUpdate(BaseModel):
    jumlah_stok: int = Field(..., ge=0)

class BarangOut(BarangIn):
    id: int

    class Config:
        from_attributes = True

class PesanRespons(BaseModel):
    pesan: str