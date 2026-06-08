from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, String, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional, Annotated
import sqlite3
import re
import os
import json

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///../kent_repertory.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Models
class Medicine(Base):
    __tablename__ = "medicines"
    mcode = Column(Integer, primary_key=True, index=True)
    abbreviation = Column(String)
    full_name = Column(String)

class Symptom(Base):
    __tablename__ = "symptoms_excel"
    __table_args__ = {'extend_existing': True}
    srno = Column(Integer, primary_key=True)
    SORDER = Column(Integer)
    RCO = Column(Integer, index=True)
    CHPTNO = Column(Integer)
    WIL = Column(String)
    SYP = Column(String)
    SYMPTOM = Column(String)
    SY = Column(String)
    RUP = Column(String)
    RUBRIC = Column(String)
    PG = Column(String)
    PAR = Column(String)
    PAP = Column(String)
    PAG = Column(String)
    P = Column(String)
    MEM = Column(String)
    mark_qrcode = Column(Integer)
    LTSYP = Column(String)
    LTSY = Column(String)
    LTP = Column(String)
    IU = Column(String)
    EMO = Column(String)
    DRE = Column(String)
    COM = Column(String)
    CHAPTER = Column(String, index=True)
    KP = Column(String)
    miasms = Column(String)
    analysis = Column(String)
    cha_sym = Column(String)
    chapcode = Column(String)
    qr_image = Column(String)

class Medlist(Base):
    __tablename__ = "medlist"
    id = Column(Integer, primary_key=True, index=True)
    rco = Column(Integer, index=True)
    mcode = Column(Integer, index=True)
    grade = Column(Integer)
    medicine_abbrev = Column(String)

# Pydantic Models
class MedicineResponse(BaseModel):
    mcode: int
    abbreviation: str
    full_name: str

class SymptomResponse(BaseModel):
    urlCalc_Copy: str
    urlCalc: str
    symptoms_id: int
    srno: int
    SORDER: int
    size: int
    select: int
    RCO_x: int
    RCO_oldcode: int
    RCO: int
    CHPTNO: int
    Glob_symptom: str
    Glob_rubric: str
    Glob_rco: int
    Glob_chapter: str
    WIL: str
    type: str
    textString: int
    SYP: str
    SYMPTOM: str
    SY: str
    RUP: str
    RUBRIC: str
    quality: str
    PG: str
    PAR: str
    PAP: str
    PAG: str
    P: str
    MEM: str
    mark_qrcode: int
    LTSYP: str
    LTSY: str
    LTP: str
    IU: str
    EMO: str
    DRE: str
    COM: str
    CHAPTER: str
    medicines: List[str]

class BookEntry(BaseModel):
    line: str

