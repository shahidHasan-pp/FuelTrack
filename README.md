# FuelTrack BD (Windows + WSL Run Guide)

This guide shows exactly what to run and **where to run it**.

## 1. Recommended Setup

- Recommended: run everything from **WSL (Ubuntu)** for fewer Python/OpenCV/Tesseract issues.
- Alternative: run from **Windows PowerShell**.

## 2. Project Location

Current path (Windows):

```powershell
C:\TheCanvas\PurplePatch\fuel-finder-bd\fueltrack-bd
```

Same location from WSL:

```bash
/mnt/c/TheCanvas/PurplePatch/fuel-finder-bd/fueltrack-bd
```

---

## 3. Quick Start (Docker) - Easiest

### Run in: **WSL terminal** (recommended)

```bash
cd /mnt/c/TheCanvas/PurplePatch/fuel-finder-bd/fueltrack-bd
cp .env .env.local
docker compose --env-file .env.local up --build
```

### Run in: **Windows PowerShell**

```powershell
cd C:\TheCanvas\PurplePatch\fuel-finder-bd\fueltrack-bd
docker compose up --build
```

After start:

- Frontend: `http://localhost:3000`
- Backend API docs: `http://localhost:8000/api/docs`
- Nginx entrypoint: `http://localhost`

Stop:

```bash
docker compose down
```

---

## 4. Local Dev Run (without Docker)

## 4A) Backend (FastAPI)

### Option A - WSL (recommended)

Run in: **WSL**

```bash
cd /mnt/c/TheCanvas/PurplePatch/fuel-finder-bd/fueltrack-bd/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Install OS packages (WSL):

```bash
sudo apt update
sudo apt install -y tesseract-ocr libgl1
```

Run API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Option B - Windows PowerShell

Run in: **Windows PowerShell**

```powershell
cd C:\TheCanvas\PurplePatch\fuel-finder-bd\fueltrack-bd\backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Notes:

- Install Tesseract on Windows and add it to PATH for receipt OCR.
- If `cv2` or OCR gives native library issues on Windows, switch to WSL path above.

## 4B) Frontend (Vite + React)

### WSL

Run in: **WSL**

```bash
cd /mnt/c/TheCanvas/PurplePatch/fuel-finder-bd/fueltrack-bd/frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

### Windows PowerShell

Run in: **Windows PowerShell**

```powershell
cd C:\TheCanvas\PurplePatch\fuel-finder-bd\fueltrack-bd\frontend
npm install
npm run dev
```

Frontend URL:

- `http://localhost:5173`

---

## 5. Environment Variables

Backend env file:

```text
fueltrack-bd/backend/.env
```

Minimum keys to set:

- `DATABASE_URL`
- `JWT_SECRET`
- `HMAC_SECRET`
- `GOOGLE_MAPS_API_KEY` (required for real place lookups/map features)
- `UPLOAD_DIR` (default `/app/uploads` in container)

Important:

- In development (`ENVIRONMENT=development`), HMAC header is relaxed for easier local testing.
- In production (`ENVIRONMENT=production`), POST endpoints require `X-Signature` + `X-Timestamp`.

---

## 6. Database & Migrations (Alembic)

Alembic files were not scaffolded yet. Create them first.

Run in: **WSL or Windows (inside `backend`)**

```bash
alembic init alembic
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

Before running the above, ensure:

- PostgreSQL is running.
- `DATABASE_URL` points to your DB.
- `alembic.ini` and `alembic/env.py` are configured to import `app.models.Base`.

---

## 7. Run Tests

Run in: **backend folder** (`WSL` or `Windows`)

```bash
pytest -q
```

---

## 8. Typical Dev Workflow

1. Start PostgreSQL (Docker or local service).
2. Start backend (`uvicorn ...`).
3. Start frontend (`npm run dev`).
4. Open frontend at `http://localhost:5173` and tap **Enter** with:
   - `display name` only
5. Open API docs at `http://localhost:8000/api/docs`.

---

## 9. Troubleshooting

- `docker compose` not found:
  - Install Docker Desktop and enable WSL integration.
- OCR not working:
  - Install `tesseract-ocr` and verify `tesseract --version`.
- Map/Places returning empty:
  - Check `GOOGLE_MAPS_API_KEY` and Places API enablement.
- 401 on POST requests in production:
  - Missing/invalid HMAC signature headers.
