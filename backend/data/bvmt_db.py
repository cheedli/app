"""
BVMT market data SQLite database.
Stores raw histo_cotation CSV data for use by the XGBoost forecast models.
"""

import sqlite3
from pathlib import Path
from typing import Optional
import pandas as pd
import glob


# Default DB path: project data/ directory
def _default_db_path() -> Path:
    return Path(__file__).resolve().parent.parent.parent / "data" / "bvmt_market.db"


def get_connection(db_path: Optional[Path] = None):
    """Return a connection to the BVMT market DB."""
    path = db_path or _default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(path))


def init_schema(conn: sqlite3.Connection) -> None:
    """Create the market_data table if it does not exist (raw CSV columns)."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS market_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            SEANCE TEXT,
            VALEUR TEXT,
            CODE TEXT,
            OUVERTURE REAL,
            CLOTURE REAL,
            PLUS_BAS REAL,
            PLUS_HAUT REAL,
            QUANTITE_NEGOCIEE REAL,
            NB_TRANSACTION REAL,
            CAPITAUX REAL,
            GROUPE TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_market_data_valeur ON market_data(VALEUR)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_market_data_seance ON market_data(SEANCE)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_market_data_valeur_seance ON market_data(VALEUR, SEANCE)")
    conn.commit()


def load_csv_into_db(data_dir: Path, db_path: Optional[Path] = None, replace: bool = True) -> int:
    """
    Load all histo_cotation_*.csv files from data_dir into the SQLite DB.
    Returns number of rows inserted.
    """
    conn = get_connection(db_path)
    init_schema(conn)

    if replace:
        conn.execute("DELETE FROM market_data")
        conn.commit()

    csv_files = sorted(glob.glob(str(data_dir / "histo_cotation_*.csv")))
    total = 0

    for filepath in csv_files:
        try:
            df = pd.read_csv(filepath, sep=";", encoding="latin-1")
            df.columns = df.columns.str.strip()
            # Normalize column names to match schema (keep raw-style)
            col_map = {
                "SEANCE": "SEANCE", "VALEUR": "VALEUR", "CODE": "CODE",
                "OUVERTURE": "OUVERTURE", "CLOTURE": "CLOTURE",
                "PLUS_BAS": "PLUS_BAS", "PLUS_HAUT": "PLUS_HAUT",
                "QUANTITE_NEGOCIEE": "QUANTITE_NEGOCIEE", "NB_TRANSACTION": "NB_TRANSACTION",
                "CAPITAUX": "CAPITAUX", "GROUPE": "GROUPE",
            }
            available = [c for c in col_map if c in df.columns]
            if not available:
                continue
            sub = df[available].copy()
            sub = sub.rename(columns=lambda c: c.strip())
            for _, row in sub.iterrows():
                try:
                    conn.execute(
                        """INSERT INTO market_data (SEANCE, VALEUR, CODE, OUVERTURE, CLOTURE,
                           PLUS_BAS, PLUS_HAUT, QUANTITE_NEGOCIEE, NB_TRANSACTION, CAPITAUX, GROUPE)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (
                            str(row.get("SEANCE", "")).strip() if pd.notna(row.get("SEANCE")) else "",
                            str(row.get("VALEUR", "")).strip() if pd.notna(row.get("VALEUR")) else "",
                            str(row.get("CODE", "")).strip() if pd.notna(row.get("CODE")) else "",
                            _to_float(row.get("OUVERTURE")),
                            _to_float(row.get("CLOTURE")),
                            _to_float(row.get("PLUS_BAS")),
                            _to_float(row.get("PLUS_HAUT")),
                            _to_float(row.get("QUANTITE_NEGOCIEE")),
                            _to_float(row.get("NB_TRANSACTION")),
                            _to_float(row.get("CAPITAUX")),
                            str(row.get("GROUPE", "")).strip() if pd.notna(row.get("GROUPE")) else "",
                        ),
                    )
                    total += 1
                except Exception:
                    continue
            conn.commit()
        except Exception as e:
            print(f"Error loading {filepath}: {e}")
            continue

    conn.close()
    return total


def _to_float(x) -> float:
    if pd.isna(x):
        return 0.0
    try:
        s = str(x).strip().replace(",", ".")
        return float(s)
    except (ValueError, TypeError):
        return 0.0


def get_raw_dataframe_for_ticker(
    ticker: str,
    limit: int = 500,
    db_path: Optional[Path] = None,
) -> pd.DataFrame:
    """
    Return raw market DataFrame for one ticker (VALEUR = ticker name), sorted by SEANCE ascending.
    Used as input for predict_stock() / engineer_features().
    """
    conn = get_connection(db_path)
    q = """
        SELECT SEANCE, VALEUR, CODE, OUVERTURE, CLOTURE, PLUS_BAS, PLUS_HAUT,
               QUANTITE_NEGOCIEE, NB_TRANSACTION, CAPITAUX, GROUPE
        FROM market_data
        WHERE TRIM(VALEUR) = ?
        ORDER BY SEANCE ASC
        LIMIT ?
    """
    df = pd.read_sql_query(q, conn, params=(ticker.strip(), limit))
    conn.close()
    return df
