"""
Web search and scraping module for finding grants.
"""
import requests
import time
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from urllib.parse import quote_plus, urlparse
import re
from datetime import datetime

from src.models import Grant
from src.config import Config


class GrantSearcher:
    """Searches for grants across the web."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })

    def search_all(self) -> List[Grant]:
        """Perform comprehensive grant search."""
        print("Starting comprehensive grant search...")
        all_grants = []

        # Method 1: Web search using queries
        print("\n[1/3] Performing web searches...")
        search_results = self._perform_web_searches()
        all_grants.extend(search_results)
        print(f"  Found {len(search_results)} grants from web searches")

        # Method 2: Scrape known grant sources
        print("\n[2/3] Scraping known grant sources...")
        scraped_results = self._scrape_known_sources()
        all_grants.extend(scraped_results)
        print(f"  Found {len(scraped_results)} grants from known sources")

        # Method 3: Search grant databases (if we have APIs)
        print("\n[3/3] Searching grant databases...")
        database_results = self._search_grant_databases()
        all_grants.extend(database_results)
        print(f"  Found {len(database_results)} grants from databases")

        # Remove duplicates based on URL
        unique_grants = self._deduplicate_grants(all_grants)
        print(f"\nTotal unique grants found: {len(unique_grants)}")

        return unique_grants

    def _perform_web_searches(self) -> List[Grant]:
        """Perform web searches using various queries."""
        grants = []

        # Use Google Custom Search API if available
        if Config.GOOGLE_API_KEY and Config.GOOGLE_SEARCH_ENGINE_ID:
            for query in Config.SEARCH_QUERIES[:10]:  # Limit to avoid quota
                try:
                    results = self._google_search(query)
                    grants.extend(results)
                    time.sleep(Config.RATE_LIMIT_DELAY)
                except Exception as e:
                    print(f"  Error searching '{query[:50]}...': {e}")
        else:
            # Fallback: Use DuckDuckGo HTML scraping (no API key needed)
            print("  Note: Google API not configured, using DuckDuckGo fallback")
            for query in Config.SEARCH_QUERIES[:5]:  # Limit for fallback
                try:
                    results = self._duckduckgo_search(query)
                    grants.extend(results)
                    time.sleep(Config.RATE_LIMIT_DELAY)
                except Exception as e:
                    print(f"  Error searching '{query[:50]}...': {e}")

        return grants

    def _google_search(self, query: str) -> List[Grant]:
        """Search using Google Custom Search API."""
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            'key': Config.GOOGLE_API_KEY,
            'cx': Config.GOOGLE_SEARCH_ENGINE_ID,
            'q': query,
            'num': 10
        }

        try:
            response = requests.get(url, params=params, timeout=Config.REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()

            grants = []
            for item in data.get('items', []):
                grant = self._extract_grant_from_search_result(
                    title=item.get('title', ''),
                    url=item.get('link', ''),
                    snippet=item.get('snippet', ''),
                    source='google_search'
                )
                if grant:
                    grants.append(grant)

            return grants
        except Exception as e:
            print(f"  Google search error: {e}")
            return []

    def _duckduckgo_search(self, query: str) -> List[Grant]:
        """Search using DuckDuckGo HTML scraping (fallback)."""
        url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"

        try:
            response = self.session.get(url, timeout=Config.REQUEST_TIMEOUT)
            soup = BeautifulSoup(response.text, 'html.parser')

            grants = []
            results = soup.find_all('div', class_='result')[:10]  # Top 10 results

            for result in results:
                title_elem = result.find('a', class_='result__a')
                snippet_elem = result.find('a', class_='result__snippet')

                if title_elem and snippet_elem:
                    grant = self._extract_grant_from_search_result(
                        title=title_elem.get_text(strip=True),
                        url=title_elem.get('href', ''),
                        snippet=snippet_elem.get_text(strip=True),
                        source='duckduckgo_search'
                    )
                    if grant:
                        grants.append(grant)

            return grants
        except Exception as e:
            print(f"  DuckDuckGo search error: {e}")
            return []

    def _extract_grant_from_search_result(self, title: str, url: str,
                                          snippet: str, source: str) -> Optional[Grant]:
        """Extract grant information from a search result."""
        # Basic filtering - must look like a grant opportunity
        grant_indicators = ['grant', 'funding', 'award', 'fellowship', 'prize', 'fund']
        if not any(indicator in title.lower() or indicator in snippet.lower()
                   for indicator in grant_indicators):
            return None

        # Extract organization from URL or title
        organization = self._extract_organization(url, title)

        # Try to extract deadline and amount from snippet
        deadline_text = self._extract_deadline_from_text(snippet)
        amount = self._extract_amount_from_text(snippet)

        return Grant(
            title=title,
            organization=organization,
            url=url,
            description=snippet,
            deadline_text=deadline_text,
            amount=amount,
            source=source
        )

    def _scrape_known_sources(self) -> List[Grant]:
        """Scrape known grant sources directly."""
        grants = []

        for source in Config.GRANT_SOURCES:
            try:
                print(f"  Scraping {source['name']}...")
                source_grants = self._scrape_grant_page(source['url'], source['name'])
                grants.extend(source_grants)
                time.sleep(Config.RATE_LIMIT_DELAY)
            except Exception as e:
                print(f"    Error scraping {source['name']}: {e}")

        return grants

    def _scrape_grant_page(self, url: str, organization: str) -> List[Grant]:
        """Scrape a single grant page."""
        try:
            response = self.session.get(url, timeout=Config.REQUEST_TIMEOUT)
            soup = BeautifulSoup(response.text, 'html.parser')

            grants = []

            # Look for grant-related links and headings
            # This is a generic scraper - adapt based on site structure
            grant_links = []

            # Find links containing grant keywords
            for link in soup.find_all('a', href=True):
                text = link.get_text(strip=True).lower()
                if any(word in text for word in ['grant', 'apply', 'funding', 'opportunity']):
                    href = link['href']
                    if not href.startswith('http'):
                        # Make absolute URL
                        from urllib.parse import urljoin
                        href = urljoin(url, href)
                    grant_links.append({
                        'title': link.get_text(strip=True),
                        'url': href
                    })

            # Create grant objects
            for link in grant_links[:5]:  # Limit per source
                grant = Grant(
                    title=link['title'],
                    organization=organization,
                    url=link['url'],
                    source=f'direct_scrape:{organization}'
                )
                grants.append(grant)

            return grants

        except Exception as e:
            print(f"    Error: {e}")
            return []

    def _search_grant_databases(self) -> List[Grant]:
        """Search structured grant databases."""
        grants = []

        # GrantWatch API (if we had access)
        # Candid API (if we had access)
        # For now, we'll use web scraping of public grant databases

        # Example: Search GrantWatch public pages
        try:
            # This would need to be customized based on actual database structure
            pass
        except Exception as e:
            print(f"  Database search error: {e}")

        return grants

    def _deduplicate_grants(self, grants: List[Grant]) -> List[Grant]:
        """Remove duplicate grants based on URL."""
        seen_urls = set()
        unique_grants = []

        for grant in grants:
            # Normalize URL for comparison
            normalized_url = self._normalize_url(grant.url)
            if normalized_url not in seen_urls:
                seen_urls.add(normalized_url)
                unique_grants.append(grant)

        return unique_grants

    @staticmethod
    def _normalize_url(url: str) -> str:
        """Normalize URL for comparison."""
        # Remove trailing slashes, fragments, and query params
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip('/')

    @staticmethod
    def _extract_organization(url: str, title: str) -> str:
        """Extract organization name from URL or title."""
        # Try to get from URL domain
        try:
            domain = urlparse(url).netloc
            # Remove www. and get main domain
            domain = domain.replace('www.', '').split('.')[0]
            return domain.title()
        except:
            # Fallback to first few words of title
            return ' '.join(title.split()[:3])

    @staticmethod
    def _extract_deadline_from_text(text: str) -> Optional[str]:
        """Extract deadline date from text."""
        # Look for date patterns
        patterns = [
            r'deadline[:\s]+([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'due[:\s]+([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'closes[:\s]+([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',  # General date pattern
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    @staticmethod
    def _extract_amount_from_text(text: str) -> Optional[str]:
        """Extract funding amount from text."""
        # Look for money patterns
        patterns = [
            r'\$[\d,]+(?:,\d{3})*(?:\s*-\s*\$[\d,]+(?:,\d{3})*)?',
            r'[\d,]+(?:,\d{3})*\s*(?:USD|CAD|dollars?)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)

        return None
