"""
portals/microsoft.py — Fetcher for Microsoft Careers

Microsoft has a custom careers API:
    GET https://apply.careers.microsoft.com/api/pcsx/search?domain=microsoft.com&query=&start=0&...

Pagination uses the `start` query parameter (0, 10, 20, …).

To configure in config.py:
    "platform": "microsoft",
    "company_slug": "microsoft",
    "payload": {
        "domain": "microsoft.com",
        "location": "United States, Multiple Locations, Multiple Locations",
        "sort_by": "distance",
        "filter_include_remote": 1,
        "filter_seniority": "Entry",
    }
"""

import urllib.parse

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class MicrosoftFetcher(BasePortalFetcher):
    """Fetcher for Microsoft Careers API."""

    PAGE_SIZE = 10  # Microsoft returns 10 results per page

    def fetch(self) -> list[dict]:
        base_url = self.api_url or "https://apply.careers.microsoft.com/api/pcsx/search"

        self.headers = {
            "Accept": "application/json",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/145.0.0.0 Safari/537.36"
            ),
        }

        params = self.config.get("payload", {})
        if "domain" not in params:
            params["domain"] = "microsoft.com"
        if "query" not in params:
            params["query"] = ""

        jobs = []
        start = 0

        while True:
            params["start"] = start
            query_string = urllib.parse.urlencode(params, doseq=True)
            url = f"{base_url}?{query_string}"

            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed at start={start}: {exc}")
                break
            except ValueError as exc:
                self.record_error(f"could not parse JSON at start={start}: {exc}")
                break

            status = data.get("status")
            if status != 200:
                err = data.get("error", {})
                self.record_error(f"API error: {err.get('message', 'unknown')}")
                break

            positions = data.get("data", {}).get("positions", [])
            if not positions:
                break

            for pos in positions:
                job_id = pos.get("id") or pos.get("atsJobId")
                if not job_id:
                    continue

                title = pos.get("name", "Unknown Title")
                department = pos.get("department", "Unknown")

                # Deduplicate locations
                raw_locs = pos.get("standardizedLocations") or pos.get("locations") or []
                locations = list(dict.fromkeys(raw_locs)) if raw_locs else ["Unknown"]

                # Work site
                work_option = pos.get("workLocationOption", "")
                work_site = "OnSite"
                if work_option == "remote":
                    work_site = "Remote"
                elif work_option == "hybrid":
                    work_site = "Hybrid"

                # Link
                link_params = dict(self.config.get("payload", {}))
                link_params["pid"] = job_id
                if "start" not in link_params:
                    link_params["start"] = 0
                if "domain" in link_params:
                    del link_params["domain"]
                
                link_qs = urllib.parse.urlencode(link_params, doseq=True)
                link = f"https://apply.careers.microsoft.com/careers?{link_qs}"

                jobs.append({
                    "portal":          self.name,
                    "id":              str(job_id),
                    "title":           title,
                    "department":      department,
                    "locations":       locations,
                    "employment_type": "Unknown",
                    "work_site":       work_site,
                    "link":            link,
                    "first_seen":      "",
                })

            if len(positions) < self.PAGE_SIZE:
                break

            start += self.PAGE_SIZE

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
