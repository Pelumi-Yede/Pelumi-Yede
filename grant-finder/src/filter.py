"""
Grant filtering and eligibility matching module.
"""
from typing import List
from datetime import datetime, timedelta
import re
from dateutil import parser as date_parser

from src.models import Grant
from src.config import Config


class GrantFilter:
    """Filters grants based on eligibility and relevance."""

    def __init__(self):
        self.eligibility_keywords = Config.ELIGIBILITY_KEYWORDS

    def filter_grants(self, grants: List[Grant]) -> List[Grant]:
        """
        Filter grants based on multiple criteria:
        1. Deadline has not passed
        2. Matches eligibility criteria for Vizible Africa
        3. Has minimum relevance score
        """
        print(f"\nFiltering {len(grants)} grants...")

        filtered_grants = []
        for grant in grants:
            # Calculate relevance score
            grant.relevance_score = self._calculate_relevance_score(grant)

            # Apply filters
            if not self._check_deadline(grant):
                continue

            if grant.relevance_score < 0.3:  # Minimum relevance threshold
                continue

            # Categorize the grant
            grant.categories = self._categorize_grant(grant)

            filtered_grants.append(grant)

        # Sort by relevance score (highest first)
        filtered_grants.sort(key=lambda g: g.relevance_score, reverse=True)

        print(f"Filtered to {len(filtered_grants)} relevant grants")
        return filtered_grants

    def _calculate_relevance_score(self, grant: Grant) -> float:
        """
        Calculate relevance score based on how well the grant matches
        Vizible Africa's profile.

        Score breakdown:
        - Women founders: 0.25
        - Canadian: 0.25
        - African/Nigerian: 0.25
        - Media/Journalism: 0.25
        """
        score = 0.0
        text = self._get_searchable_text(grant).lower()

        # Check each category
        categories = {
            'women': 0.25,
            'canadian': 0.25,
            'african': 0.25,
            'media': 0.25
        }

        for category, weight in categories.items():
            keywords = self.eligibility_keywords.get(category, [])
            if any(keyword.lower() in text for keyword in keywords):
                score += weight

        return score

    def _categorize_grant(self, grant: Grant) -> List[str]:
        """Determine which categories this grant falls into."""
        categories = []
        text = self._get_searchable_text(grant).lower()

        category_map = {
            'women': 'Women Founders',
            'canadian': 'Canadian',
            'african': 'African/Nigerian',
            'media': 'Media/Journalism'
        }

        for key, label in category_map.items():
            keywords = self.eligibility_keywords.get(key, [])
            if any(keyword.lower() in text for keyword in keywords):
                categories.append(label)

        # Determine grant size
        if grant.amount_min or grant.amount_max:
            avg_amount = (grant.amount_min or 0 + grant.amount_max or 0) / 2
            if avg_amount < 50000:
                categories.append('Small Grant (<$50k)')
            elif avg_amount < 250000:
                categories.append('Medium Grant ($50k-$250k)')
            else:
                categories.append('Large Grant ($250k+)')
        elif grant.amount:
            # Try to parse amount from text
            amount_nums = re.findall(r'\d+', grant.amount.replace(',', ''))
            if amount_nums:
                try:
                    amount = int(amount_nums[0])
                    if amount < 50000:
                        categories.append('Small Grant (<$50k)')
                    elif amount < 250000:
                        categories.append('Medium Grant ($50k-$250k)')
                    else:
                        categories.append('Large Grant ($250k+)')
                except:
                    pass

        # Check if it's global or regional
        if any(word in text for word in ['global', 'international', 'worldwide']):
            categories.append('Global')
        elif any(word in text for word in ['canada', 'canadian']):
            categories.append('Canada')
        elif any(word in text for word in ['africa', 'african', 'nigeria']):
            categories.append('Africa')

        return categories

    def _check_deadline(self, grant: Grant) -> bool:
        """
        Check if the grant deadline has not passed.
        Returns True if:
        - Deadline is in the future
        - Deadline is unknown (better to include than exclude)
        - It's a rolling deadline
        """
        if not grant.deadline and not grant.deadline_text:
            # No deadline info - include it
            return True

        deadline_text = (grant.deadline_text or grant.deadline or '').lower()

        # Check for rolling deadlines
        if any(word in deadline_text for word in ['rolling', 'ongoing', 'open']):
            return True

        # Try to parse the deadline
        try:
            if grant.deadline:
                # Already in ISO format
                deadline_date = datetime.fromisoformat(grant.deadline.replace('Z', '+00:00'))
            else:
                # Try to parse deadline_text
                deadline_date = date_parser.parse(grant.deadline_text)

            # Check if deadline is in the future
            now = datetime.now(deadline_date.tzinfo) if deadline_date.tzinfo else datetime.now()
            return deadline_date > now

        except Exception as e:
            # If we can't parse the deadline, include it to be safe
            # Better to include a potentially expired grant than miss a good one
            return True

    @staticmethod
    def _get_searchable_text(grant: Grant) -> str:
        """Get all searchable text from a grant."""
        parts = [
            grant.title,
            grant.organization,
            grant.description,
            ' '.join(grant.eligibility),
            ' '.join(grant.requirements),
            ' '.join(grant.focus_areas),
        ]
        return ' '.join(filter(None, parts))

    def enrich_grant_info(self, grant: Grant) -> Grant:
        """
        Enrich grant information by visiting the grant page
        and extracting more details.
        """
        try:
            import requests
            from bs4 import BeautifulSoup

            response = requests.get(grant.url, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract text content
            text = soup.get_text()

            # Try to find deadline if not present
            if not grant.deadline_text:
                deadline = self._find_deadline_in_text(text)
                if deadline:
                    grant.deadline_text = deadline

            # Try to find amount if not present
            if not grant.amount:
                amount = self._find_amount_in_text(text)
                if amount:
                    grant.amount = amount

            # Try to find eligibility criteria
            if not grant.eligibility:
                eligibility = self._find_eligibility_in_text(text)
                grant.eligibility = eligibility

            # Try to find requirements
            if not grant.requirements:
                requirements = self._find_requirements_in_text(text)
                grant.requirements = requirements

        except Exception as e:
            print(f"  Could not enrich grant {grant.title}: {e}")

        return grant

    @staticmethod
    def _find_deadline_in_text(text: str) -> str:
        """Find deadline in text."""
        patterns = [
            r'deadline[:\s]+([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'due[:\s]+([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'closes[:\s]+([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'submit by[:\s]+([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    @staticmethod
    def _find_amount_in_text(text: str) -> str:
        """Find funding amount in text."""
        patterns = [
            r'\$[\d,]+(?:,\d{3})*(?:\s*(?:-|to)\s*\$[\d,]+(?:,\d{3})*)?',
            r'up to \$[\d,]+(?:,\d{3})*',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)

        return None

    @staticmethod
    def _find_eligibility_in_text(text: str) -> List[str]:
        """Find eligibility criteria in text."""
        eligibility = []

        # Look for sections with "eligibility" or "who can apply"
        sections = re.split(r'\n+', text)
        in_eligibility_section = False

        for i, section in enumerate(sections):
            if re.search(r'eligibility|who can apply|requirements', section, re.IGNORECASE):
                in_eligibility_section = True
                continue

            if in_eligibility_section:
                # Extract bullet points or numbered items
                if section.strip().startswith(('•', '-', '*', '▪')) or re.match(r'^\d+\.', section.strip()):
                    eligibility.append(section.strip())

                # Stop at next major section
                if len(section.strip()) > 50 and ':' in section:
                    break

                if len(eligibility) >= 5:
                    break

        return eligibility[:5]

    @staticmethod
    def _find_requirements_in_text(text: str) -> List[str]:
        """Find application requirements in text."""
        requirements = []

        # Look for sections with "requirements" or "how to apply"
        sections = re.split(r'\n+', text)
        in_requirements_section = False

        for section in sections:
            if re.search(r'requirements|how to apply|application|documents', section, re.IGNORECASE):
                in_requirements_section = True
                continue

            if in_requirements_section:
                # Extract bullet points or numbered items
                if section.strip().startswith(('•', '-', '*', '▪')) or re.match(r'^\d+\.', section.strip()):
                    requirements.append(section.strip())

                # Stop at next major section
                if len(section.strip()) > 50 and ':' in section:
                    break

                if len(requirements) >= 5:
                    break

        return requirements[:5]
