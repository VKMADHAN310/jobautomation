"""
portals/talentbrew.py — Fetcher for TalentBrew / Radancy job boards (e.g. Intuit)

TalentBrew boards expose a search-jobs/results endpoint returning JSON with
an HTML `results` field.  Pagination uses CurrentPage=1, 2, …

    GET https://jobs.intuit.com/search-jobs/results?CurrentPage=1&RecordsPerPage=100&...

To configure in config.py:
    "platform": "talentbrew",
    "api_url": "https://jobs.intuit.com/search-jobs/results",
    "company_slug": "intuit",
    "payload": {                         # query-string params
        "ActiveFacetID": "6252001",      # country filter
        "RecordsPerPage": 100,
        "FacetFilters[0].ID": "6252001",
        "FacetFilters[0].FacetType": 2,
        "FacetFilters[0].Count": 1000,
        "FacetFilters[0].Display": "United States",
        "FacetFilters[0].IsApplied": "true",
    }
"""

import html
import re
import urllib.parse

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class TalentBrewFetcher(BasePortalFetcher):
    """Fetcher for TalentBrew / Radancy career sites."""

    def fetch(self) -> list[dict]:
        base_url = self.api_url
        if not base_url:
            return []

        self.headers = {
            "Accept": "*/*",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/145.0.0.0 Safari/537.36"
            ),
            "X-Requested-With": "XMLHttpRequest",
        }

        payload = self.config.get("payload", {})
        params = dict(payload)  # shallow copy

        jobs = []
        page = 1
        total_pages = None  # extracted from first response

        while True:
            params["CurrentPage"] = page
            query_string = urllib.parse.urlencode(params, doseq=True)
            url = f"{base_url}?{query_string}"

            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed on page {page}: {exc}")
                break
            except ValueError as exc:
                self.record_error(f"could not parse JSON: {exc}")
                break

            results_html = data.get("results", "")
            if not results_html:
                break

            # ── Extract total pages from the first response ─────────────────
            if total_pages is None:
                tp_match = re.search(
                    r'data-total-pages="(\d+)"', results_html
                )
                if tp_match:
                    total_pages = int(tp_match.group(1))

            # Derive the site base URL for building links
            parsed = urllib.parse.urlparse(base_url)
            site_base = f"{parsed.scheme}://{parsed.netloc}"

            # ── Match ALL job <li> blocks ───────────────────────────────────
            # Use [^"]+ instead of \d+ so non-numeric IDs aren't silently
            # dropped (e.g. data-remote="Internship").
            job_blocks = re.findall(
                r'<li[^>]*data-(?:remote|id)="([^"]+)"([^>]*)>(.*?)</li>',
                results_html,
                re.DOTALL,
            )

            if not job_blocks:
                break

            for job_id, li_attrs, block in job_blocks:
                # Title & link
                link_match = re.search(
                    r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                    block,
                    re.DOTALL,
                )
                title = "Unknown Title"
                link = ""
                if link_match:
                    href = link_match.group(1).strip()
                    link = href if href.startswith("http") else f"{site_base}{href}"
                    raw_title = link_match.group(2).strip()
                    title = html.unescape(re.sub(r'<[^>]+>', '', raw_title)).strip()

                # Category / Department — from data-category attribute on <li>
                cat_match = re.search(r"data-category=['\"]([^'\"]+)['\"]", li_attrs)
                department = html.unescape(cat_match.group(1)).strip() if cat_match else "Unknown"

                # Location
                loc_match = re.search(
                    r'<span[^>]*class="[^"]*job-location[^"]*"[^>]*>(.*?)</span>',
                    block,
                    re.DOTALL,
                )
                location_str = "Unknown"
                if loc_match:
                    location_str = html.unescape(
                        re.sub(r'<[^>]+>', '', loc_match.group(1))
                    ).strip()

                work_site = "OnSite"
                if "remote" in location_str.lower():
                    work_site = "Remote"
                elif "hybrid" in location_str.lower():
                    work_site = "Hybrid"

                jobs.append({
                    "portal":          self.name,
                    "id":              str(job_id),
                    "title":           title,
                    "department":      department,
                    "locations":       [location_str],
                    "employment_type": "Unknown",
                    "work_site":       work_site,
                    "link":            link,
                    "first_seen":      "",
                })

            # ── Pagination: use data-total-pages if available ───────────────
            if total_pages is not None and page >= total_pages:
                break

            page += 1

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
