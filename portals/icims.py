"""
portals/icims.py — Fetcher for iCIMS Job Boards

iCIMS boards come in two flavors:
  A) HTML table layout  — jobs are in <div class="row"> blocks (e.g. Cotiviti)
  B) Embedded JSON var   — jobs are serialized as a JS variable in the page (e.g. Concord)

Both are handled transparently. Pagination uses pr=0, 1, 2…
    GET https://<subdomain>.icims.com/jobs/search?pr=0&in_iframe=1

To configure in config.py:
    "platform": "icims",
    "company_slug": "cotiviti",          # subdomain in careers-<slug>.icims.com
"""

import html
import json
import re
from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class IcimsFetcher(BasePortalFetcher):
    """Fetcher for iCIMS html-based job boards."""

    def fetch(self) -> list[dict]:
        base_url = self.api_url
        if not base_url:
            # If slug already looks like a full subdomain (e.g. "career-schwab"),
            # don't prepend "careers-". Otherwise, prepend it (e.g. "cotiviti" → "careers-cotiviti").
            if self.company_slug.startswith("career"):
                base_url = f"https://{self.company_slug}.icims.com/jobs/search"
            else:
                base_url = f"https://careers-{self.company_slug}.icims.com/jobs/search"

        if not self.headers:
            self.headers = {
                "Accept": "text/html,application/xhtml+xml",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }

        jobs = []
        page = 0
        seen_job_ids = set()

        while True:
            url = f"{base_url}?pr={page}&in_iframe=1"

            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                html_content = resp.text
            except requests.RequestException as exc:
                self.record_error(f"request failed on page {page}: {exc}")
                break

            # ── Strategy A: Try embedded JSON first ─────────────────────────
            json_jobs = self._try_parse_json(html_content, seen_job_ids)
            if json_jobs is not None:
                jobs.extend(json_jobs)
                if len(json_jobs) == 0:
                    break
                page += 1
                continue

            # ── Strategy B: Standard HTML table parsing ─────────────────────
            html_jobs = self._parse_html_rows(html_content, seen_job_ids)
            if html_jobs is not None:
                jobs.extend(html_jobs)
                if len(html_jobs) == 0:
                    break
            else:
                # Neither format found — stop
                break

            page += 1

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs

    # ── JSON extractor (Concord-style boards) ───────────────────────────────────

    def _try_parse_json(self, html_content: str, seen: set) -> list[dict] | None:
        """Try to extract jobs from an embedded JS variable. Returns None if not found."""
        # Look for a JS array of job objects assigned to a variable, e.g.:
        #   var iCIMS_Data = [{"positionType":"...","id":"abc",...}, ...];
        # The user-provided sample has raw JSON starting with [{"positionType"...
        match = re.search(
            r'(\[{"positionType".*?\}]);',
            html_content,
            re.DOTALL,
        )
        if not match:
            return None  # Signal: this isn't JSON-style

        raw = match.group(1)
        try:
            postings = json.loads(raw)
        except json.JSONDecodeError:
            return None

        jobs = []
        for p in postings:
            job_id = p.get("id", "")
            if not job_id or job_id in seen:
                continue
            seen.add(job_id)

            title = p.get("title", "Unknown Title")
            department = p.get("category", "Unknown")
            emp_type = p.get("positionType", "Unknown")

            loc = p.get("location", {})
            city = loc.get("city", "")
            state = loc.get("state", "")
            country = loc.get("country", "")
            loc_parts = [x for x in [city, state, country] if x and x != "not set"]
            location_str = ", ".join(loc_parts) if loc_parts else "Unknown"

            work_site = "OnSite"
            company_field = p.get("company", "")
            if "remote" in company_field.lower() or "remote" in location_str.lower():
                work_site = "Remote"
            elif "hybrid" in company_field.lower():
                work_site = "Hybrid"

            # Build link
            id_raw = p.get("idRaw", job_id)
            slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
            base_domain = self.api_url or f"https://careers-{self.company_slug}.icims.com"
            # Strip /jobs/search from the base
            base_domain = re.sub(r'/jobs/search.*', '', base_domain)
            link = f"{base_domain}/jobs/{id_raw}/{slug}/job"

            jobs.append({
                "portal":          self.name,
                "id":              str(job_id),
                "title":           title,
                "department":      department,
                "locations":       [location_str],
                "employment_type": emp_type,
                "work_site":       work_site,
                "link":            link,
                "first_seen":      "",
            })

        return jobs

    # ── HTML row extractor (Cotiviti-style boards) ──────────────────────────────

    def _parse_html_rows(self, html_content: str, seen: set) -> list[dict] | None:
        """Parse jobs from standard iCIMS HTML table rows. Returns None if format not found."""
        chunks = html_content.split('<div class="row">')
        if len(chunks) <= 1:
            return None

        jobs = []
        for chunk in chunks[1:]:
            # ── Extract job ID (multiple strategies) ────────────────────────
            job_id = ""

            # Strategy 1: col-xs-6 header right (Cotiviti style)
            id_match = re.search(
                r'<div class="col-xs-6 header right">.*?</span>\s*<span[^>]*>\s*(.*?)\s*</span>',
                chunk, re.DOTALL,
            )
            if id_match:
                job_id = id_match.group(1).strip()

            # Strategy 2: Requisition ID field (Schwab style)
            if not job_id:
                req_match = re.search(
                    r'<dt class="iCIMS_JobHeaderField">Requisition ID</dt>\s*<dd class="iCIMS_JobHeaderData"><span[^>]*>\s*(.*?)\s*</span>',
                    chunk, re.DOTALL,
                )
                if req_match:
                    job_id = req_match.group(1).strip()

            # Strategy 3: Extract from link URL (e.g. /jobs/120104/...)
            if not job_id:
                url_id_match = re.search(r'/jobs/(\d+)/', chunk)
                if url_id_match:
                    job_id = url_id_match.group(1)

            if not job_id or job_id in seen:
                continue
            seen.add(job_id)

            # ── Title & link ────────────────────────────────────────────────
            title_link_match = re.search(
                r'<a href="([^"]+)".*?<h[1-6][^>]*>\s*(.*?)\s*</h[1-6]>',
                chunk, re.DOTALL,
            )
            link, title = "", "Unknown Title"
            if title_link_match:
                link = title_link_match.group(1).strip()
                title = html.unescape(title_link_match.group(2).strip())
            title = re.sub(r'<[^>]+>', '', title)

            # ── Location ────────────────────────────────────────────────────
            loc_match = re.search(
                r'<div class="col-xs-6 header left">.*?</span>\s*<span[^>]*>\s*(.*?)\s*</span>',
                chunk, re.DOTALL,
            )
            locations = ["Unknown"]
            if loc_match:
                loc_text = html.unescape(loc_match.group(1).strip())
                locations = [loc_text] if loc_text else ["Unknown"]

            work_site = "OnSite"
            if "remote" in locations[0].lower():
                work_site = "Remote"
            elif "hybrid" in locations[0].lower():
                work_site = "Hybrid"

            # ── Category / Department ───────────────────────────────────────
            cat_match = re.search(
                r'<dt class="iCIMS_JobHeaderField">Category</dt>\s*<dd class="iCIMS_JobHeaderData"><span[^>]*>\s*(.*?)\s*</span>',
                chunk, re.DOTALL,
            )
            department = html.unescape(cat_match.group(1).strip()) if cat_match else "Unknown"

            jobs.append({
                "portal":          self.name,
                "id":              job_id,
                "title":           title,
                "department":      department,
                "locations":       locations,
                "employment_type": "Unknown",
                "work_site":       work_site,
                "link":            link,
                "first_seen":      "",
            })

        return jobs if jobs else None
