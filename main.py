from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Spotlight API")

# React(Next.js) dev server origin. FastAPI does not serve any business
# endpoints yet -- this app only exists so the frontend can verify CORS
# wiring against a real backend process.
origins = [
    "http://localhost:8087",
    "http://127.0.0.1:8087",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "spotlight-api"}
