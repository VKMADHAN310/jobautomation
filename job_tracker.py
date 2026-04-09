"""
job_tracker.py — Core tracking logic.

Responsibilities:
  • Load / save the persistent JSON job database (data/jobs_db.json)
  • Detect which fetched jobs are genuinely new (not in the DB)
  • Stamp new jobs with a first_seen timestamp and persist them
  • Export an Excel report containing only the new jobs for this run
"""

import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pandas as pd

# ── Path constants ─────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).parent
DATA_DIR  = BASE_DIR / "data"
DB_PATH   = DATA_DIR / "jobs.db"
LEGACY_DB_PATH = DATA_DIR / "jobs_db.json"

DATA_DIR.mkdir(exist_ok=True)


# ── DB helpers ─────────────────────────────────────────────────────────────────

def _init_db(conn):
    conn.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            portal TEXT,
            job_id TEXT,
            title TEXT,
            department TEXT,
            locations TEXT,
            employment_type TEXT,
            work_site TEXT,
            link TEXT,
            first_seen TEXT,
            posting_date TEXT,
            PRIMARY KEY (portal, job_id)
        )
    ''')
    conn.commit()

def load_db() -> set:
    """
    Load the persistent job database from SQLite.
    Returns a set of keys: {"portal::id", ...} to quickly find new jobs.
    Migrates legacy JSON if SQLite db doesn't exist.
    """
    import json
    is_new = not DB_PATH.exists()
    conn = sqlite3.connect(DB_PATH)
    _init_db(conn)

    if is_new and LEGACY_DB_PATH.exists():
        print("  [DB] Migrating legacy jobs_db.json to SQLite database...")
        with open(LEGACY_DB_PATH, "r", encoding="utf-8") as f:
            legacy_db = json.load(f)
            
        cursor = conn.cursor()
        for key, job in legacy_db.items():
            cursor.execute('''
                INSERT OR IGNORE INTO jobs (portal, job_id, title, department, locations, employment_type, work_site, link, first_seen, posting_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                job.get('portal', ''),
                str(job.get('id', '')),
                job.get('title', ''),
                job.get('department', ''),
                json.dumps(job.get('locations', [])),
                job.get('employment_type', ''),
                job.get('work_site', ''),
                job.get('link', ''),
                job.get('first_seen', ''),
                job.get('posting_date', '')
            ))
        conn.commit()

    cursor = conn.cursor()
    cursor.execute("SELECT portal, job_id FROM jobs")
    keys_set = {f"{row[0]}::{row[1]}" for row in cursor.fetchall()}
    conn.close()
    return keys_set


def save_db(db: set) -> None:
    """No-op for SQLite implementation since update_db commits automatically."""
    pass


def _db_key(job: dict) -> str:
    """Unique key for a job: '<portal>::<id>'."""
    return f"{job['portal']}::{job['id']}"


# ── Diff logic ─────────────────────────────────────────────────────────────────

def find_new_jobs(fetched: list[dict], db_keys: set) -> list[dict]:
    """
    Compare freshly fetched jobs against the DB and return only the ones
    that have never been seen before.
    Drops jobs whose `posting_date` is strictly older than 30 days.
    """
    now = datetime.now(timezone.utc)
    now_str = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    thirty_days_ago = now - timedelta(days=30)
    
    new_jobs = []
    
    for job in fetched:
        p_date_str = job.get("posting_date")
        if p_date_str:
            try:
                # pd.to_datetime safely parses various timezone/datetime formats
                p_date = pd.to_datetime(p_date_str, utc=True)
                if p_date < thirty_days_ago:
                    continue  # Silently drop because it's too old
            except Exception:
                pass  # Ignore unparsable dates and treat them as fresh
                
        key = _db_key(job)
        if key not in db_keys:
            job["first_seen"] = now_str
            new_jobs.append(job)
            
    return new_jobs


