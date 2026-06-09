"""Build the analytics warehouse from course datasets."""
import shutil
import sqlite3
import sys
from pathlib import Path

DEMO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DEMO_ROOT))

from config import REPO_DATA, STATIC_DIR, WAREHOUSE_DB, WAREHOUSE_DIR  # noqa: E402

ETL_DIR = Path(__file__).resolve().parent


def init_schema(conn: sqlite3.Connection):
    schema_path = DEMO_ROOT / "db" / "schema.sql"
    conn.executescript(schema_path.read_text(encoding="utf-8"))


def copy_plotly_js():
    try:
        import plotly

        src = Path(plotly.__file__).parent / "package_data" / "plotly.min.js"
        if not src.exists():
            src = Path(plotly.__file__).parent / "labextension" / "static" / "plotly.min.js"
        dst = STATIC_DIR / "js" / "plotly.min.js"
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.exists():
            shutil.copy2(src, dst)
            print(f"Copied plotly.min.js -> {dst}")
        else:
            print("Warning: plotly.min.js not found in package; charts need manual copy.")
    except ImportError:
        print("Warning: plotly not installed; run pip install -r requirements.txt")


def copy_mermaid_js():
    dst = STATIC_DIR / "js" / "mermaid.min.js"
    if dst.exists():
        print(f"mermaid.min.js already present -> {dst}")
        return
    try:
        import urllib.request

        url = "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"
        dst.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, dst)
        print(f"Downloaded mermaid.min.js -> {dst}")
    except Exception as exc:
        print(f"Warning: could not fetch mermaid.min.js ({exc}); ERD tab needs manual copy.")


def run_module(name: str, conn: sqlite3.Connection):
    mod_path = ETL_DIR / f"{name}.py"
    if not mod_path.exists():
        return
    import importlib.util

    spec = importlib.util.spec_from_file_location(name, mod_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.run(conn)
    print(f"  OK {name}")


def main():
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    if WAREHOUSE_DB.exists():
        WAREHOUSE_DB.unlink()

    conn = sqlite3.connect(WAREHOUSE_DB)
    try:
        print("Initializing schema...")
        init_schema(conn)
        conn.commit()

        for script in [
            "01_talent_market",
            "02_bike_share",
            "03_insurance",
            "04_labor_market",
            "05_housing",
        ]:
            print(f"Running {script}...")
            run_module(script, conn)

        conn.commit()
        print(f"\nWarehouse ready: {WAREHOUSE_DB}")
    finally:
        conn.close()

    copy_plotly_js()
    copy_mermaid_js()
    print("\nDone. Start app: python app.py")


if __name__ == "__main__":
    main()