# FastAPI app
app = FastAPI(title="Kent Repertory API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Type alias for dependency
DatabaseSession = Annotated[Session, Depends(get_db)]

# API Endpoints
@app.get("/api/chapters", response_model=List[str])
def get_chapters(db: DatabaseSession):
    """Get all chapters"""
    chapters = db.query(Symptom.CHAPTER).distinct().filter(Symptom.CHAPTER != "").all()
    return [c[0] for c in sorted(chapters)]

@app.get("/api/symptoms/{chapter}", response_model=List[SymptomResponse])
def get_symptoms_by_chapter(chapter: str, db: DatabaseSession):
    """Get all symptoms for a specific chapter"""
    symptoms = db.query(Symptom).filter(Symptom.CHAPTER == chapter).all()
    
    # Batch-fetch all medicines for all RCOs in this chapter (avoid N+1)
    # Note: Symptom.RCO is stored as TEXT, Medlist.rco as INTEGER - normalize via int()
    def _to_int(v):
        try:
            return int(v)
        except (TypeError, ValueError):
            return None
    
    rcos = [_to_int(s.RCO) for s in symptoms]
    rcos = [r for r in rcos if r is not None]
    medlist_map: dict = {}
    if rcos:
        all_meds = db.query(Medlist).filter(Medlist.rco.in_(rcos)).all()
        for m in all_meds:
            medlist_map.setdefault(m.rco, []).append(m.medicine_abbrev)
    
    result = []
    for symptom in symptoms:
        medicines = medlist_map.get(_to_int(symptom.RCO), [])
        
        result.append(SymptomResponse(
            urlCalc_Copy=symptom.urlCalc_Copy,
            urlCalc=symptom.urlCalc,
            symptoms_id=symptom.symptoms_id,
            srno=symptom.srno,
            SORDER=symptom.SORDER,
            size=symptom.size,
            select=symptom.select,
            RCO_x=symptom.RCO_x,
            RCO_oldcode=symptom.RCO_oldcode,
            RCO=symptom.RCO,
            CHPTNO=symptom.CHPTNO,
            Glob_symptom=symptom.Glob_symptom,
            Glob_rubric=symptom.Glob_rubric,
            Glob_rco=symptom.Glob_rco,
            Glob_chapter=symptom.Glob_chapter,
            WIL=symptom.WIL,
            type=symptom.type,
            textString=symptom.textString,
            SYP=symptom.SYP,
            SYMPTOM=symptom.SYMPTOM,
            SY=symptom.SY,
            RUP=symptom.RUP,
            RUBRIC=symptom.RUBRIC,
            quality=symptom.quality,
            PG=symptom.PG,
            PAR=symptom.PAR,
            PAP=symptom.PAP,
            PAG=symptom.PAG,
            P=symptom.P,
            MEM=symptom.MEM,
            mark_qrcode=symptom.mark_qrcode,
            LTSYP=symptom.LTSYP,
            LTSY=symptom.LTSY,
            LTP=symptom.LTP,
            IU=symptom.IU,
            EMO=symptom.EMO,
            DRE=symptom.DRE,
            COM=symptom.COM,
            CHAPTER=symptom.CHAPTER,
            medicines=medicines
        ))
    
    return result

@app.get("/api/symptom/{rco}", response_model=SymptomResponse)
def get_symptom_by_rco(rco: int, db: DatabaseSession):
    """Get a specific symptom by RCO"""
    symptom = db.query(Symptom).filter(Symptom.RCO == rco).first()
    if not symptom:
        raise HTTPException(status_code=404, detail="Symptom not found")
    
    # Get medicines for this symptom
    medlist = db.query(Medlist).filter(Medlist.rco == rco).all()
    medicines = [m.medicine_abbrev for m in medlist]
    
    return SymptomResponse(
        urlCalc_Copy=symptom.urlCalc_Copy,
        urlCalc=symptom.urlCalc,
        symptoms_id=symptom.symptoms_id,
        srno=symptom.srno,
        SORDER=symptom.SORDER,
        size=symptom.size,
        select=symptom.select,
        RCO_x=symptom.RCO_x,
        RCO_oldcode=symptom.RCO_oldcode,
        RCO=symptom.RCO,
        CHPTNO=symptom.CHPTNO,
        Glob_symptom=symptom.Glob_symptom,
        Glob_rubric=symptom.Glob_rubric,
        Glob_rco=symptom.Glob_rco,
        Glob_chapter=symptom.Glob_chapter,
        WIL=symptom.WIL,
        type=symptom.type,
        textString=symptom.textString,
        SYP=symptom.SYP,
        SYMPTOM=symptom.SYMPTOM,
        SY=symptom.SY,
        RUP=symptom.RUP,
        RUBRIC=symptom.RUBRIC,
        quality=symptom.quality,
        PG=symptom.PG,
        PAR=symptom.PAR,
        PAP=symptom.PAP,
        PAG=symptom.PAG,
        P=symptom.P,
        MEM=symptom.MEM,
        mark_qrcode=symptom.mark_qrcode,
        LTSYP=symptom.LTSYP,
        LTSY=symptom.LTSY,
        LTP=symptom.LTP,
        IU=symptom.IU,
        EMO=symptom.EMO,
        DRE=symptom.DRE,
        COM=symptom.COM,
        CHAPTER=symptom.CHAPTER,
        medicines=medicines
    )

@app.get("/api/book/{chapter}")
def get_book_format(chapter: str, db: DatabaseSession, offset: int = 0, limit: int = 100):
    """Get book format output for a specific chapter with grade information
    
    Returns all columns from symptoms_excel so frontend can render any selected field.
    Supports pagination with offset/limit for lazy loading.
    """
    symptoms = db.query(Symptom).filter(Symptom.CHAPTER == chapter).order_by(Symptom.srno).offset(offset).limit(limit).all()
    
    # Batch-fetch all medicines for all RCOs in this chapter (avoid N+1)
    # Note: Symptom.RCO is stored as TEXT, Medlist.rco as INTEGER - normalize via int()
    def _to_int(v):
        try:
            return int(v)
        except (TypeError, ValueError):
            return None
    
    rcos = [_to_int(s.RCO) for s in symptoms]
    rcos = [r for r in rcos if r is not None]
    medlist_map: dict = {}
    if rcos:
        all_meds = db.query(Medlist).filter(Medlist.rco.in_(rcos)).all()
        for m in all_meds:
            medlist_map.setdefault(m.rco, []).append({
                'abbrev': m.medicine_abbrev,
                'grade': m.grade
            })
    
    result = []
    for symptom in symptoms:
        medicines_with_grades = medlist_map.get(_to_int(symptom.RCO), [])
        
        # Read KP from dedicated column; fall back to regex-extract for safety
        rubric_text = symptom.RUBRIC or ''
        kp_code = (symptom.KP or '').strip()
        if not kp_code:
            m = re.search(r'KP-\d+', rubric_text)
            kp_code = m.group(0) if m else ''
        rubric_clean = re.sub(r'\s*:\s*KP-\d+', '', rubric_text)
        
        # Return all column data so frontend can render any selected field
        result.append({
            'type': 'rubric',
            'data': {
                'CHAPTER': symptom.CHAPTER,
                'RUBRIC': rubric_clean,
                'KP': kp_code,
                'RCO': symptom.RCO,
                'SYMPTOM': symptom.SYMPTOM,
                'SYP': symptom.SYP,
                'SY': symptom.SY,
                'P': symptom.P,
                'PG': symptom.PG,
                'PAR': symptom.PAR,
                'PAP': symptom.PAP,
                'PAG': symptom.PAG,
                'MEM': symptom.MEM,
                'LTSYP': symptom.LTSYP,
                'LTSY': symptom.LTSY,
                'LTP': symptom.LTP,
                'IU': symptom.IU,
                'EMO': symptom.EMO,
                'DRE': symptom.DRE,
                'COM': symptom.COM,
                'WIL': symptom.WIL,
                'srno': symptom.srno,
                'SORDER': symptom.SORDER,
                'CHPTNO': symptom.CHPTNO,
                'mark_qrcode': symptom.mark_qrcode,
                'miasms': symptom.miasms,
                'analysis': symptom.analysis,
                'cha_sym': symptom.cha_sym,
                'chapcode': symptom.chapcode,
                'qr_image': symptom.qr_image,
            }
        })
        
        if medicines_with_grades:
            result.append({
                'type': 'medicines',
                'medicines': medicines_with_grades
            })
    
    return result

@app.get("/api/search")
def search_symptoms(q: str, db: DatabaseSession):
    """Search symptoms by rubric or symptom name"""
    symptoms = db.query(Symptom).filter(
        (Symptom.RUBRIC.ilike(f'%{q}%')) | 
        (Symptom.SYMPTOM.ilike(f'%{q}%'))
    ).limit(50).all()
    
    # Batch-fetch medicines for matched RCOs (avoid N+1)
    # Note: Symptom.RCO is stored as TEXT, Medlist.rco as INTEGER - normalize via int()
    def _to_int(v):
        try:
            return int(v)
        except (TypeError, ValueError):
            return None
    
    rcos = [_to_int(s.RCO) for s in symptoms]
    rcos = [r for r in rcos if r is not None]
    medlist_map: dict = {}
    if rcos:
        all_meds = db.query(Medlist).filter(Medlist.rco.in_(rcos)).all()
        for m in all_meds:
            medlist_map.setdefault(m.rco, []).append(m.medicine_abbrev)
    
    result = []
    for symptom in symptoms:
        result.append({
            "rco": symptom.RCO,
            "chapter": symptom.CHAPTER,
            "rubric": symptom.RUBRIC,
            "symptom_name": symptom.SYMPTOM,
            "medicines": medlist_map.get(_to_int(symptom.RCO), [])
        })
    
    return result

@app.get("/api/stats")
def get_stats(db: DatabaseSession):
    """Get database statistics"""
    total_symptoms = db.query(Symptom).count()
    total_medicines = db.query(Medicine).count()
    total_medlist = db.query(Medlist).count()
    total_chapters = db.query(Symptom.CHAPTER).distinct().count()
    
    return {
        "total_symptoms": total_symptoms,
        "total_medicines": total_medicines,
        "total_medlist": total_medlist,
        "total_chapters": total_chapters
    }

@app.get("/api/health")
def health_check():
    """Simple health check for connection testing"""
    return {"status": "ok"}

# ---------- Database viewer endpoints (T5 Database tab) ----------
def _db_path() -> str:
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "kent_repertory.db")

