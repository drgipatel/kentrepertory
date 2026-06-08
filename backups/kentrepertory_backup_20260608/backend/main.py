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

import os
DB_HOST = os.environ.get('DB_HOST', '127.0.0.1')
DB_PORT = int(os.environ.get('DB_PORT', '8889'))
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'root')
DB_NAME = os.environ.get('DB_NAME', 'kent_repertory')
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True, pool_recycle=3600)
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
    urlCalc_Copy = Column("urlCalc Copy", String)
    urlCalc = Column(String)
    symptoms_id = Column(Integer, primary_key=True, index=True)
    srno = Column(Integer)
    SORDER = Column(Integer)
    size = Column(Integer)
    select = Column(Integer)
    RCO_x = Column(Integer)
    RCO_oldcode = Column(Integer)
    RCO = Column(Integer, index=True)
    CHPTNO = Column(Integer)
    Glob_symptom = Column(String)
    Glob_rubric = Column(String)
    Glob_rco = Column(Integer)
    Glob_chapter = Column(String)
    WIL = Column(String)
    type = Column(String)
    textString = Column(Integer)
    SYP = Column(String)
    SYMPTOM = Column(String)
    SY = Column(String)
    RUP = Column(String)
    RUBRIC = Column(String)
    quality = Column(String)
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
    urlCalc_Copy: Optional[str] = None
    urlCalc: Optional[str] = None
    symptoms_id: Optional[int] = None
    srno: Optional[int] = None
    SORDER: Optional[int] = None
    size: Optional[int] = None
    select: Optional[int] = None
    RCO_x: Optional[int] = None
    RCO_oldcode: Optional[int] = None
    RCO: Optional[int] = None
    CHPTNO: Optional[int] = None
    Glob_symptom: Optional[str] = None
    Glob_rubric: Optional[str] = None
    Glob_rco: Optional[int] = None
    Glob_chapter: Optional[str] = None
    WIL: Optional[str] = None
    type: Optional[str] = None
    textString: Optional[int] = None
    SYP: Optional[str] = None
    SYMPTOM: Optional[str] = None
    SY: Optional[str] = None
    RUP: Optional[str] = None
    RUBRIC: Optional[str] = None
    quality: Optional[str] = None
    PG: Optional[str] = None
    PAR: Optional[str] = None
    PAP: Optional[str] = None
    PAG: Optional[str] = None
    P: Optional[str] = None
    MEM: Optional[str] = None
    mark_qrcode: Optional[int] = None
    LTSYP: Optional[str] = None
    LTSY: Optional[str] = None
    LTP: Optional[str] = None
    IU: Optional[str] = None
    EMO: Optional[str] = None
    DRE: Optional[str] = None
    COM: Optional[str] = None
    CHAPTER: Optional[str] = None
    KP: Optional[str] = None
    medicines: List[str] = []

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
def get_book_format(chapter: str, db: DatabaseSession):
    """Get book format output for a specific chapter with grade information"""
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
            medlist_map.setdefault(m.rco, []).append({
                'abbrev': m.medicine_abbrev,
                'grade': m.grade
            })
    
    result = []
    for symptom in symptoms:
        medicines_with_grades = medlist_map.get(_to_int(symptom.RCO), [])
        
        # Format: CHAPTER : RUBRIC : KP-X. RCO
        # Read KP from dedicated column; fall back to regex-extract for safety
        rubric_text = symptom.RUBRIC or ''
        kp_code = (symptom.KP or '').strip()
        if not kp_code:
            m = re.search(r'KP-\d+', rubric_text)
            kp_code = m.group(0) if m else ''
        rubric_clean = re.sub(r'\s*:\s*KP-\d+', '', rubric_text)
        
        result.append({
            'type': 'rubric',
            'line': f'{chapter} : {rubric_clean} : {kp_code}. {symptom.RCO}'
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
def _get_mysql_conn():
    import pymysql
    import pymysql.cursors
    return pymysql.connect(
        host=os.environ.get('DB_HOST', '127.0.0.1'),
        port=int(os.environ.get('DB_PORT', '8889')),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', 'root'),
        database=os.environ.get('DB_NAME', 'kent_repertory'),
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

@app.get("/api/database/stats")
def database_stats():
    """Get aggregate database statistics for the T5 viewer"""
    conn = _get_mysql_conn()
    cursor = conn.cursor()
    try:
        def safe_count(table):
            try:
                cursor.execute(f"SELECT COUNT(*) as c FROM `{table}`")
                return cursor.fetchone()['c']
            except Exception:
                return 0
        total_symptoms = safe_count('symptoms_excel') or safe_count('symptoms')
        total_medicines = safe_count('medicines')
        total_medlist = safe_count('medlist')
        try:
            cursor.execute("SELECT COUNT(DISTINCT CHAPTER) as c FROM symptoms_excel WHERE CHAPTER IS NOT NULL AND CHAPTER != ''")
            total_chapters = cursor.fetchone()['c']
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
    conn = _get_mysql_conn()
    cursor = conn.cursor()
    try:
        cursor.execute("SHOW TABLES")
        tables = [list(row.values())[0] for row in cursor.fetchall() if list(row.values())[0] != 'sqlite_sequence']
        return tables
    finally:
        conn.close()

_TABLE_SEARCH_COLUMNS = {
    "symptoms_excel": ["SYMPTOM", "RUBRIC", "CHAPTER"],
    "symptoms": ["symptom_name", "rubric", "chapter"],
    "symptoms_full": ["SYMPTOM", "RUBRIC", "CHAPTER"],
}

@app.get("/api/database/table/{table_name}")
def database_table(table_name: str, limit: int = 10, offset: int = 0, search: str = ""):
    """Return columns and a page of rows for a given table (read-only)."""
    conn = _get_mysql_conn()
    cursor = conn.cursor()
    try:
        cursor.execute("SHOW TABLES")
        valid_tables = {list(row.values())[0] for row in cursor.fetchall()}
        if table_name not in valid_tables:
            raise HTTPException(status_code=404, detail="Table not found")
        cursor.execute(f"SHOW COLUMNS FROM `{table_name}`")
        all_columns = [row['Field'] for row in cursor.fetchall()]
        where_sql = ""
        params = []
        search = (search or "").strip()
        if search:
            search_cols = [c for c in _TABLE_SEARCH_COLUMNS.get(table_name, []) if c in all_columns]
            if search_cols:
                like = f"%{search}%"
                where_parts = [f"`{c}` LIKE %s" for c in search_cols]
                where_sql = " WHERE " + " OR ".join(where_parts)
                params = [like] * len(search_cols)
        cursor.execute(f"SELECT COUNT(*) as c FROM `{table_name}`{where_sql}", params)
        total_records = cursor.fetchone()['c']
        safe_limit = max(1, min(int(limit), 5000))
        safe_offset = max(0, int(offset))
        cursor.execute(f"SELECT * FROM `{table_name}`{where_sql} LIMIT %s OFFSET %s", params + [safe_limit, safe_offset])
        rows_dict = cursor.fetchall()
        rows = [list(r.values()) for r in rows_dict]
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
    conn = _get_mysql_conn()
    try:
        conn.cursor().execute(
            """
            CREATE TABLE IF NOT EXISTS format_presets (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) UNIQUE NOT NULL,
                payload LONGTEXT NOT NULL,
                created_at DATETIME DEFAULT NOW(),
                updated_at DATETIME DEFAULT NOW() ON UPDATE NOW()
            )
            """
        )
        conn.commit()
    finally:
        conn.close()

_ensure_format_presets_table()

class FormatPresetIn(BaseModel):
    name: str
    payload: dict

@app.get("/api/format-presets")
def list_format_presets():
    """Return all saved format presets (id, name, updated_at) - no payload for listing."""
    conn = _get_mysql_conn()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, name, updated_at FROM format_presets ORDER BY updated_at DESC"
        )
        return [
            {"id": r['id'], "name": r['name'], "updated_at": str(r['updated_at'])}
            for r in cursor.fetchall()
        ]
    finally:
        conn.close()

@app.get("/api/format-presets/{name}")
def get_format_preset(name: str):
    conn = _get_mysql_conn()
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
            "id": row['id'],
            "name": row['name'],
            "payload": json.loads(row['payload']),
            "updated_at": row['created_at'],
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
    conn = _get_mysql_conn()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO format_presets (name, payload)
            VALUES (%s, %s)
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
    conn = _get_mysql_conn()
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
