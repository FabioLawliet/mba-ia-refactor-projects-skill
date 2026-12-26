import os


def _flag(name, default):
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes")


def load_settings():
    return {
        "SECRET_KEY": os.environ.get("SECRET_KEY"),
        "ADMIN_TOKEN": os.environ.get("ADMIN_TOKEN"),
        "DATABASE_PATH": os.environ.get("DATABASE_PATH", "loja.db"),
        "SEED_DATABASE": _flag("SEED_DATABASE", "true"),
        "HOST": os.environ.get("HOST", "127.0.0.1"),
        "PORT": int(os.environ.get("PORT", "5000")),
        "DEBUG": _flag("DEBUG", "false"),
        "CORS_ORIGINS": [origin.strip() for origin in os.environ.get("CORS_ORIGINS", "*").split(",")],
    }
