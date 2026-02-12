# Migration QA Tool Configuration (Optional)
# Copy this to config.py and customize as needed

# Your name/agent identifier
AGENT_NAME = "Amiel"

# Default migration method
DEFAULT_MIGRATION_METHOD = "Plugin Success"

# URL Discovery Settings
AUTO_DISCOVER_URLS = True  # Automatically discover navigation links
CHECK_COMMON_PAGES = True  # Check for common WP pages (blog, about, contact, etc.)
MAX_URLS_TO_CHECK = 20     # Limit number of URLs to prevent overwhelming checks

# Common pages to check (if CHECK_COMMON_PAGES is True)
COMMON_WP_PAGES = [
    '/blog', '/news', '/about', '/about-us',
    '/contact', '/contact-us', '/services',
    '/shop', '/portfolio', '/team', '/careers'
]

# Default URLs to check (relative paths will use the domain)
DEFAULT_URL_PATHS = [
    "",           # Homepage
    "/about",
    "/contact", 
    "/blog",
    "/services",
    "/wp-admin"
]

# Screenshot settings
SCREENSHOT_FULLPAGE = True
SCREENSHOT_FORMAT = "png"  # png or jpeg

# Browser settings
BROWSER_HEADLESS = True
BROWSER_TIMEOUT = 30000  # milliseconds

# Report settings
REPORT_SHOW_ALL_ERRORS = False  # True = show all errors, False = limit to 5
REPORT_INCLUDE_TIMESTAMPS = True

# SSH settings
SSH_DEFAULT_PORT = 22
SSH_TIMEOUT = 10  # seconds

# Additional checks (coming soon)
CHECK_MOBILE_RESPONSIVE = False
CHECK_SSL_CERTIFICATE = False
RUN_LIGHTHOUSE_AUDIT = False
