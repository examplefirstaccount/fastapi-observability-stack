import random
import time

from fastapi import FastAPI, Response, status
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field


class MessageResponse(BaseModel):
    message: str = Field(..., example="Hello World")


class HealthResponse(BaseModel):
    status: str = Field(..., example="ok")


class SlowResponse(BaseModel):
    message: str = Field(..., example="Slow request")
    slept_seconds: float = Field(..., example=0.523)


class ErrorResponse(BaseModel):
    message: str = Field(..., example="Something went wrong")


app = FastAPI(
    title="Golden Signals App",
    description="""
A test application to demonstrate SRE Observability:
- **Latency**: Random delays
- **Errors**: Forced 500 responses
- **Traffic**: Request counting
- **Saturation**: Resource monitoring
""",
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None,
)

instrumentator = Instrumentator(
    should_group_status_codes=False,
    should_ignore_untemplated=True,
    should_instrument_requests_inprogress=True,
    excluded_handlers=["/metrics", "/healthz", "/docs", "/openapi.json"],
    env_var_name="ENABLE_METRICS",
    inprogress_name="inprogress",
    inprogress_labels=True,
)

instrumentator.instrument(app).expose(app, tags=["Observability"])


@app.get(
    "/",
    tags=["Operational"],
    summary="Root Endpoint",
    description="Standard successful response. Use this to generate normal traffic.",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK
)
def read_root():
    return {"message": "Hello World"}


@app.get(
    "/healthz",
    tags=["Operational"],
    summary="Health Check",
    description="Used by Docker/K8s to verify the service is alive.",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK
)
def health_check():
    return {"status": "ok"}


@app.get(
    "/slow",
    tags=["Debug"],
    summary="Simulate Latency",
    description="Sleeps for a random interval between 0.1s and 1.0s to spike Latency metrics.",
    response_model=SlowResponse,
    status_code=status.HTTP_200_OK
)
def read_slow():
    duration = random.uniform(0.1, 1.0)
    time.sleep(duration)
    return {"message": "Slow request", "slept_seconds": duration}


@app.get(
    "/error",
    tags=["Debug"],
    summary="Simulate Errors",
    description="Forces a 500 Internal Server Error to trigger Error Rate metrics.",
    response_model=ErrorResponse,
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    response_description="Internal Server Error generated successfully"
)
def read_error(response: Response):
    response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    return {"message": "Something went wrong"}
