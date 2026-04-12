from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.config import settings
from app.database import engine, Base
from app.routers import auth, scripts, knowledge, templates, settings as settings_router, policy, announcement, livestream

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(os.path.join(UPLOAD_DIR, "avatars"), exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _migrate_database(engine)
    yield


def _migrate_database(engine):
    from sqlalchemy import text, inspect
    with engine.connect() as conn:
        inspector = inspect(conn)
        migrations = {
            "live_rooms": [
                ("is_recording", "INTEGER DEFAULT 0"),
                ("record_file_path", "TEXT"),
                ("last_live_at", "DATETIME"),
                ("live_url", "TEXT")
            ],
            "live_analysis_reports": [
                ("task_id", "INTEGER REFERENCES live_tasks(id)"),
                ("transcript", "TEXT"),
                ("script_analysis", "JSON")
            ]
        }
        for table, columns in migrations.items():
            existing_cols = [c["name"] for c in inspector.get_columns(table)]
            for col_name, col_type in columns:
                if col_name not in existing_cols:
                    try:
                        conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}"))
                        print(f"[MIGRATE] Added {table}.{col_name}")
                    except Exception as e:
                        print(f"[MIGRATE] Skip {table}.{col_name}: {e}")
        conn.commit()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(scripts.router, prefix="/api/scripts", tags=["脚本管理"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["知识库"])
app.include_router(templates.router, prefix="/api/templates", tags=["提示词模板"])
app.include_router(settings_router.router, prefix="/api/settings", tags=["系统设置"])
app.include_router(policy.router, prefix="/api/policy", tags=["政策解读"])
app.include_router(announcement.router, prefix="/api/announcements", tags=["公告与飞书"])
app.include_router(livestream.router, prefix="/api/livestream", tags=["直播复盘"])

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.get("/")
async def root():
    return {"message": "4S店智能口播脚本生成系统 API", "version": settings.APP_VERSION}


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "ai-script-generator"}
