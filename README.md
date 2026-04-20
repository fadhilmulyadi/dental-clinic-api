# Odontogram Clinic API

Sistem Manajemen Odontogram Klinik Gigi — RESTful API untuk mengelola data pasien dan catatan pemeriksaan gigi (odontogram).

## Tech Stack

- **Framework**: FastAPI 0.111.0
- **Database**: SQLAlchemy 2.0.30 + SQLite
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)
- **Validation**: Pydantic 2.7.1

## Arsitektur Proyek

```
odontogram_clinic/
├── main.py                  # Entry point aplikasi FastAPI
├── database.py              # Konfigurasi SQLAlchemy engine & session
├── requirements.txt         # Daftar dependensi Python
├── .env                     # Environment variables (SECRET_KEY, dll.)
├── models/                  # SQLAlchemy ORM models
│   ├── __init__.py
│   ├── user.py              # Model User dengan role enum
│   ├── patient.py           # Model Patient dengan gender enum
│   └── odontogram.py        # Model Odontogram dengan JSON field
├── schemas/                 # Pydantic schemas untuk validasi
│   ├── __init__.py
│   ├── user.py              # Schema registrasi & login
│   ├── patient.py           # Schema CRUD pasien + validasi NIK
│   └── odontogram.py        # Schema CRUD odontogram
├── routers/                 # API route handlers
│   ├── __init__.py
│   ├── auth.py              # POST /auth/register, POST /auth/login
│   ├── patients.py          # CRUD /patients
│   └── odontograms.py       # CRUD /patients/{id}/odontograms
└── auth/                    # Modul autentikasi JWT
    ├── __init__.py
    ├── jwt_handler.py        # Generate & verify JWT token
    └── dependencies.py       # Dependency get_current_user
```

## ERD (Entity Relationship Diagram)

```
┌──────────────────────────┐       ┌──────────────────────────────┐
│          users           │       │          patients             │
├──────────────────────────┤       ├──────────────────────────────┤
│ id (UUID, PK)            │       │ id (UUID, PK)                │
│ username (string, unique)│       │ nik (string, unique, 16 dig) │
│ email (string, unique)   │       │ full_name (string)           │
│ hashed_password (string) │       │ date_of_birth (date)         │
│ role (enum: admin/dentist│       │ gender (enum: male/female)   │
│ is_active (boolean)      │       │ phone (string)               │
│ created_at (datetime)    │       │ address (text)               │
└──────────────────────────┘       │ created_at (datetime)        │
                                   │ updated_at (datetime)        │
                                   └──────────┬───────────────────┘
                                              │ 1
                                              │
                                              │ many
                                   ┌──────────┴───────────────────┐
                                   │       odontograms            │
                                   ├──────────────────────────────┤
                                   │ id (UUID, PK)                │
                                   │ patient_id (UUID, FK)        │
                                   │ examination_date (date)      │
                                   │ chief_complaint (text)       │
                                   │ tooth_conditions (JSON)      │
                                   │ dentist_notes (text)         │
                                   │ created_at (datetime)        │
                                   │ updated_at (datetime)        │
                                   └──────────────────────────────┘
```

**Relasi:** Patient (1) → (many) Odontogram — Cascade delete aktif.

## Setup & Instalasi

### 1. Clone Repository
```bash
git clone <repository-url>
cd odontogram_clinic
```

### 2. Buat Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Environment
Buat file `.env` di root proyek:
```
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 5. Jalankan Server
```bash
uvicorn main:app --reload --port 8000
```

### 6. Akses Swagger UI
Buka browser → [http://localhost:8000/docs](http://localhost:8000/docs)

## Daftar Endpoint

### Authentication
| Method | Endpoint          | Deskripsi                    | Auth |
|--------|-------------------|------------------------------|------|
| POST   | `/auth/register`  | Registrasi user baru         | ❌   |
| POST   | `/auth/login`     | Login dan dapatkan JWT token | ❌   |

### Patients
| Method | Endpoint           | Deskripsi                     | Auth |
|--------|--------------------|-------------------------------|------|
| GET    | `/patients`        | Daftar semua pasien           | ✅   |
| POST   | `/patients`        | Tambah pasien baru            | ✅   |
| GET    | `/patients/{id}`   | Detail pasien + odontogram    | ✅   |
| PUT    | `/patients/{id}`   | Update data pasien            | ✅   |
| DELETE | `/patients/{id}`   | Hapus pasien (cascade)        | ✅   |

### Odontograms
| Method | Endpoint                                    | Deskripsi                  | Auth |
|--------|---------------------------------------------|----------------------------|------|
| GET    | `/patients/{patient_id}/odontograms`        | Daftar odontogram pasien   | ✅   |
| POST   | `/patients/{patient_id}/odontograms`        | Tambah catatan odontogram  | ✅   |
| GET    | `/patients/{patient_id}/odontograms/{id}`   | Detail odontogram          | ✅   |
| PUT    | `/patients/{patient_id}/odontograms/{id}`   | Update odontogram          | ✅   |
| DELETE | `/patients/{patient_id}/odontograms/{id}`   | Hapus odontogram           | ✅   |

## Format Response Standar

Semua endpoint mengembalikan response dalam format:

```json
{
  "status": "success",
  "message": "Deskripsi hasil operasi",
  "data": { ... }
}
```

## HTTP Status Code

| Code | Deskripsi                              |
|------|----------------------------------------|
| 200  | OK — GET, PUT berhasil                 |
| 201  | Created — POST berhasil                |
| 400  | Bad Request — Input tidak valid        |
| 401  | Unauthorized — Token tidak ada/expired |
| 403  | Forbidden — Akses ditolak              |
| 404  | Not Found — Data tidak ditemukan       |
| 422  | Unprocessable — Validasi Pydantic gagal|

## Contoh Penggunaan

### Register User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "drjohn", "email": "john@clinic.com", "password": "secret123", "role": "dentist"}'
```

### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "drjohn", "password": "secret123"}'
```

### Tambah Pasien (dengan token)
```bash
curl -X POST http://localhost:8000/patients \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_token>" \
  -d '{"nik": "1234567890123456", "full_name": "John Doe", "date_of_birth": "1990-05-15", "gender": "male", "phone": "081234567890", "address": "Jl. Contoh No. 1"}'
```

### Tambah Odontogram
```bash
curl -X POST http://localhost:8000/patients/<patient_id>/odontograms \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_token>" \
  -d '{"examination_date": "2026-04-20", "chief_complaint": "Sakit gigi belakang kanan", "tooth_conditions": {"18": "caries", "17": "filled", "16": "crown"}, "dentist_notes": "Perlu perawatan lanjutan"}'
```
