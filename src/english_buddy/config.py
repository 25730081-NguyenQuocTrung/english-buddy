import os
from pathlib import Path

from platformdirs import user_data_dir

APP_NAME = "EnglishStudy"


def database_path() -> Path:
    override = os.environ.get("ENGLISH_STUDY_DB")
    if override:
        path = Path(override).expanduser()
    else:
        path = Path(user_data_dir(APP_NAME, appauthor=False)) / "english_study.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def default_database_uri() -> str:
    return f"sqlite:///{database_path().as_posix()}"
