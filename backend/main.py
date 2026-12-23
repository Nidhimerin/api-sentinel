
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from pydantic import BaseModel, HttpUrl

from database import (
    add_monitored_api,
    get_monitored_apis,
    update_api_status,
    delete_monitored_api
)

from analytics import get_api_statistics


app = FastAPI(
    title="API Sentinel",
    description="API Monitoring and Incident Management System",
    version="1.0"
)


# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request models

class APIRequest(BaseModel):
    url: HttpUrl


class APIStatusRequest(BaseModel):
    url: HttpUrl
    is_active: bool


# Home endpoint

@app.get("/")
def home():
    return {
        "message": "Welcome to API Sentinel",
        "status": "Backend is running"
    }


# Health check endpoint for API monitoring

@app.get("/status")
def check_backend_status():
    return {
        "status": "UP",
        "message": "API Sentinel backend is healthy"
    }


# Get all registered APIs

@app.get("/apis")
def get_apis():

    connection = sqlite3.connect("monitoring.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, url, is_active
        FROM monitored_apis
        ORDER BY id
    """)

    results = cursor.fetchall()
    connection.close()

    return {
        "total_apis": len(results),
        "apis": [
            {
                "id": row[0],
                "url": row[1],
                "is_active": bool(row[2])
            }
            for row in results
        ]
    }


# Get monitoring history

@app.get("/results")
def get_results(limit: int = 50):

    connection = sqlite3.connect("monitoring.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM monitoring_results
        ORDER BY checked_at DESC
        LIMIT ?
    """, (limit,))

    results = cursor.fetchall()
    connection.close()

    return {
        "total_results": len(results),
        "results": results
    }


# Get all incidents

@app.get("/incidents")
def get_incidents():

    connection = sqlite3.connect("monitoring.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM incidents
        ORDER BY started_at DESC
    """)

    incidents = cursor.fetchall()
    connection.close()

    return {
        "total_incidents": len(incidents),
        "incidents": incidents
    }


# Get statistics for all monitored APIs

@app.get("/statistics")
def get_statistics():

    connection = sqlite3.connect("monitoring.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT url
        FROM monitoring_results
    """)

    urls = cursor.fetchall()
    connection.close()

    statistics = []

    for row in urls:
        result = get_api_statistics(row[0])
        statistics.append(result)

    return {
        "total_apis": len(statistics),
        "statistics": statistics
    }


# Add a new API to monitor

@app.post("/apis")
def add_api(api: APIRequest):

    url = str(api.url)

    added = add_monitored_api(url)

    if not added:
        return {
            "message": "API already exists",
            "url": url
        }

    return {
        "message": "API added successfully",
        "url": url
    }


# Get registered active APIs

@app.get("/monitored-apis")
def get_registered_apis():

    apis = get_monitored_apis()

    return {
        "total_apis": len(apis),
        "apis": apis
    }


# Activate or deactivate an API

@app.patch("/apis/status")
def change_api_status(api: APIStatusRequest):

    url = str(api.url)

    connection = sqlite3.connect("monitoring.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM monitored_apis
        WHERE url = ?
    """, (url,))

    result = cursor.fetchone()
    connection.close()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    api_id = result[0]

    updated = update_api_status(
        api_id,
        api.is_active
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    return {
        "message": "API status updated successfully",
        "url": url,
        "is_active": api.is_active
    }


# Remove an API from monitoring

@app.delete("/apis")
def remove_api(url: str):

    connection = sqlite3.connect("monitoring.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM monitored_apis
        WHERE url = ?
    """, (url,))

    result = cursor.fetchone()
    connection.close()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    api_id = result[0]

    deleted = delete_monitored_api(api_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    return {
        "message": "API removed from monitoring",
        "url": url
    }
