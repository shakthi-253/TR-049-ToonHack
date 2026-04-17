from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.advisory import router as advisory_router

app = FastAPI(title="Hyperlocal Air Quality Health Risk Translator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(advisory_router)

@app.get("/")
def root():
    return {"message": "API is running"}