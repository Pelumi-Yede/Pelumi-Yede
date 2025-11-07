"""
Storage management for grant history.
"""
import json
import os
from typing import List
from src.models import Grant, GrantHistory
from src.config import Config


class GrantStorage:
    """Manages persistent storage of grant history."""

    def __init__(self, history_file: str = None):
        self.history_file = history_file or Config.HISTORY_FILE
        self.history = self._load_history()

    def _ensure_data_dir(self):
        """Ensure the data directory exists."""
        os.makedirs(Config.DATA_DIR, exist_ok=True)

    def _load_history(self) -> GrantHistory:
        """Load grant history from file."""
        self._ensure_data_dir()

        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return GrantHistory.from_dict(data)
            except Exception as e:
                print(f"Warning: Could not load history file: {e}")
                print("Starting with empty history.")

        return GrantHistory()

    def save_history(self) -> bool:
        """Save grant history to file."""
        try:
            self._ensure_data_dir()
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving history: {e}")
            return False

    def has_been_sent(self, grant: Grant) -> bool:
        """Check if a grant has been sent before."""
        return self.history.has_grant(grant.id)

    def filter_new_grants(self, grants: List[Grant]) -> List[Grant]:
        """Filter out grants that have been sent before."""
        new_grants = [g for g in grants if not self.has_been_sent(g)]
        print(f"Filtered {len(grants)} grants -> {len(new_grants)} new grants")
        return new_grants

    def mark_as_sent(self, grants: List[Grant]):
        """Mark grants as sent."""
        for grant in grants:
            self.history.add_grant(grant)

    def log_execution(self, grants_found: int, grants_filtered: int,
                     grants_sent: int, execution_time: float, status: str = "success"):
        """Log execution details."""
        self.history.add_execution_log(
            grants_found=grants_found,
            grants_filtered=grants_filtered,
            grants_sent=grants_sent,
            execution_time=execution_time,
            status=status
        )

    def get_statistics(self) -> dict:
        """Get statistics about grant history."""
        return {
            'total_grants_sent': self.history.total_grants_sent,
            'total_executions': len(self.history.execution_log),
            'last_updated': self.history.last_updated
        }
