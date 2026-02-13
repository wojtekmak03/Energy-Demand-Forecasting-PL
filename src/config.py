from pathlib import Path
import os


SRC_DIR = Path(__file__).resolve().parent


ROOT_DIR = SRC_DIR.parent


DATA_DIR = ROOT_DIR / "data"
LOAD_DATA_DIR = DATA_DIR / "load"
WEATHER_DATA_DIR = DATA_DIR / "weather"

MODELS_DIR = ROOT_DIR / "models_saved"
ENV_FILE_PATH = ROOT_DIR / ".env"


MODELS_DIR.mkdir(parents=True, exist_ok=True)