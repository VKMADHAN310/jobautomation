"""
main.py — Entry point for the Job Automation System.

Usage:
    python main.py

What it does on each run:
  1. Instantiates the correct fetcher for each portal based on its "platform"
  2. Fetches all current job listings from each portal
  3. Loads the persistent job database (data/jobs_db.json)
  4. Identifies jobs that are genuinely new (not previously seen)
  5. Stamps new jobs with the current UTC timestamp
  6. Saves the updated database back to disk
  7. Prints a formatted report of new jobs to the terminal
  8. Exports an Excel file of new jobs to data/new_jobs_<timestamp>.xlsx
     (skipped if no new jobs were found)

To add a new company on an EXISTING platform (e.g. Lever):
  → Just add a config entry in config.py with the same "platform" value.

To add support for a NEW platform (e.g. Workday):
  1. Create portals/<platform>.py implementing BasePortalFetcher
  2. Import & register the class in PLATFORM_FETCHER_MAP below
  3. Add config entries in config.py with "platform": "<platform>"
"""

import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
import concurrent.futures

from config import PORTALS
from job_tracker import (
    export_excel,
    find_new_jobs,
    load_db,
    print_new_jobs,
    save_db,
    update_db,
)
from portals.amazon import AmazonFetcher
from portals.anuttacon import AnuttaconFetcher
from portals.apple import AppleFetcher
from portals.ashby import AshbyFetcher
from portals.bamboohr import BambooHRFetcher
from portals.dover import DoverFetcher
from portals.ea import EAFetcher
from portals.gem import GemFetcher
from portals.greenhouse import GreenhouseFetcher
from portals.icims import IcimsFetcher
from portals.lever import LeverFetcher
from portals.microsoft import MicrosoftFetcher
from portals.oraclecloud import OracleCloudFetcher
from portals.rippling import RipplingFetcher
from portals.smartrecruiters import SmartRecruitersFetcher
from portals.talentbrew import TalentBrewFetcher
from portals.workable import WorkableFetcher
from portals.workday import WorkdayFetcher
from portals.yc_waas import YCWaasFetcher
from portals.zohorecruit import ZohoRecruitFetcher

# ── Registry: map platform name → fetcher class ────────────────────────────────
# One fetcher class handles ALL companies on that platform.
# Adding a new company on the same platform requires NO code change — just config.
PLATFORM_FETCHER_MAP = {
    "amazon":     AmazonFetcher,
    "anuttacon":  AnuttaconFetcher,
    "apple":      AppleFetcher,
    "ashby":      AshbyFetcher,
    "bamboohr":   BambooHRFetcher,
    "dover":      DoverFetcher,
    "ea":         EAFetcher,
    "gem":        GemFetcher,
    "greenhouse": GreenhouseFetcher,
    "icims":      IcimsFetcher,
    "lever":      LeverFetcher,
    "microsoft":  MicrosoftFetcher,
    "oraclecloud": OracleCloudFetcher,
    "rippling":   RipplingFetcher,
    "smartrecruiters": SmartRecruitersFetcher,
    "talentbrew": TalentBrewFetcher,
    "workable":   WorkableFetcher,
    "workday":    WorkdayFetcher,
    "yc_waas":    YCWaasFetcher,
    "zohorecruit": ZohoRecruitFetcher,
}

# ── Error log path ──────────────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent / "data"
ERROR_LOG = DATA_DIR / "errors.log"


def _log_error(run_ts: str, company: str, platform: str, error: str):
    """Append an error entry to data/errors.log."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{run_ts}] {company} ({platform}): {error}\n")


def main():
    run_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    print(f"\n{'='*70}")
    print(f"  Job Automation System — Run: {run_ts}")
    print(f"{'='*70}\n")

    # ── 1. Fetch jobs from all configured portals ──────────────────────────────
    all_fetched = []
    errors_this_run = []

    def fetch_from_portal(portal_cfg):
        company_name = portal_cfg.get("name", "Unknown")
        platform = portal_cfg.get("platform", "")
        fetcher_cls = PLATFORM_FETCHER_MAP.get(platform)

        if fetcher_cls is None:
            msg = f"No fetcher for platform '{platform}'"
            print(f"  [WARN] {msg} (company: {company_name}). Skipping.")
            return [], [(company_name, platform, msg)]

        print(f"  Fetching from {company_name} (platform: {platform}) ...")
        try:
            fetcher = fetcher_cls(portal_cfg)
            jobs = fetcher.fetch()
            # Collect any errors the fetcher recorded internally (e.g. timeouts)
            internal_errors = [(company_name, platform, e) for e in fetcher.errors]
            return jobs, internal_errors
        except Exception as exc:
            tb = traceback.format_exc()
            msg = f"{exc}"
            print(f"  [ERROR] Failed to fetch from {company_name}: {msg}")
            return [], [(company_name, platform, f"{msg}\n{tb}")]

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_portal = {executor.submit(fetch_from_portal, cfg): cfg for cfg in PORTALS}

        for future in concurrent.futures.as_completed(future_to_portal):
            jobs, fetcher_errors = future.result()
            if jobs:
                all_fetched.extend(jobs)
            if fetcher_errors:
                errors_this_run.extend(fetcher_errors)

    # ── Write errors to log file ───────────────────────────────────────────────
    if errors_this_run:
        for company, platform, msg in errors_this_run:
            _log_error(run_ts, company, platform, msg)
        print(f"\n  ⚠️  {len(errors_this_run)} error(s) logged → {ERROR_LOG}")

    print(f"\n  Total jobs fetched across all portals: {len(all_fetched)}")

    # ── 2. Load DB, diff, update ───────────────────────────────────────────────
    db = load_db()
    print(f"  Jobs already in database: {len(db)}")

    new_jobs = find_new_jobs(all_fetched, db)
    db = update_db(db, new_jobs)
    save_db(db)
    print(f"  Database saved. Total tracked jobs: {len(db)}")

    # ── 3. Report & export ─────────────────────────────────────────────────────
    print_new_jobs(new_jobs)

    if new_jobs:
        excel_path = export_excel(new_jobs, run_ts)
        if excel_path:
            print(f"\n📊  Excel report saved → {excel_path}\n")
    else:
        print()   # trailing newline for cleaner terminal output


if __name__ == "__main__":
    main()

