"""
Data models for the Grant Finder system.
"""
from typing import List, Optional
from datetime import datetime
import hashlib
import json


class Grant:
    """Represents a grant opportunity."""

    def __init__(
        self,
        title: str,
        organization: str,
        url: str,
        deadline: Optional[str] = None,
        deadline_text: Optional[str] = None,
        amount: Optional[str] = None,
        amount_min: Optional[float] = None,
        amount_max: Optional[float] = None,
        currency: str = "USD",
        eligibility: Optional[List[str]] = None,
        requirements: Optional[List[str]] = None,
        description: Optional[str] = None,
        application_url: Optional[str] = None,
        categories: Optional[List[str]] = None,
        focus_areas: Optional[List[str]] = None,
        source: Optional[str] = None,
        relevance_score: float = 0.0
    ):
        self.title = title
        self.organization = organization
        self.url = url
        self.deadline = deadline
        self.deadline_text = deadline_text or deadline
        self.amount = amount
        self.amount_min = amount_min
        self.amount_max = amount_max
        self.currency = currency
        self.eligibility = eligibility or []
        self.requirements = requirements or []
        self.description = description or ""
        self.application_url = application_url or url
        self.categories = categories or []
        self.focus_areas = focus_areas or []
        self.source = source
        self.relevance_score = relevance_score
        self.found_date = datetime.now().isoformat()
        self.id = self._generate_id()

    def _generate_id(self) -> str:
        """Generate a unique ID for this grant."""
        unique_string = f"{self.title}|{self.organization}|{self.url}"
        return hashlib.md5(unique_string.encode()).hexdigest()

    def to_dict(self) -> dict:
        """Convert grant to dictionary."""
        return {
            'id': self.id,
            'title': self.title,
            'organization': self.organization,
            'url': self.url,
            'deadline': self.deadline,
            'deadline_text': self.deadline_text,
            'amount': self.amount,
            'amount_min': self.amount_min,
            'amount_max': self.amount_max,
            'currency': self.currency,
            'eligibility': self.eligibility,
            'requirements': self.requirements,
            'description': self.description,
            'application_url': self.application_url,
            'categories': self.categories,
            'focus_areas': self.focus_areas,
            'found_date': self.found_date,
            'source': self.source,
            'relevance_score': self.relevance_score
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Grant':
        """Create Grant from dictionary."""
        grant = cls(
            title=data['title'],
            organization=data['organization'],
            url=data['url'],
            deadline=data.get('deadline'),
            deadline_text=data.get('deadline_text'),
            amount=data.get('amount'),
            amount_min=data.get('amount_min'),
            amount_max=data.get('amount_max'),
            currency=data.get('currency', 'USD'),
            eligibility=data.get('eligibility', []),
            requirements=data.get('requirements', []),
            description=data.get('description', ''),
            application_url=data.get('application_url'),
            categories=data.get('categories', []),
            focus_areas=data.get('focus_areas', []),
            source=data.get('source'),
            relevance_score=data.get('relevance_score', 0.0)
        )
        if 'found_date' in data:
            grant.found_date = data['found_date']
        return grant

    def __repr__(self) -> str:
        return f"Grant(title='{self.title}', org='{self.organization}', deadline='{self.deadline_text}')"


class GrantHistory:
    """Manages the history of sent grants."""

    def __init__(self):
        self.version = "1.0"
        self.last_updated = datetime.now().isoformat()
        self.total_grants_sent = 0
        self.grants_history = []
        self.execution_log = []

    def add_grant(self, grant: Grant, sent_date: str = None):
        """Add a grant to the history."""
        if sent_date is None:
            sent_date = datetime.now().date().isoformat()

        self.grants_history.append({
            'id': grant.id,
            'title': grant.title,
            'organization': grant.organization,
            'sent_date': sent_date,
            'deadline': grant.deadline
        })
        self.total_grants_sent += 1
        self.last_updated = datetime.now().isoformat()

    def add_execution_log(self, grants_found: int, grants_filtered: int,
                         grants_sent: int, execution_time: float, status: str):
        """Add an execution log entry."""
        self.execution_log.append({
            'date': datetime.now().isoformat(),
            'grants_found': grants_found,
            'grants_filtered': grants_filtered,
            'grants_sent': grants_sent,
            'execution_time_seconds': round(execution_time, 2),
            'status': status
        })
        # Keep only last 52 weeks of logs
        if len(self.execution_log) > 52:
            self.execution_log = self.execution_log[-52:]

    def has_grant(self, grant_id: str) -> bool:
        """Check if a grant has been sent before."""
        return any(g['id'] == grant_id for g in self.grants_history)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'version': self.version,
            'last_updated': self.last_updated,
            'total_grants_sent': self.total_grants_sent,
            'grants_history': self.grants_history,
            'execution_log': self.execution_log
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'GrantHistory':
        """Create from dictionary."""
        history = cls()
        history.version = data.get('version', '1.0')
        history.last_updated = data.get('last_updated', datetime.now().isoformat())
        history.total_grants_sent = data.get('total_grants_sent', 0)
        history.grants_history = data.get('grants_history', [])
        history.execution_log = data.get('execution_log', [])
        return history
