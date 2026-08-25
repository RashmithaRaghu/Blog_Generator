from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from features.agents.seo.blog_generator import router as blog_generator_router

app = FastAPI(title="Blog Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(blog_generator_router)


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok"}