@app.get("/api/database/stats")
def database_stats():
    """Get aggregate database statistics for the T5 viewer"""
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        def safe_count(table: str) -> int:
            try:
                cursor.execute(f'SELECT COUNT(*) FROM "{table}"')
                return int(cursor.fetchone()[0])
            except Exception:
                return 0
        
        total_symptoms = safe_count('symptoms_excel') or safe_count('symptoms')
        total_medicines = safe_count('medicines')
        total_medlist = safe_count('medlist')
        try:
            cursor.execute(
                'SELECT COUNT(DISTINCT CHAPTER) FROM symptoms_excel WHERE CHAPTER IS NOT NULL AND CHAPTER != ""'
            )
            total_chapters = int(cursor.fetchone()[0])
        except Exception:
            total_chapters = 0
        
        return {
            "total_symptoms": total_symptoms,
            "total_medicines": total_medicines,
            "total_medlist": total_medlist,
            "total_chapters": total_chapters,
        }
    finally:
        conn.close()

@app.get("/api/database/tables")
def database_tables():
    """List all user tables in the database"""
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall() if row[0] != 'sqlite_sequence']
        return tables
    finally:
        conn.close()

# Per-table search column mapping (which columns to LIKE-match against `search`)
_TABLE_SEARCH_COLUMNS = {
    "symptoms_excel": ["SYMPTOM", "RUBRIC", "CHAPTER"],
    "symptoms": ["SYMPTOM", "RUBRIC", "CHAPTER"],
}

