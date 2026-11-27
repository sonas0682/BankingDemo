import shutil, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(root))
from app.config import LOG_DIR, RUNS_DIR
from scripts.init_db import seed
for folder in (LOG_DIR,RUNS_DIR):
    folder.mkdir(exist_ok=True)
    for item in folder.iterdir():
        if item.is_file(): item.unlink()
        # Preserve unexpected nested folders (for example externally created analysis exports).
        # Demo runs are created directly beneath runs/ and can safely be removed.
        elif folder == RUNS_DIR and item.is_dir() and item.name not in {'before_fix', 'after_fix'}:
            shutil.rmtree(item)
seed(); print('Demo reset complete.')
