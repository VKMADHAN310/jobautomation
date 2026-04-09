"""
portals/gem.py — Generic fetcher for companies using the Gem job board platform.

Gem uses a GraphQL API:
    POST https://jobs.gem.com/api/public/graphql/batch

To fetch jobs, we send a batch request with the `JobBoardList` operation.
The company slug is passed as the `boardId` variable.

To add a new Gem company, add a config entry in config.py with:
    "platform": "gem",
    "company_slug": "<boardId>",  # e.g., "multiscale-ai"
"""

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class GemFetcher(BasePortalFetcher):
    """Generic Gem job board fetcher via their public GraphQL API."""

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        url = self.api_url or "https://jobs.gem.com/api/public/graphql/batch"

        # The GraphQL query used by Gem's frontend
        query = '''query JobBoardList($boardId: String!) {
          oatsExternalJobPostings(boardId: $boardId) {
            jobPostings {
              id
              extId
              title
              locations {
                name
              }
              job {
                department { name }
                locationType
                employmentType
              }
            }
          }
        }'''

        payload = [
            {
                "operationName": "JobBoardList",
                "variables": {"boardId": company_slug},
                "query": query,
            }
        ]

        if not self.headers:
            self.headers = {
                "Accept": "*/*",
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
            }

        try:
            resp = requests.post(url, json=payload, headers=self.headers, timeout=self.TIMEOUT)
            resp.raise_for_status()
            data_list = resp.json()
        except requests.RequestException as exc:
            self.record_error(f"request failed: {exc}")
            return []

        jobs = []

        # Find the result of the JobBoardList operation in the batch response
        board_data = {}
        for res in data_list:
            if "oatsExternalJobPostings" in res.get("data", {}):
                board_data = res["data"]["oatsExternalJobPostings"]
                break
        
        if not board_data:
            self.record_error(f"could not parse job data from GraphQL response")
            return []

        postings = board_data.get("jobPostings", [])

        for posting in postings:
            job_id = posting.get("extId", "")
            if not job_id:
                continue

            title = posting.get("title", "")
            
            # Locations
            locations = [loc.get("name") for loc in posting.get("locations", []) if loc.get("name")]
            
            # Job details
            job_info = posting.get("job", {})
            
            # Department
            department = ""
            if job_info.get("department"):
                department = job_info["department"].get("name", "")
                
            # Employment Type
            emp_type = job_info.get("employmentType", "Unknown").replace("_", " ").title()
            
            # Work site
            work_site = job_info.get("locationType", "Unknown").replace("_", " ").title()

            # Build direct link
            # E.g. https://jobs.gem.com/multiscale-ai/job/extId
            link = f"https://jobs.gem.com/{company_slug}/job/{job_id}"

            jobs.append({
                "portal":          self.name,
                "id":              job_id,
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
