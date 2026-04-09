"""
portals/zohorecruit.py — Generic fetcher for companies using Zoho Recruit.

Zoho Recruit embeds its job postings inside an HTML page within a hidden input field.
    GET https://<company>.zohorecruit.in/jobs/Careers

To add a new Zoho Recruit company, add a config entry in config.py with:
    "platform": "zohorecruit",
    "api_url": "https://<company>.zohorecruit.in/jobs/Careers", # Or .com / .eu etc
    "company_slug": "<company_name>",
"""

import html
import json
import re
from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class ZohoRecruitFetcher(BasePortalFetcher):
    """Generic Zoho Recruit job board fetcher via embedded JSON extraction."""

    def fetch(self) -> list[dict]:
        url = self.api_url

        if not self.headers:
            self.headers = {
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }

        html_content = None

        if url:
            # Explicit URL provided — fetch it directly
            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                html_content = resp.text
            except requests.RequestException as exc:
                self.record_error(f"request failed: {exc}")
                return []
        else:
            # Auto-detect domain: try .com and .in
            for domain in [".com", ".in"]:
                test_url = f"https://{self.company_slug}.zohorecruit{domain}/jobs/Careers"
                try:
                    resp = requests.get(test_url, headers=self.headers, timeout=self.TIMEOUT)
                    if resp.ok and "moduleMeta" in resp.text:
                        url = test_url
                        html_content = resp.text
                        break
                except requests.RequestException:
                    continue
            if not html_content:
                self.record_error("could not reach Zoho Recruit page on .com or .in domains")
                return []

        # Find the hidden input containing the JSON job array.
        # The job data is in the hidden input immediately after the moduleMeta input.
        # We use a two-step approach to avoid regex backtracking on huge pages.
        match = None
        meta_anchor = 'id="moduleMeta">'
        meta_idx = html_content.find(meta_anchor)
        if meta_idx != -1:
            after_meta = html_content[meta_idx + len(meta_anchor):]
            match = re.search(r'<input\s+type="hidden"\s+value="(\[{.*?\])"', after_meta)

        # Fallback: direct regex for smaller pages (e.g. Data Economy)
        if not match:
            match = re.search(r'value="(\[{&#34;Posting_Title&#34;.*?\])"', html_content)
        if not match:
            match = re.search(r"value='(\[{\"Posting_Title\".*?\])'", html_content)

        if not match:
            self.record_error("could not find job postings JSON block in HTML")
            return []

        raw_val = match.group(1)
        unescaped = html.unescape(raw_val)
        try:
            postings = json.loads(unescaped)
        except json.JSONDecodeError as exc:
            self.record_error(f"failed to parse Zoho Recruit JSON: {exc}")
            return []

        jobs = []

        for posting in postings:
            # Posting ID
            job_id = posting.get("id")
            if not job_id:
                continue

            title = posting.get("Posting_Title", "")
            if not title:
                title = posting.get("Job_Opening_Name", "Unknown Title")
                
            department = posting.get("Industry", "Unknown")
            emp_type = posting.get("Job_Type", "Unknown")

            # Locations
            locations = []
            city = posting.get("City") or ""
            state = posting.get("State") or ""
            country = posting.get("Country") or ""
            
            loc_parts = [p for p in [city, state, country] if p and p.strip() != "-None-"]
            if loc_parts:
                 locations.append(", ".join(loc_parts))
                 
            if not locations:
                locations = ["Unknown"]
                
            # Worksite
            work_site = "Unknown"
            # It's not explicitly in the JSON by default unless there's Remote field, let's try to infer from City having Remote
            if "remote" in city.lower():
                 work_site = "Remote"
            elif "hybrid" in city.lower():
                 work_site = "Hybrid"
            else:
                 work_site = "OnSite"

            # Direct link
            # Default structure is <domain>/jobs/Careers/<id>/<title_slug>
            # we can just use the shortlink: <api_url>/{job_id} or usually they map route /jobs/Careers/<job_id>
            # Let's ensure the url has no trailing slash, then append the job ID.
            base_jobs_url = url.rstrip("/")
            link = f"{base_jobs_url}/{job_id}"

            jobs.append({
                "portal":          self.name,
                "id":              str(job_id),
                "title":           title,
                "department":      department,
                "locations":       locations,
                "employment_type": emp_type,
                "work_site":       work_site,
                "link":            link,
                "first_seen":      "",  # set by tracker
            })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
