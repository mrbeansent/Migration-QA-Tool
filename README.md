# Migration QA Automation Tool

Automates the QA checklist for WordPress site migrations with SSH server checks and browser automation.

## Features

✅ **Automated Discovery:**
- **Smart site pinging** - Verifies site is online before starting
- **Automatic menu detection** - Discovers navigation links from the site
- **Common page detection** - Finds standard WordPress pages (blog, about, contact, etc.)
- WordPress & PHP version detection via SSH

✅ **Automated Checks:**
- Page loading and visual verification
- Console error detection
- Network request monitoring (404s, failed assets)
- Broken image detection
- Full-page screenshots
- Link validation

✅ **Interactive:**
- Prompts for SSH credentials (secure, no storage)
- Shows discovered URLs for confirmation
- Manual check confirmations
- Plain text report output for easy copy-paste

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Chromium (for Pyppeteer)

The first time you run the script, Pyppeteer will download Chromium automatically.
Alternatively, install it manually:

```bash
pyppeteer-install
```

## Usage

### Basic Usage

```bash
python3 migration_qa.py https://example.com
```

### Example Run

```bash
python3 migration_qa.py https://migratedsite.com
```

**The script will:**

1. **Ping the site** to verify it's accessible
2. **Prompt for SSH credentials** to check PHP/WP versions
3. **Auto-discover navigation links** by analyzing the site's menu structure
4. **Detect common WordPress pages** (blog, about, contact, services, etc.)
5. **Show discovered URLs** and ask for confirmation
6. **Run automated browser checks:**
   - Load each page
   - Capture screenshots
   - Monitor console errors
   - Check for missing assets
   - Verify images load correctly
7. **Prompt for manual verification:**
   - Account/Install match
   - URL mapping
   - Admin access
8. **Generate plain text report** ready to copy-paste

### Output

The script generates:

- **Plain text report** printed to console
- **Saved report file** in `qa_report_YYYYMMDD_HHMMSS.txt`
- **Screenshots** of each page checked

## SSH Connection

The script supports multiple SSH authentication methods:

1. **Password authentication** (enter when prompted)
2. **SSH key authentication** (press Enter at password prompt)

Default key path: `~/.ssh/id_rsa`

### Server Commands Used

The script runs these commands via SSH:

```bash
# PHP version
php -v

# WordPress version (tries multiple methods)
wp core version                    # WP-CLI
grep "wp_version" .../version.php  # Direct file check
```

## Customization

### Default URLs

Edit the `default_urls` list in `migration_qa.py`:

```python
default_urls = [
    f"{self.domain}",
    f"{self.domain}/about",
    f"{self.domain}/contact",
    f"{self.domain}/blog",
    f"{self.domain}/wp-admin"
]
```

### Agent Name

Change the agent name in the script:

```python
self.agent_name = "Amiel"  # Change to your name
```

### Check Criteria

Modify the checks dictionary to add/remove validation points.

## Troubleshooting

### SSH Connection Fails

- Verify hostname/IP is correct
- Check SSH port (script uses default 22)
- Confirm username and credentials
- Test manual SSH connection first: `ssh username@hostname`

### Browser Automation Issues

```bash
# Install Chromium manually
pyppeteer-install

# Or use system Chrome
# Edit script to use executablePath
```

### Permission Errors

```bash
chmod +x migration_qa.py
```

## Sample Output

### URL Discovery Phase
```
🔌 Checking site availability...
  ✅ Site is online (HTTP 200)
  📄 Page title: Example Site - Home

🔍 Discovering site navigation...
  ✅ Loaded: https://example.com
  🔎 Checking for common WordPress pages...
  📋 Found 12 total links

📌 Discovered Navigation Links:
  1. https://example.com/about
  2. https://example.com/services
  3. https://example.com/blog
  4. https://example.com/contact
  5. https://example.com/team
  ... and 7 more

Use these 12 discovered links? (y/n) [y]: y
✅ Will check 14 URLs
```

### Final Report
```
📝 Internal - Migration QA Report
Agent: Amiel

⚙️ Technical Verification
* WP Version: 6.4.2
* PHP Version: 8.1.27
* Migration Method: Plugin Success

🔗 QA Scope (URLs Checked)
* https://example.com
* https://example.com/about
* https://example.com/contact
...

✅ Quality Check Results

Checkpoint                 | Result | Description
--------------------------|--------|------------------------------------------
Account/Install Match     | Pass   | Matches Zendesk sidebar
Visuals & CSS            | Pass   | Images, layout, and styling
Missing Assets           | Pass   | Check Browser 'Network Tab'
Links & Navigation       | Pass   | Menus, buttons, 404 check
URL Mapping              | Pass   | No redirects to source
Admin Access             | Pass   | Can log into /wp-admin

➡️ Summary / Next Steps
* Overall Status: Ready for Final Macro
* Action Required: Proceed with final checks
```

## Tips

- Run from your local machine, not the server
- Keep SSH credentials secure (script doesn't store them)
- Review screenshots if visual checks fail
- Network errors list shows which assets are missing
- Console errors help debug JavaScript issues

## Requirements

- Python 3.7+
- SSH access to target server
- Internet connection for browser checks
- ~500MB disk space (for Chromium download)
