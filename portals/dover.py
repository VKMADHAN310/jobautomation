"""
portals/dover.py — Generic fetcher for companies using the Dover job board platform.

Dover exposes a JSON API:
    GET https://app.dover.com/api/v1/job-groups/<group_id>/job-groups

Returns an array of job groups, each containing a "jobs" array.
Each job has a UUID id, title, locations, and publish status.

Job page URL: https://app.dover.com/jobs/<client_slug>/<job_id>

To add a new Dover company, add a config entry in config.py with:
    "platform": "dover",
    "company_slug": "<client_slug>",       # the slug in /jobs/<slug>
    "dover_group_id": "<group_uuid>",      # the UUID in the API path
"""

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


# Dover location type labels
DOVER_LOCATION_TYPES = {
    "IN_OFFICE": "Office",
    "REMOTE":    "Remote",
    "HYBRID":    "Hybrid",
}


class DoverFetcher(BasePortalFetcher):
    """Generic Dover job board fetcher via their public API."""

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        group_id = self.config.get("dover_group_id", "")
        url = self.api_url or f"https://app.dover.com/api/v1/job-groups/{group_id}/job-groups"

        # Force Accept header so Dover doesn't return HTML
        self.headers = self.headers or {}
        self.headers["Accept"] = "application/json"
        
        try:
            resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            self.record_error(f"request failed: {exc}")
            return []

        jobs = []

        # Response is an array of job groups
        groups = data if isinstance(data, list) else [data]

        for group in groups:
            group_name = group.get("name", "")
            if group_name == "Ungrouped":
                group_name = ""

            for posting in group.get("jobs", []):
                if not posting.get("is_published", False):
                    continue
                if posting.get("is_sample", False):
                    continue

                job_id = posting.get("id", "")
                if not job_id:
                    continue

                title = posting.get("title", "")

                # Parse locations
                locations = []
                work_site = "Unknown"
                for loc in posting.get("locations", []):
                    loc_name = loc.get("name", "")
                    if not loc_name:
                        loc_option = loc.get("location_option", {})
                        loc_name = loc_option.get("display_name", "")
                    if loc_name:
                        locations.append(loc_name)
                    loc_type = loc.get("location_type", "")
                    if loc_type:
                        work_site = DOVER_LOCATION_TYPES.get(loc_type, loc_type)

                # Build direct link
                link = f"https://app.dover.com/apply/jobs/{company_slug}/{job_id}"

                jobs.append({
                    "portal":          self.name,
                    "id":              job_id,
                    "title":           title,
                    "department":      group_name,
                    "locations":       locations,
                    "employment_type": "Unknown",
                    "work_site":       work_site,
                    "link":            link,
                    "first_seen":      "",  # set by tracker
                })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