@app.get("/api/database/table/{table_name}")
def database_table(
    table_name: str,
    limit: int = 10,
    offset: int = 0,
    search: str = "",
):
    """Return columns and a page of rows for a given table (read-only).
    
    - limit: max rows to return (capped at 5000 to protect the browser)
    - offset: pagination offset (0-based)
    - search: optional LIKE-substring; matched against SYMPTOM/RUBRIC/CHAPTER.
    """
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        valid_tables = {row[0] for row in cursor.fetchall()}
        if table_name not in valid_tables:
            raise HTTPException(status_code=404, detail="Table not found")
        
        cursor.execute(f'PRAGMA table_info("{table_name}")')
        all_columns = [col[1] for col in cursor.fetchall()]
        
        # Custom column order for symptoms_excel table
        if table_name == "symptoms_excel":
            custom_order = [
                "srno", "SORDER", "RCO", "CHPTNO", "comma_depth",
                "CHAPTER", "chapcode", "cha_sym", "SYMPTOM", "RUBRIC",
                "analysis", "miasms"
            ]
            # Reorder columns: custom order first, then remaining columns
            ordered_columns = [c for c in custom_order if c in all_columns]
            remaining_columns = [c for c in all_columns if c not in custom_order]
            # Move mark_qrcode to the end
            if "mark_qrcode" in remaining_columns:
                remaining_columns.remove("mark_qrcode")
                remaining_columns.append("mark_qrcode")
            all_columns = ordered_columns + remaining_columns
        
        # Build optional WHERE clause restricted to known searchable columns
        where_sql = ""
        params: list = []
        search = (search or "").strip()
        if search:
            search_cols = [
                c for c in _TABLE_SEARCH_COLUMNS.get(table_name, [])
                if c in all_columns
            ]
            if search_cols:
                # Word-based search: split search into words, match all words in any order
                search_words = search.split()
                word_conditions = []
                for word in search_words:
                    like = f"%{word}%"
                    word_parts = [f'"{c}" LIKE ? COLLATE NOCASE' for c in search_cols]
                    word_conditions.append("(" + " OR ".join(word_parts) + ")")
                    params.extend([like] * len(search_cols))
                where_sql = " WHERE " + " AND ".join(word_conditions)
        
        # Count (filtered if searching, else total)
        cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"{where_sql}', params)
        total_records = int(cursor.fetchone()[0])
        
        safe_limit = max(1, min(int(limit), 5000))
        safe_offset = max(0, int(offset))
        
        # Select columns in custom order for symptoms_excel
        if table_name == "symptoms_excel":
            cols_str = ', '.join([f'"{c}"' for c in all_columns])
            cursor.execute(
                f'SELECT {cols_str} FROM "{table_name}"{where_sql} LIMIT ? OFFSET ?',
                params + [safe_limit, safe_offset],
            )
        else:
            cursor.execute(
                f'SELECT * FROM "{table_name}"{where_sql} LIMIT ? OFFSET ?',
                params + [safe_limit, safe_offset],
            )
        rows = [list(row) for row in cursor.fetchall()]
        
        return {
            "table": table_name,
            "columns": all_columns,
            "total_records": total_records,
            "rows": rows,
            "limit": safe_limit,
            "offset": safe_offset,
            "search": search,
            "searchable_columns": _TABLE_SEARCH_COLUMNS.get(table_name, []),
        }
    finally:
        conn.close()

