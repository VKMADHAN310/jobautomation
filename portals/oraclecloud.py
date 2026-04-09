"""
portals/oraclecloud.py — Fetcher for Oracle Cloud HCM Recruiting (e.g. JPMorgan)

Oracle Cloud uses a REST API with pagination embedded in the `finder` query parameter:
    GET https://<tenant>.fa.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions
        ?onlyData=true
        &expand=requisitionList.workLocation,...
        &finder=findReqs;siteNumber=CX_1001,...,limit=25,offset=25

To configure in config.py:
    "platform": "oraclecloud",
    "company_slug": "jpmc",
    "api_url": "https://jpmc.fa.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions",
    "payload": {
        "siteNumber": "CX_1001",
        "limit": 25,
        "sortBy": "POSTING_DATES_DESC",
        "selectedPostingDatesFacet": 30,
    }
"""

import urllib.parse

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class OracleCloudFetcher(BasePortalFetcher):
    """Fetcher for Oracle Cloud HCM Recruiting career sites."""

    FACETS = "LOCATIONS;WORK_LOCATIONS;WORKPLACE_TYPES;TITLES;CATEGORIES;ORGANIZATIONS;POSTING_DATES;FLEX_FIELDS"
    EXPAND = (
        "requisitionList.workLocation,"
        "requisitionList.otherWorkLocations,"
        "requisitionList.secondaryLocations,"
        "flexFieldsFacet.values,"
        "requisitionList.requisitionFlexFields"
    )

    def fetch(self) -> list[dict]:
        base_url = self.api_url
        if not base_url:
            return []

        self.headers = {
            "Accept": "application/json",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/145.0.0.0 Safari/537.36"
            ),
        }

        cfg = self.config.get("payload", {})
        site_number = cfg.get("siteNumber", "CX_1001")
        limit = cfg.get("limit", 25)
        sort_by = cfg.get("sortBy", "POSTING_DATES_DESC")
        posting_days = cfg.get("selectedPostingDatesFacet")
        location_facet = cfg.get("selectedLocationsFacet")
        last_facet = cfg.get("lastSelectedFacet", "POSTING_DATES")
        country_filter = cfg.get("countryFilter", "US")

        jobs = []
        offset = 0

        while True:
            # Build the finder parameter — Oracle embeds pagination here
            finder_parts = [
                f"findReqs;siteNumber={site_number}",
                f"facetsList={urllib.parse.quote(self.FACETS, safe='')}",
                f"limit={limit}",
                f"lastSelectedFacet={last_facet}",
                f"sortBy={sort_by}",
            ]
            if posting_days:
                finder_parts.append(f"selectedPostingDatesFacet={posting_days}")
            if location_facet:
                finder_parts.append(f"selectedLocationsFacet={location_facet}")
            
            if offset > 0:
                finder_parts.append(f"offset={offset}")

            finder_value = ",".join(finder_parts)

            params = {
                "onlyData": "true",
                "expand": self.EXPAND,
                "finder": finder_value,
            }

            url = f"{base_url}?{urllib.parse.urlencode(params, safe=',;')}"

            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed at offset={offset}: {exc}")
                break
            except ValueError as exc:
                self.record_error(f"could not parse JSON at offset={offset}: {exc}")
                break

            items = data.get("items", [])
            if not items:
                break

            search_result = items[0]
            total = search_result.get("TotalJobsCount", 0)
            requisitions = search_result.get("requisitionList", [])

            if not requisitions:
                break

            for req in requisitions:
                # ── Filter: US only ─────────────────────────────────────────
                if country_filter and req.get("PrimaryLocationCountry", "") != country_filter:
                    continue

                job_id = req.get("Id", "")
                if not job_id:
                    continue

                title = req.get("Title", "Unknown Title")
                department = req.get("JobFunction") or req.get("JobFamily") or "Unknown"
                location = req.get("PrimaryLocation", "Unknown")

                # Collect all locations (primary + secondary)
                locations = [location]
                for sec in req.get("secondaryLocations", []):
                    sec_name = sec.get("Name", "")
                    if sec_name and sec_name not in locations:
                        locations.append(sec_name)

                # Work site
                workplace = req.get("WorkplaceType", "") or ""
                work_site = "OnSite"
                if "remote" in workplace.lower():
                    work_site = "Remote"
                elif "hybrid" in workplace.lower():
                    work_site = "Hybrid"

                # Link
                parsed_url = urllib.parse.urlparse(base_url)
                link = f"https://{parsed_url.netloc}/hcmUI/CandidateExperience/en/sites/{site_number}/job/{job_id}"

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

            offset += limit
            if offset >= total:
                break

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
