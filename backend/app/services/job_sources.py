"""Authorized job-source integration architecture (no unauthorized scraping)."""
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, List
from urllib.parse import urlparse


class JobSourceProvider(ABC):
    """Interface for authorized job feeds and manual imports."""

    source_name: str = "manual"

    @abstractmethod
    def fetch_jobs(self, query: str = "", limit: int = 10) -> List[Dict[str, Any]]:
        raise NotImplementedError


class ManualLinkProvider(JobSourceProvider):
    """Safe built-in provider that normalizes user-supplied job links."""

    source_name = "manual_link"

    def parse_link(self, url: str) -> Dict[str, Any]:
        normalized = url.strip()
        parsed = urlparse(normalized)
        domain = parsed.netloc.replace("www.", "")
        slug_parts = [p for p in parsed.path.split("/") if p]
        inferred_title = slug_parts[-1].replace("-", " ").title() if slug_parts else "Imported Role"
        inferred_company = domain.split(".")[0].title() if domain else "Unknown Company"
        return {
            "source_name": self.source_name,
            "source_url": normalized,
            "company_name": inferred_company,
            "title": inferred_title,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
        }

    def fetch_jobs(self, query: str = "", limit: int = 10) -> List[Dict[str, Any]]:
        return []
