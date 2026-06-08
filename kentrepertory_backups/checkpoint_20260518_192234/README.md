# Kent Repertory Book Generation System

A web application to generate book-like output from Kent Repertory homeopathic data, originally exported from FileMaker.

## Project Overview

This system processes homeopathic repertory data (symptoms, medicines, and their relationships) to generate structured book output with chapters, rubrics, and associated medicines with grades.

## Data Structure

- **symptoms_ori.csv**: 4,969 symptom records with RCO, chapter, rubric, and KP codes
- **medicine_ori.csv**: 716 medicine records with MCODE, abbreviations, and full names
- **medlist_ori.csv**: 447,594 records linking symptoms to medicines with grades

## Project Structure

```
kentrepertory/
├── backend/
│   ├── main.py              # FastAPI backend application
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── index.html           # Frontend interface
│   └── style.css            # Styling
├── kent_repertory.db        # SQLite database (development)
├── kent_repertory_postgresql.sql  # PostgreSQL migration file
├── import_postgresql.py     # PostgreSQL import script
├── symptoms_ori.csv         # Original symptom data
├── medicine_ori.csv         # Original medicine data
└── medlist_ori.csv          # Original medlist data
```

## Installation & Setup

### Backend Setup

1. Install Python dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Start the FastAPI backend:
```bash
python3 main.py
```
Backend runs on http://localhost:8000

### Frontend Setup

1. Start a simple HTTP server:
```bash
cd frontend
python3 -m http.server 3000
```
Frontend runs on http://localhost:3000

## API Endpoints

- `GET /` - API status
- `GET /api/stats` - Database statistics
- `GET /api/chapters` - List all chapters
- `GET /api/symptoms/{chapter}` - Get symptoms for a chapter
- `GET /api/symptom/{rco}` - Get specific symptom by RCO
- `GET /api/book/{chapter}` - Get book format output for chapter
- `GET /api/search?q={query}` - Search symptoms

## Database

### Development (SQLite)
- File: `kent_repertory.db`
- Tables: medicines, symptoms, medlist
- 4,969 symptoms, 716 medicines, 447,594 medlist entries

### Production (PostgreSQL)
- Migration file: `kent_repertory_postgresql.sql`
- Import script: `import_postgresql.py`
- Update DB_CONFIG in import_postgresql.py with credentials
- Run: `python3 import_postgresql.py`

## Book Output Format

```
MIND : ABSENT-MINDED (Compare / See also Forgetful, 48; Memory, weakness of, 64;) : KP-1. 46740
Acon., act-sp., aesc., agar., Agn., all-c., Alum., Am-c., am-m., Anac., ang., APIS., arg-m., Arn., ...
MIND : ABSENT-MINDED, menses, during : KP-1. 46741
calc.,
```

## Deployment (Supremecenter)

1. Upload project files to supremecenter
2. Install PostgreSQL database
3. Import data using migration files
4. Update database connection in backend/main.py
5. Configure Python environment
6. Deploy FastAPI application

## Features

- Chapter-based navigation
- Book format display matching original Kent Repertory
- Search functionality
- Database statistics
- Responsive design

## Technology Stack

- **Backend**: Python FastAPI, SQLAlchemy ORM
- **Database**: SQLite (dev), PostgreSQL (prod)
- **Frontend**: HTML, CSS, JavaScript
- **Hosting**: Supremecenter (PHP, Python, PostgreSQL supported)

## Notes

- CSV files use single-line format requiring custom parser
- Book format approved by user before full implementation
- Database verified with test queries (RCO 46739, 46826)
- Application tested and working locally
