from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from database import engine, Base
from routers.auth import router as auth_router
from routers.patients import router as patients_router
from routers.odontograms import router as odontograms_router


@asynccontextmanager
async def lifespan(application: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Odontogram Clinic API",
    description="Sistem Manajemen Odontogram Klinik Gigi",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status": "error",
            "message": "Validation error",
            "data": exc.errors(),
        },
    )


@app.exception_handler(404)
async def not_found_exception_handler(request: Request, exc):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "status": "error",
            "message": str(exc.detail) if hasattr(exc, "detail") else "Resource not found",
            "data": None,
        },
    )


@app.exception_handler(401)
async def unauthorized_exception_handler(request: Request, exc):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={
            "status": "error",
            "message": str(exc.detail) if hasattr(exc, "detail") else "Unauthorized",
            "data": None,
        },
    )


@app.exception_handler(403)
async def forbidden_exception_handler(request: Request, exc):
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={
            "status": "error",
            "message": str(exc.detail) if hasattr(exc, "detail") else "Forbidden",
            "data": None,
        },
    )


@app.get("/")
def read_root():
    return {
        "status": "success",
        "message": "Welcome to Odontogram Clinic API",
        "data": None,
    }


app.include_router(auth_router)
app.include_router(patients_router)
app.include_router(odontograms_router)
