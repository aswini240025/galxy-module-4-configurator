# GALXY

An advanced interactive product preview customization experience for the GALXY website. Users can customize, rotate, float, and glow custom decorative items with real-time price calculations and admin panel price management.

---

## Directory Structure

```text
GALXY/
├── backend/
│   ├── app.py             # Flask API Server
│   ├── db.py              # MongoDB + Local JSON Fallback database client
│   ├── test_api.py        # Automated backend test suite
│   ├── db_fallback.json   # Local file database (generated automatically)
│   └── venv/              # Python Virtual Environment
├── frontend/
│   ├── app/
│   │   ├── globals.css    # Custom dark-neon Vanilla CSS styling
│   │   ├── layout.js      # Layout and SEO metadata setup
│   │   └── page.js        # React Client Component for customization & admin dashboard
│   ├── package.json       # Frontend project scripts and dependencies
│   └── public/            # Public asset assets
└── README.md              # Project documentation
```

---

## Prerequisites

Node.js (LTS) and Python 3.12 have been successfully installed and verified on this system.

---

## Quickstart Guide

To run the full stack locally, start both the backend and frontend dev servers.

### 1. Launch the Flask Backend

Open a PowerShell terminal and run:
```powershell
# Navigate to the backend directory
cd backend

# Start the Flask API server using the virtual environment python
.\venv\Scripts\python.exe app.py
```
*The Flask server runs at [http://localhost:5000](http://localhost:5000). If MongoDB is not running locally, it automatically falls back to storing data inside `db_fallback.json`.*

### 2. Launch the Next.js Frontend

Open a new PowerShell terminal and run:
```powershell
# Navigate to the frontend directory
cd frontend

# Prepend Node.js to path for the terminal session
$env:Path = "C:\Users\acer\AppData\Local\Microsoft\WinGet\Packages\OpenJS.NodeJS.LTS_Microsoft.Winget.Source_8wekyb3d8bbwe\node-v24.18.0-win-x64;" + $env:Path

# Start Next.js in development mode
npm run dev
```
*The Next.js interactive interface runs at [http://localhost:3000](http://localhost:3000).*

---

## Running Automated Tests

To run the backend pricing and CRUD validation tests, execute:
```powershell
cd backend
.\venv\Scripts\python.exe test_api.py
```
