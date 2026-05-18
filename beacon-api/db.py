from sqlalchemy import create_engine, text
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./shifa.db")
engine = create_engine(DATABASE_URL)

def query_variants(ref_name: str, start: int, end: int, ref_bases: str = None, alt_bases: str = None):
    with engine.connect() as conn:
        sql = text("""
            SELECT COUNT(*) FROM variants
            WHERE reference_name = :ref
            AND start_pos >= :start
            AND end_pos <= :end
        """)
        result = conn.execute(sql, {"ref": ref_name, "start": start, "end": end})
        return result.scalar() > 0, result.scalar()
