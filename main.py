from typing import Optional
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from enum import Enum
from datetime import datetime

app = FastAPI(
title="Backend Dashboard Pengguna",
description=(
    "API sederhana untuk mengelola data pengguna, dibangun "
    "Untuk latihan Pengembangan Aplikasi Web."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
from fastapi import Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

class PeranPengguna(str, Enum):
    admin = "admin"
    anggota = "anggota"


class Alamat(BaseModel):
    kota: str
    kode_pos: str

class UserIn(BaseModel):
    name: str
    username: str
    email: str
    password: str
    peran: PeranPengguna = PeranPengguna.anggota
    alamat: Optional[Alamat] = None


class UserOut(BaseModel):
    id: int
    name: str
    username: str
    email: str
    peran: PeranPengguna = PeranPengguna.anggota
    alamat: Optional[Alamat] = None
    dibuat_pada: str

users_db = [
    {
        "id":1,
        "name": "Leanne Graham",
        "username": "Bret",
        "email": "Sincere@april.biz",
    },
    {
        "id": 2,
        "name": "Ervin Howell",
        "username": "Antonette",
        "email": "Shanna@melissa.tv",
    },
    {
        "id": 3,
        "name": "Clementine Bauch",
        "username": "Samantha",
        "email": "Nathan@yesenia.net",
    },
    {
        "id": 4,
        "name": "Patricia Lebsack",
        "username": "Karianne",
        "email": "Julianne.OConner@kory.org",
    },
    {
        "id": 5,
        "name": "Chelsey Dietrich",
        "username": "Kamren",
        "email": "Lucio_Hettinger@annie.ca",
    },

]

@app.get("/", tags=["Root"])
def baca_root():
    return {"pesan": "Backend FastAPI berjalan"}


@app.get(
    "/users",
    tags=["Users"],
    response_model=list[UserOut],
    summary="Ambil daftar pengguna",
    description=(
        "Mengembalikan seluruh data pengguna. Bisa disaring "
        "dengan query parameter q untuk mencari berdasarkan "
        "name atau username."
    ),
)
@limiter.limit("3/10seconds")
def baca_semua_pengguna(request: Request, q: Optional[str] = None):
    if q:
        kata_kunci = q.lower()
        hasil = [
            u for u in users_db
            if kata_kunci in u["name"].lower()
            or kata_kunci in u["username"].lower()
        ]
        return hasil
    return users_db


@app.get(
    "/users/{user_id}",
    tags=["Users"],
    response_model=UserOut,
    summary="Ambil satu pengguna",
    description=(
        "Mengembalikan satu pengguna berdasarkan id. "
        "Mengembalikan 404 kalau id tidak ditemukan."
    ),
)

def baca_satu_pengguna(user_id: int):
    for user in users_db:
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan")


@app.post(
    "/users",
    status_code=201,
    tags=["Users"],
    response_model=UserOut,
    summary="Tambah pengguna baru",
    description=(
        "Menerima data pengguna baru (termasuk password) dan "
        "mengembalikan data pengguna TANPA password."
    ),
)
def tambah_pengguna(user: UserIn):
    id_baru = max(u["id"] for u in users_db) + 1
    pengguna_baru = {
        "id": id_baru,
        **user.model_dump(),
        "dibuat_pada": datetime.now().isoformat(),
    }
    users_db.append(pengguna_baru)
    return pengguna_baru
class PesanRespons(BaseModel):
    pesan: str


@app.delete(
    "/users/{user_id}",
    tags=["Users"],
    response_model=PesanRespons,
    summary="Hapus pengguna",
    description="Menghapus satu pengguna berdasarkan id atau mengembalikan 404 jika tidak ditemukan.",
)
def hapus_pengguna(user_id: int):
    for index, user in enumerate(users_db):
        if user["id"] == user_id:
            users_db.pop(index)
            return {"pesan": f"Pengguna dengan id {user_id} berhasil dihapus"}
    raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan")

