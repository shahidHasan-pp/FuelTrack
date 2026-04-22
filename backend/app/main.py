from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.routers import ads, auth, pumps, queue, rationing, reports

app = FastAPI(
    title="FuelTrack BD API",
    version="1.0.0",
    docs_url="/api/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(pumps.router, prefix="/api/v1/pumps", tags=["pumps"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["reports"])
app.include_router(ads.router, prefix="/api/v1/ads", tags=["ads"])
app.include_router(rationing.router, prefix="/api/v1/rationing", tags=["rationing"])
app.include_router(queue.router, prefix="/api/v1/queue", tags=["queue"])


@app.get("/api/v1/health")
async def health() -> dict:
    return {"success": True, "data": {"status": "ok"}, "message": "FuelTrack BD API healthy"}


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "data": None, "message": str(exc.detail)},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"success": False, "data": exc.errors(), "message": "Validation error"},
    )
