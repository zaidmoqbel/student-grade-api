from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from .database import Base, engine
from .routers import get_routes, post_routes, put_routes, delete_routes

app = FastAPI(title="Student Course & Grade Manager API")

Base.metadata.create_all(bind=engine)

static_dir = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def read_root():
    index_path = static_dir / "index.html"
    return FileResponse(index_path)


app.include_router(get_routes.router)
app.include_router(post_routes.router)
app.include_router(put_routes.router)
app.include_router(delete_routes.router)
