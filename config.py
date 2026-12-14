import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _database_uri():
    url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
    if url:
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix):]
        return url
    if os.environ.get("VERCEL"):
        # Sans base externe, seul /tmp est inscriptible (données non conservées).
        return "sqlite:////tmp/nyama.db"
    return "sqlite:///" + os.path.join(BASE_DIR, "instance", "nyama.db")


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "nyama-cle-de-developpement"
    )

    SQLALCHEMY_DATABASE_URI = _database_uri()

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
