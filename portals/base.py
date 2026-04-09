"""
portals/base.py — Abstract base class for all job portal fetchers.

Every portal integration must subclass BasePortalFetcher and implement fetch().
The fetch() method must return a list of normalized job dicts.

Normalized job dict schema:
{
    "portal":           str,   # company / portal name from config
    "id":               str,   # unique job ID within the portal
    "title":            str,   # job title
    "department":       str,   # department or team name
    "locations":        list,  # list of location strings
    "employment_type":  str,   # e.g. "Full Time", "Contractor", "Part Time"
    "work_site":        str,   # "Office", "Remote", "Hybrid"
    "link":             str,   # direct URL to the job posting (or "" if unavailable)
    "first_seen":       str,   # ISO-8601 timestamp when first discovered (set by tracker)
}
"""

from abc import ABC, abstractmethod


# ── Employment type label map (common across portals) ──────────────────────────
EMPLOYMENT_TYPE_LABELS = {
    "EmpTypeFullTime":  "Full Time",
    "EmpTypePartTime":  "Part Time",
    "EmpTypeContractor": "Contractor",
    "EmpTypeInternship": "Internship",
}

WORK_SITE_LABELS = {
    "SiteOffice": "Office",
    "SiteRemote": "Remote",
    "SiteHybrid": "Hybrid",
}


class BasePortalFetcher(ABC):
    """Abstract fetcher. Subclass this for each job portal."""

    # Default request timeout in seconds (can be overridden per-fetcher)
    TIMEOUT = 30

    def __init__(self, config: dict):
        """
        Args:
            config: One entry from config.PORTALS
        """
        self.config = config
        self.name = config.get("name", "Unknown")
        self.platform = config.get("platform", "unknown")
        self.company_slug = config.get("company_slug", "")
        self.api_url = config.get("api_url", "")
        self.default_payload = config.get("payload", {})
        self.link_template = config.get("job_link_template")
        self.headers = config.get("headers", {"Content-Type": "application/json"})
        self.errors: list[str] = []   # populated by fetchers when they catch errors

    def record_error(self, msg: str):
        """Record an error that occurred during fetching (for later logging)."""
        self.errors.append(msg)
        print(f"  [ERROR] {self.name}: {msg}")

    def build_link(self, job_id: str) -> str:
        """Build a direct URL to a job posting. Returns '' if no template is set."""
        if self.link_template:
            return self.link_template.format(job_id=job_id)
        return ""

    @abstractmethod
    def fetch(self) -> list[dict]:
        """Fetch all current job listings and return as normalized dicts."""
        raise NotImplementedError