# ---------- Format presets (server-side persistence for T3 Format) ----------
def _ensure_format_presets_table() -> None:
    conn = sqlite3.connect(_db_path())
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS format_presets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            )
            """
        )
        # Idempotent: add is_default column if it doesn't exist yet
        cols = [r[1] for r in conn.execute("PRAGMA table_info(format_presets)").fetchall()]
        if "is_default" not in cols:
            conn.execute("ALTER TABLE format_presets ADD COLUMN is_default INTEGER DEFAULT 0")
        conn.commit()
    finally:
        conn.close()

_ensure_format_presets_table()

class FormatPresetIn(BaseModel):
    name: str
    payload: dict

@app.get("/api/format-presets")
def list_format_presets():
    """Return all saved format presets (id, name, updated_at, is_default) - no payload for listing."""
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, name, updated_at, COALESCE(is_default, 0) FROM format_presets ORDER BY updated_at DESC"
        )
        return [
            {"id": r[0], "name": r[1], "updated_at": r[2], "is_default": bool(r[3])}
            for r in cursor.fetchall()
        ]
    finally:
        conn.close()

@app.get("/api/format-presets/default")
def get_default_format_preset():
    """Return the default preset (full payload), or 404 if none is set."""
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, name, payload, updated_at FROM format_presets WHERE is_default = 1 LIMIT 1"
        )
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="No default preset set")
        return {
            "id": row[0],
            "name": row[1],
            "payload": json.loads(row[2]),
            "updated_at": row[3],
            "is_default": True,
        }
    finally:
        conn.close()

@app.post("/api/format-presets/{name}/set-default")
def set_default_format_preset(name: str):
    """Mark the named preset as default; clears the default flag from all others."""
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM format_presets WHERE name = ?", (name,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Preset not found")
        cursor.execute("UPDATE format_presets SET is_default = 0 WHERE is_default = 1")
        cursor.execute("UPDATE format_presets SET is_default = 1 WHERE name = ?", (name,))
        conn.commit()
        return {"name": name, "is_default": True}
    finally:
        conn.close()

@app.post("/api/format-presets/clear-default")
def clear_default_format_preset():
    """Remove default flag from all presets."""
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE format_presets SET is_default = 0 WHERE is_default = 1")
        conn.commit()
        return {"cleared": True}
    finally:
        conn.close()

@app.get("/api/format-presets/{name}")
def get_format_preset(name: str):
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, name, payload, updated_at FROM format_presets WHERE name = ?",
            (name,),
        )
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Preset not found")
        return {
            "id": row[0],
            "name": row[1],
            "payload": json.loads(row[2]),
            "updated_at": row[3],
        }
    finally:
        conn.close()

@app.post("/api/format-presets")
def save_format_preset(preset: FormatPresetIn):
    """Create or update a preset by name."""
    name = (preset.name or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="Preset name is required")
    payload_text = json.dumps(preset.payload)
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO format_presets (name, payload)
            VALUES (?, ?)
            ON CONFLICT(name) DO UPDATE SET
                payload = excluded.payload,
                updated_at = datetime('now')
            """,
            (name, payload_text),
        )
        conn.commit()
        return {"name": name, "saved": True}
    finally:
        conn.close()

@app.delete("/api/format-presets/{name}")
def delete_format_preset(name: str):
    conn = sqlite3.connect(_db_path())
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM format_presets WHERE name = ?", (name,))
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Preset not found")
        return {"name": name, "deleted": True}
    finally:
        conn.close()

# Mount static files directory (after all API routes)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
