from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR, LOG_DIR, RUNS_DIR = ROOT / 'data', ROOT / 'logs', ROOT / 'runs'
DB_PATH = DATA_DIR / 'banking_demo.db'
DATABASE_URL = f'sqlite:///{DB_PATH.as_posix()}'
RATE_LIMIT = 4
