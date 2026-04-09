"""
portals/anuttacon.py — Fetcher for the Anuttacon recruitment API.

API endpoint: POST https://api-web.anuttacon.com/recruitment/user/job_list
Paginates automatically until all jobs are retrieved.
"""

import copy
from portals.stealth_http import stealth_requests as requests
from portals.base import BasePortalFetcher, EMPLOYMENT_TYPE_LABELS, WORK_SITE_LABELS


class AnuttaconFetcher(BasePortalFetcher):
    """Fetches job listings from api-web.anuttacon.com."""

    def fetch(self) -> list[dict]:
        jobs = []
        page = 1
        page_size = self.default_payload.get("page_size", 50)

        while True:
            payload = copy.deepcopy(self.default_payload)
            payload["page"] = page
            payload["page_size"] = page_size

            try:
                resp = requests.post(
                    self.api_url,
                    json=payload,
                    headers=self.headers,
                    timeout=self.TIMEOUT,
                )
                resp.raise_for_status()
                body = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed on page {page}: {exc}")
                break

            if body.get("retcode") != 0:
                self.record_error(f"API error — {body.get('message', 'unknown')}")
                break

            raw_list = body.get("data", {}).get("list", [])
            total = int(body.get("data", {}).get("total", 0))

            for raw in raw_list:
                job_id = str(raw.get("id", ""))
                emp_types = raw.get("employment_types", [])
                emp_label = ", ".join(
                    EMPLOYMENT_TYPE_LABELS.get(t, t) for t in emp_types
                ) or "Unknown"
                work_site_raw = raw.get("work_site", "")
                work_site = WORK_SITE_LABELS.get(work_site_raw, work_site_raw)

                jobs.append({
                    "portal":          self.name,
                    "id":              job_id,
                    "title":           raw.get("name", ""),
                    "department":      raw.get("department", ""),
                    "locations":       raw.get("locations", []),
                    "employment_type": emp_label,
                    "work_site":       work_site,
                    "link":            self.build_link(job_id),
                    "first_seen":      "",   # will be set by tracker
                })

            # Pagination: stop when we've collected all jobs
            if len(jobs) >= total or len(raw_list) < page_size:
                break
            page += 1

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