def update_db(db_keys: set, new_jobs: list[dict]) -> set:
    """Add new jobs to the SQLite DB and return the updated key set."""
    if not new_jobs:
        return db_keys
        
    import json
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for job in new_jobs:
        cursor.execute('''
            INSERT OR IGNORE INTO jobs (portal, job_id, title, department, locations, employment_type, work_site, link, first_seen, posting_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job.get('portal', ''),
            str(job.get('id', '')),
            job.get('title', ''),
            job.get('department', ''),
            json.dumps(job.get('locations', [])),
            job.get('employment_type', ''),
            job.get('work_site', ''),
            job.get('link', ''),
            job.get('first_seen', ''),
            job.get('posting_date', '')
        ))
        db_keys.add(_db_key(job))
        
    conn.commit()
    conn.close()
    return db_keys


# ── Excel export ───────────────────────────────────────────────────────────────

import re

def export_excel(new_jobs: list[dict], run_timestamp: str) -> Path:
    """
    Write an Excel file with all new jobs discovered in this run.

    File is saved to:  data/new_jobs_<run_timestamp>.xlsx
    Jobs are split into two sheets: "Selected Jobs" and "Other Jobs" based on title.
    """
    if not new_jobs:
        return None

    # Keywords for routing jobs (partial matches allowed)
    include_keywords = [
        "software", "developer", "development", "data scientist", "data science",
        "analyst", "cloud", "solutions architect", "applied scientist",
        "artificial intelligence", "machine learning", "deep learning",
        "generative ai", "natural language processing", "computer vision",
        "backend", "frontend", "full stack", "full-stack", "fullstack",
        "programmer", "programming", "quantitative", "quant", "data engineer"
    ]
    # Keywords that require strict word boundaries (e.g., 'swe', 'sde')
    strict_keywords = ["ai", "ml", "gen ai", "llm", "swe", "sde", "mle", "nlp"]

    selected_rows = []
    other_rows = []

    for job in new_jobs:
        title = job.get("title", "").lower()
        
        row_dict = {
            "Portal":          job.get("portal", ""),
            "Job Title":       job.get("title", ""),
            "Department":      job.get("department", ""),
            "Locations":       ", ".join(job.get("locations", [])),
            "Employment Type": job.get("employment_type", ""),
            "Work Site":       job.get("work_site", ""),
            "Link":            job.get("link", ""),
            "First Seen":      job.get("first_seen", ""),
        }

        # 1. Exclusion Check
        # Exclude senior roles and upper management (must use word boundaries)
        # We also exclude things like 'staff', 'principal', 'lead', 'manager', 'director'
        # since you mentioned targeting 1-2 years of experience.
        if re.search(r'\b(sr\.?|senior|staff|principal|lead|manager|director|vp|head)\b', title):
            other_rows.append(row_dict)
            continue

        # 2. Inclusion Check
        is_selected = False
        
        for kw in include_keywords:
            if kw in title:
                is_selected = True
                break
                
        if not is_selected:
            for kw in strict_keywords:
                if re.search(rf'\b{re.escape(kw)}\b', title):
                    is_selected = True
                    break

        if is_selected:
            selected_rows.append(row_dict)
        else:
            other_rows.append(row_dict)

    df_selected = pd.DataFrame(selected_rows) if selected_rows else pd.DataFrame()
    df_other = pd.DataFrame(other_rows) if other_rows else pd.DataFrame()

    out_path = DATA_DIR / f"new_jobs_{run_timestamp}.xlsx"

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        sheets_data = []
        
        if not df_selected.empty:
            df_selected.to_excel(writer, index=False, sheet_name="Selected Jobs")
            sheets_data.append(("Selected Jobs", df_selected, selected_rows))
            
        if not df_other.empty:
            df_other.to_excel(writer, index=False, sheet_name="Other Jobs")
            sheets_data.append(("Other Jobs", df_other, other_rows))
            
        # Ensure at least one sheet exists if both were somehow explicitly empty (edge case)
        if not sheets_data:
            pd.DataFrame([{"Message": "No jobs found"}]).to_excel(writer, index=False, sheet_name="Other Jobs")

        # ── Auto-size columns & make links clickable ───────────────────────
        for sheet_name, df, rows_data in sheets_data:
            ws = writer.sheets[sheet_name]
            
            # Auto-size columns
            for col_cells in ws.columns:
                max_len = max(
                    len(str(cell.value)) if cell.value is not None else 0
                    for cell in col_cells
                )
                ws.column_dimensions[col_cells[0].column_letter].width = min(max_len + 4, 80)

            # Make the "Link" column cells clickable hyperlinks
            if "Link" in df.columns:
                link_col_idx = df.columns.get_loc("Link") + 1   # 1-indexed
                for row_idx, job in enumerate(rows_data, start=2):   # row 1 = header
                    link = job.get("Link", "")
                    if link:
                        cell = ws.cell(row=row_idx, column=link_col_idx)
                        cell.hyperlink = link
                        cell.style = "Hyperlink"

    return out_path


# ── Summary helpers ────────────────────────────────────────────────────────────

def print_new_jobs(new_jobs: list[dict]) -> None:
    """Print a formatted summary of new jobs to stdout."""
    if not new_jobs:
        print("\n✅  No new jobs found. Database is up to date.")
        return

    print(f"\n🆕  {len(new_jobs)} NEW JOB(S) FOUND:\n")
    print("─" * 70)
    for job in new_jobs:
        link_display = f"\n   🔗  {job['link']}" if job.get("link") else ""
        locations = ", ".join(job.get("locations", [])) or "N/A"
        print(
            f"  🏢  {job['portal']}\n"
            f"  💼  {job['title']}\n"
            f"  🏷️   {job['department']}  |  {job['employment_type']}  |  {job['work_site']}\n"
            f"  📍  {locations}"
            f"{link_display}\n"
        )
        print("─" * 70)
