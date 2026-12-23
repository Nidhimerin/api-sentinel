# API Sentinel – API Monitoring & Incident Management System

API Sentinel is a real-time API monitoring and incident management system built using Python, FastAPI, React and SQLite.

It monitors API endpoints, checks their availability, records response times, and automatically tracks incidents when an API becomes unavailable and recovers.

## Features

- **API Monitoring:** Continuously monitors registered API endpoints.
- **Availability Detection:** Identifies whether an API is UP or DOWN.
- **Response Time Tracking:** Measures and stores API response times.
- **Incident Management:** Automatically creates incidents when APIs fail and resolves them when they recover.
- **API Management:** Add, activate, deactivate and delete API endpoints.
- **Dashboard:** Displays API statistics, availability status, response times and incident history.
- **Data Storage:** Stores monitoring results and incident records using SQLite.

## Dashboard Preview

### Dashboard Overview
![API Sentinel Dashboard](screenshots/dashboard-overview.png)

### Response Time Trend
![Response Time Trend](screenshots/response-time-trend.png)

## Technologies Used

**Backend**
- Python
- FastAPI
- HTTPX
- SQLite

**Frontend**
- React
- JavaScript
- Vite
- CSS

## Project Structure

```text
api-sentinel/
│
├── backend/
│   ├── monitor.py
│   ├── database.py
│   ├── analytics.py
│   ├── main.py
│   └── monitoring.db
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── index.html
│
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd api-sentinel
```

### 2. Set up the backend

Open a terminal:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install fastapi uvicorn httpx
```

### 3. Start API monitoring

In the backend terminal:

```bash
python monitor.py
```

Choose your preferred monitoring interval when prompted.

### 4. Start the FastAPI server

Open another terminal in the backend folder and activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Run:

```bash
uvicorn main:app --reload --port 8000
```

The backend will be available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 5. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the frontend:

`http://localhost:5173`

## How It Works

1. Users register API endpoints through the dashboard.
2. The monitoring process checks active endpoints at the selected interval.
3. HTTP status codes and response times are recorded in the SQLite database.
4. When an API becomes unavailable, an incident is automatically created.
5. When the API becomes available again, the incident is resolved.
6. The React dashboard displays the monitoring results and incident history.

## Future Improvements

- Email notifications for API failures.
- Improved monitoring analytics.
- Deployment to a cloud platform.

## Author

Developed as a Python-based hobby project to explore API monitoring, backend development, database management and frontend integration.
