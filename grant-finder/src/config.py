"""
Configuration management for the Grant Finder system.
"""
import os
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Central configuration class."""

    # Email Configuration
    SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY')
    GMAIL_USER = os.getenv('GMAIL_USER')
    GMAIL_APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD')
    RECIPIENT_EMAIL = os.getenv('RECIPIENT_EMAIL', 'pelumiyede@gmail.com')
    EMAIL_METHOD = os.getenv('EMAIL_METHOD', 'sendgrid')

    # Search API Keys
    GOOGLE_API_KEY = os.getenv('GOOGLE_CUSTOM_SEARCH_API_KEY')
    GOOGLE_SEARCH_ENGINE_ID = os.getenv('GOOGLE_CUSTOM_SEARCH_ENGINE_ID')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

    # System Configuration
    DRY_RUN = os.getenv('DRY_RUN', 'false').lower() == 'true'
    DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    HISTORY_FILE = os.path.join(DATA_DIR, 'grant_history.json')

    # Vizible Africa Eligibility Criteria
    ELIGIBILITY_KEYWORDS = {
        'women': [
            'women', 'woman', 'female', 'she', 'her', 'gender',
            'women-owned', 'women-led', 'woman-owned', 'woman-led',
            'gender diversity', 'women founders', 'women entrepreneurs'
        ],
        'canadian': [
            'canada', 'canadian', 'ontario', 'quebec', 'toronto',
            'vancouver', 'montreal', 'north america'
        ],
        'african': [
            'africa', 'african', 'nigeria', 'nigerian', 'kenya',
            'ghana', 'south africa', 'diaspora', 'bipoc', 'black',
            'emerging markets', 'developing countries'
        ],
        'media': [
            'media', 'journalism', 'journalist', 'news', 'publication',
            'publisher', 'content', 'storytelling', 'narrative',
            'podcast', 'video', 'digital media', 'online media',
            'independent media', 'newsletter', 'magazine'
        ]
    }

    # Grant Search Queries
    SEARCH_QUERIES = [
        # Women + Media
        "grants for women founders media 2024 2025",
        "funding women owned journalism companies",
        "women media entrepreneurs grants",
        "female journalists funding opportunities",
        "grants women-led media startups",

        # Canadian
        "Canadian media startup grants 2024 2025",
        "Canada journalism funding opportunities",
        "Canadian content creator grants",
        "media grants Canada",

        # African/Nigerian
        "African media founders grants funding",
        "Nigerian journalism grants",
        "Africa media innovation funding",
        "grants for African storytellers",
        "diaspora media funding",

        # Media specific
        "small media grants independent publishers",
        "micro grants content creators",
        "journalism innovation grants",
        "digital media startup funding",
        "podcast production grants",
        "video journalism funding",

        # Specific organizations
        "Google News Initiative grants",
        "Knight Foundation journalism grants",
        "Meta Journalism Project funding",
        "Pulitzer Center grants",

        # Diversity focused
        "BIPOC women media journalism grants",
        "diversity in media funding",
        "underrepresented voices journalism grants",
        "emerging media voices grants",
    ]

    # Known Grant Sources (to scrape directly)
    GRANT_SOURCES = [
        # Media-Specific
        {
            'name': 'Google News Initiative',
            'url': 'https://newsinitiative.withgoogle.com/funding',
            'type': 'media'
        },
        {
            'name': 'Knight Foundation',
            'url': 'https://knightfoundation.org/apply/',
            'type': 'media'
        },
        {
            'name': 'Meta Journalism Project',
            'url': 'https://www.facebook.com/journalismproject/programs',
            'type': 'media'
        },
        {
            'name': 'Solutions Journalism Network',
            'url': 'https://www.solutionsjournalism.org/grants',
            'type': 'media'
        },
        {
            'name': 'Pulitzer Center',
            'url': 'https://pulitzercenter.org/grants',
            'type': 'media'
        },

        # Women Founders
        {
            'name': 'Amber Grant',
            'url': 'https://ambergrantsforwomen.com/',
            'type': 'women'
        },
        {
            'name': 'Cartier Women\'s Initiative',
            'url': 'https://www.cartierwomensinitiative.com/',
            'type': 'women'
        },

        # Canadian
        {
            'name': 'Canada Media Fund',
            'url': 'https://cmf-fmc.ca/',
            'type': 'canadian'
        },

        # African/Nigerian
        {
            'name': 'Africa No Filter',
            'url': 'https://africanofilter.org/',
            'type': 'african'
        },
        {
            'name': 'Tony Elumelu Foundation',
            'url': 'https://www.tonyelumelufoundation.org/',
            'type': 'african'
        },

        # Grant Databases
        {
            'name': 'GrantWatch',
            'url': 'https://www.grantwatch.com/',
            'type': 'database'
        },
    ]

    # Request Settings
    REQUEST_TIMEOUT = 30
    MAX_RETRIES = 3
    RATE_LIMIT_DELAY = 2  # seconds between requests

    @classmethod
    def validate(cls) -> bool:
        """Validate that required configuration is present."""
        errors = []

        if cls.EMAIL_METHOD == 'sendgrid' and not cls.SENDGRID_API_KEY:
            errors.append("SENDGRID_API_KEY is required when EMAIL_METHOD=sendgrid")

        if cls.EMAIL_METHOD == 'gmail_smtp':
            if not cls.GMAIL_USER:
                errors.append("GMAIL_USER is required when EMAIL_METHOD=gmail_smtp")
            if not cls.GMAIL_APP_PASSWORD:
                errors.append("GMAIL_APP_PASSWORD is required when EMAIL_METHOD=gmail_smtp")

        if not cls.RECIPIENT_EMAIL:
            errors.append("RECIPIENT_EMAIL is required")

        if errors:
            for error in errors:
                print(f"Configuration Error: {error}")
            return False

        return True
