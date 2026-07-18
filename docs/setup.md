# Setup Guide

This guide details how to install, configure, and launch the AirGuardian AI application.

---

## 1. Backend Setup

### Step 1: Virtual Environment
Navigate to the root directory and create the Python virtual environment:
```bash
python -m venv venv
```

Activate the environment:
- **Windows (PowerShell)**: `.\venv\Scripts\Activate.ps1`
- **Windows (CMD)**: `.\venv\Scripts\activate.bat`
- **Linux/macOS**: `source venv/bin/activate`

### Step 2: Install Dependencies
Install all required Python dependencies:
```bash
pip install -r backend/requirements.txt
```

### Step 3: Environment Configuration
Copy `.env.example` to `backend/.env` and fill in the values:
```bash
cp .env.example backend/.env
```

### Step 4: Run Backend
Start the FastAPI server:
```bash
cd backend
uvicorn main:app --reload
```
The documentation will be available at `http://localhost:8000/docs`.

---

## 2. Frontend Setup

### Step 1: Install Node Dependencies
Navigate to the `frontend/` directory and install dependencies:
```bash
cd frontend
npm install
```

### Step 2: Run Frontend Development Server
Start the Next.js dev server:
```bash
npm run dev
```
Open `http://localhost:3000` in your browser.
