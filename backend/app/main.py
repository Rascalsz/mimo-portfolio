from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

app = FastAPI(
    title="mimo-portfolio",
    description="AI-Powered Cross-Chain Portfolio Optimizer & Auto-Rebalancer powered by Xiaomi MiMo v2.5 Pro",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
async def root():
    return {
        "name": "mimo-portfolio",
        "version": "1.0.0",
        "description": "AI-Powered Cross-Chain Portfolio Optimizer & Auto-Rebalancer",
        "model": "mimo-v2.5-pro",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
