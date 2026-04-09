"""
portals/ea.py — Custom fetcher for Electronic Arts (EA)

EA uses a server-side rendered HTML portal. We fetch the HTML and parse it using BeautifulSoup.
Pagination is controlled by `jobOffset` appended to the URL.
"""

from bs4 import BeautifulSoup
from portals.stealth_http import stealth_requests as requests
from portals.base import BasePortalFetcher

class EAFetcher(BasePortalFetcher):
    """Custom fetcher for Electronic Arts (jobs.ea.com)"""

    def fetch(self) -> list[dict]:
        base_url = self.api_url
        if not base_url:
            return []

        # Ensure base_url has trailing '&' or '?' for appending jobOffset
        if '?' not in base_url:
            base_url += '?'
        elif not base_url.endswith('&') and not base_url.endswith('?'):
            base_url += '&'

        jobs = []
        offset = 0
        limit = 20

        while True:
            # Build paginated URL
            tag = f"jobRecordsPerPage={limit}&jobOffset={offset}"
            # Avoid duplicate jobRecordsPerPage if user already supplied it
            if "jobRecordsPerPage" in base_url:
                url = f"{base_url}jobOffset={offset}"
            else:
                url = f"{base_url}{tag}"

            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
            except requests.RequestException as exc:
                self.record_error(f"Request failed at offset {offset}: {exc}")
                break

            soup = BeautifulSoup(resp.text, 'html.parser')
            articles = soup.find_all('article', class_='article--result')
            
            if not articles:
                break

            for article in articles:
                title_link = article.find('a', class_='link_result')
                if not title_link:
                    continue
                
                title = title_link.get_text(strip=True)
                link = title_link.get('href')
                
                # Default "id" to the end of the link (e.g. /213631)
                job_id = link.rstrip('/').split('/')[-1] if link else "Unknown"

                # Parse extra spans for location, id, dept
                locations = ["Unknown"]
                department = "Unknown"
                employment_type = "Unknown"
                
                loc_span = article.find('span', class_='list-item-location')
                if loc_span:
                    locations = [loc_span.get_text(strip=True)]
                    
                worker_span = article.find('span', class_='list-item-workerType')
                if worker_span:
                    employment_type = worker_span.get_text(strip=True)
                    
                dept_span = article.find('span', class_='list-item-department')
                if dept_span:
                    department = dept_span.get_text(strip=True)
                    
                id_span = article.find('span', class_='list-item-id')
                if id_span:
                    raw_id = id_span.get_text(strip=True).replace("Role ID", "").strip()
                    if raw_id:
                        job_id = raw_id

                jobs.append({
                    "portal": self.name,
                    "id": str(job_id),
                    "title": title,
                    "department": department,
                    "locations": locations,
                    "employment_type": employment_type,
                    "work_site": "Unknown",
                    "link": link,
                    "first_seen": "",
                    "posting_date": ""  # EA HTML doesn't seem to expose exact posting date natively
                })

            if len(articles) < limit:
                break
                
            offset += limit

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
