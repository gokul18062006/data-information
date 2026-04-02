from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import ensure_indexes
from app.routes import admin, auth, payment


app = FastAPI(title="Secure Payment Gateway", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    ensure_indexes()


@app.get("/")
def health():
    return {"message": "Secure payment gateway API running"}


app.include_router(auth.router)
app.include_router(payment.router)
app.include_router(admin.router)
