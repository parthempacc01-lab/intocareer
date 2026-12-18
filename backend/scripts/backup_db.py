"""Database backup utility for SQLite and PostgreSQL."""
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def backup_database(output_dir: str = "backups") -> Path:
    db_url = os.getenv("DATABASE_URL", "sqlite:///./intocareer.db")
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    if db_url.startswith("sqlite:///"):
        src = Path(db_url.replace("sqlite:///", "", 1))
        if not src.exists():
            raise FileNotFoundError(f"SQLite database not found: {src}")
        dest = out_path / f"applyos_backup_{stamp}.db"
        shutil.copy2(src, dest)
        return dest

    dest = out_path / f"applyos_backup_{stamp}.sql"
    subprocess.run(["pg_dump", db_url, "-f", str(dest)], check=True)
    return dest


if __name__ == "__main__":
    backup_file = backup_database()
    print(f"Backup created: {backup_file}")
