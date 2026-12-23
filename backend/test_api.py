
from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()

api_status = "UP"


@app.get("/status")
def get_status():

    if api_status == "UP":
        return {
            "status": "UP",
            "message": "API is working"
        }

    return JSONResponse(
        status_code=500,
        content={
            "status": "DOWN",
            "message": "API is not working"
        }
    )


@app.get("/make-down")
def make_down():
    global api_status

    api_status = "DOWN"

    return {
        "message": "API is now DOWN"
    }


@app.get("/make-up")
def make_up():
    global api_status

    api_status = "UP"

    return {
        "message": "API is now UP"
    }
