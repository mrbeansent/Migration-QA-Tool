#!/usr/bin/env python3
"""
Migration QA Automation Tool
Automates the QA checklist for WordPress site migrations
"""

import asyncio
import getpass
import sys
from datetime import datetime
from urllib.parse import urlparse
import paramiko
from pyppeteer import launch
import re


class MigrationQA:
    def __init__(self, domain):
        self.domain = domain.rstrip('/')
        self.agent_name = "Amiel"
        self.results = {
            'wp_version': 'N/A',
            'php_version': 'N/A',
            'migration_method': 'Plugin Success',
            'urls_checked': [],
            'checks': {
                'account_match': {'status': 'Pass', 'notes': ''},
                'visuals_css': {'status': 'Pass', 'notes': ''},
                'missing_assets': {'status': 'Pass', 'notes': ''},
                'links_nav': {'status': 'Pass', 'notes': ''},
                'url_mapping': {'status': 'Pass', 'notes': ''},
                'admin_access': {'status': 'Pass', 'notes': ''}
            },
            'screenshots': [],
            'console_errors': [],
            'network_errors': [],
            'broken_links': []
        }
    
    def get_ssh_credentials(self):
        """Prompt user for SSH credentials"""
        print("\n🔐 SSH Credentials Required")
        print("=" * 50)
        
        hostname = input(f"SSH Host [{self.domain}]: ").strip() or self.domain
        username = input("SSH Username: ").strip()
        password = getpass.getpass("SSH Password (or press Enter for key auth): ")
        
        if not password:
            key_path = input("SSH Key Path [~/.ssh/id_rsa]: ").strip() or "~/.ssh/id_rsa"
            return hostname, username, None, key_path
        
        return hostname, username, password, None
    
    async def check_site_availability(self):
        """Ping the site to verify it's accessible before running checks"""
        print(f"\n🔌 Checking site availability...")
        
        try:
            browser = await launch({
                'headless': True,
                'args': ['--no-sandbox', '--disable-setuid-sandbox']
            })
            page = await browser.newPage()
            
            # Try to load the homepage
            response = await page.goto(self.domain, {'waitUntil': 'networkidle2', 'timeout': 15000})
            
            if response:
                status = response.status
                if status == 200:
                    print(f"  ✅ Site is online (HTTP {status})")
                    
                    # Get basic page info
                    title = await page.title()
                    print(f"  📄 Page title: {title}")
                    
                    await browser.close()
                    return True, browser
                else:
                    print(f"  ⚠️  Site returned HTTP {status}")
                    await browser.close()
                    
                    continue_anyway = input("Continue with QA anyway? (y/n) [n]: ").strip().lower()
                    if continue_anyway == 'y':
                        return True, None
                    return False, None
            else:
                print(f"  ❌ Could not connect to site")
                await browser.close()
                return False, None
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            if 'browser' in locals():
                await browser.close()
            
            continue_anyway = input("Site may be down. Continue with QA anyway? (y/n) [n]: ").strip().lower()
            if continue_anyway == 'y':
                return True, None
            return False, None
    
    def check_server_versions(self):
        """Connect via SSH and get WordPress & PHP versions"""
        print("\n🔧 Checking Server Versions...")
        
        try:
            hostname, username, password, key_path = self.get_ssh_credentials()
            
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # Connect with password or key
            if password:
                ssh.connect(hostname, username=username, password=password, timeout=10)
            else:
                import os
                key_path = os.path.expanduser(key_path)
                ssh.connect(hostname, username=username, key_filename=key_path, timeout=10)
            
            # Get PHP version
            stdin, stdout, stderr = ssh.exec_command('php -v')
            php_output = stdout.read().decode()
            php_match = re.search(r'PHP (\d+\.\d+\.\d+)', php_output)
            if php_match:
                self.results['php_version'] = php_match.group(1)
            
            # Get WordPress version - try multiple methods
            wp_commands = [
                "wp core version 2>/dev/null",  # WP-CLI
                "grep \"wp_version =\" $(find /var/www -name version.php 2>/dev/null | grep wp-includes | head -1) 2>/dev/null",
                "grep \"wp_version =\" $(find /home -name version.php 2>/dev/null | grep wp-includes | head -1) 2>/dev/null"
            ]
            
            for cmd in wp_commands:
                stdin, stdout, stderr = ssh.exec_command(cmd)
                wp_output = stdout.read().decode().strip()
                
                if wp_output and not stderr.read().decode():
                    # Clean WP-CLI output
                    if re.match(r'^\d+\.\d+', wp_output):
                        self.results['wp_version'] = wp_output
                        break
                    # Parse from version.php
                    wp_match = re.search(r"'(\d+\.\d+(?:\.\d+)?)'", wp_output)
                    if wp_match:
                        self.results['wp_version'] = wp_match.group(1)
                        break
            
            ssh.close()
            print(f"✅ PHP Version: {self.results['php_version']}")
            print(f"✅ WP Version: {self.results['wp_version']}")
            
        except Exception as e:
            print(f"⚠️  SSH Error: {e}")
            print("Continuing with manual version entry...")
            self.results['php_version'] = input("Enter PHP Version manually: ").strip() or 'N/A'
            self.results['wp_version'] = input("Enter WP Version manually: ").strip() or 'N/A'
    
    async def check_page(self, browser, url):
        """Check a single page for errors and issues"""
        page = await browser.newPage()
        
        console_errors = []
        network_errors = []
        
        # Listen for console messages
        page.on('console', lambda msg: console_errors.append(f"{msg.type}: {msg.text}") if msg.type in ['error', 'warning'] else None)
        
        # Listen for failed requests
        page.on('response', lambda response: network_errors.append(f"{response.status} - {response.url}") if response.status >= 400 else None)
        
        try:
            print(f"  Checking: {url}")
            await page.goto(url, {'waitUntil': 'networkidle2', 'timeout': 30000})
            
            # Take screenshot
            screenshot_path = f"/home/claude/migration-qa-automation/screenshot_{urlparse(url).path.replace('/', '_') or 'home'}.png"
            await page.screenshot({'path': screenshot_path, 'fullPage': True})
            self.results['screenshots'].append(screenshot_path)
            
            # Check for broken images
            broken_images = await page.evaluate('''() => {
                const images = Array.from(document.images);
                return images.filter(img => !img.complete || img.naturalHeight === 0).map(img => img.src);
            }''')
            
            if broken_images:
                self.results['checks']['visuals_css']['status'] = 'Fail'
                self.results['checks']['visuals_css']['notes'] += f"\nBroken images on {url}: {len(broken_images)} found"
            
            # Check for source site redirects in links
            links = await page.evaluate('''() => {
                return Array.from(document.querySelectorAll('a[href]')).map(a => a.href);
            }''')
            
            # Store errors
            if console_errors:
                self.results['console_errors'].extend([f"{url}: {err}" for err in console_errors])
            if network_errors:
                self.results['network_errors'].extend([f"{url}: {err}" for err in network_errors])
            
        except Exception as e:
            print(f"  ⚠️  Error checking {url}: {e}")
            self.results['checks']['links_nav']['status'] = 'Fail'
            self.results['checks']['links_nav']['notes'] += f"\nFailed to load: {url}"
        
        finally:
            await page.close()
    
    async def discover_menu_links(self, browser):
        """Discover menu/navigation links from the homepage"""
        print("\n🔍 Discovering site navigation...")
        
        page = await browser.newPage()
        discovered_urls = set()
        
        try:
            # Load homepage
            await page.goto(self.domain, {'waitUntil': 'networkidle2', 'timeout': 30000})
            print(f"  ✅ Loaded: {self.domain}")
            
            # Extract navigation links
            nav_links = await page.evaluate('''() => {
                const links = new Set();
                
                // Find common navigation selectors
                const navSelectors = [
                    'nav a',
                    'header a',
                    '.menu a',
                    '.nav a',
                    '#menu a',
                    '#nav a',
                    '.navigation a',
                    '[role="navigation"] a',
                    '.main-menu a',
                    '.primary-menu a',
                    '.navbar a',
                    '.header-menu a',
                    'footer a'  // Also check footer links
                ];
                
                navSelectors.forEach(selector => {
                    document.querySelectorAll(selector).forEach(link => {
                        const href = link.href;
                        // Only include links from same domain
                        if (href && href.startsWith(window.location.origin)) {
                            links.add(href);
                        }
                    });
                });
                
                return Array.from(links);
            }''')
            
            # Filter and clean URLs
            for link in nav_links:
                # Skip admin, login, logout, search, and hash links
                if any(skip in link.lower() for skip in ['wp-admin', 'wp-login', 'logout', '?s=', '#', 'javascript:', 'mailto:']):
                    continue
                # Remove trailing slashes for consistency
                clean_link = link.rstrip('/')
                discovered_urls.add(clean_link)
            
            # Also check for common WordPress pages by trying them
            common_pages = [
                '/blog', '/news', '/about', '/about-us',
                '/contact', '/contact-us', '/services',
                '/shop', '/portfolio', '/team'
            ]
            
            print(f"  🔎 Checking for common WordPress pages...")
            for path in common_pages:
                test_url = f"{self.domain}{path}"
                try:
                    response = await page.goto(test_url, {'waitUntil': 'domcontentloaded', 'timeout': 5000})
                    if response and response.status == 200:
                        discovered_urls.add(test_url.rstrip('/'))
                except:
                    pass  # Page doesn't exist, skip
            
            print(f"  📋 Found {len(discovered_urls)} total links")
            
        except Exception as e:
            print(f"  ⚠️  Error discovering links: {e}")
            print("  Using fallback URLs...")
        
        finally:
            await page.close()
        
        return list(discovered_urls)
    
    async def run_browser_checks(self):
        """Run all browser-based checks"""
        print("\n🌐 Running Browser Checks...")
        
        # Launch browser first for discovery
        browser = await launch({
            'headless': True,
            'args': ['--no-sandbox', '--disable-setuid-sandbox']
        })
        
        # Discover menu links automatically
        discovered_urls = await self.discover_menu_links(browser)
        
        # Always include homepage and admin
        urls = [self.domain, f"{self.domain}/wp-admin"]
        
        if discovered_urls:
            print(f"\n📌 Discovered Navigation Links:")
            for i, url in enumerate(discovered_urls[:10], 1):  # Show first 10
                print(f"  {i}. {url}")
            
            if len(discovered_urls) > 10:
                print(f"  ... and {len(discovered_urls) - 10} more")
            
            use_discovered = input(f"\nUse these {len(discovered_urls)} discovered links? (y/n) [y]: ").strip().lower()
            
            if use_discovered != 'n':
                urls.extend(discovered_urls)
            else:
                print("\n📝 Enter custom URLs (press Enter after each, empty line to finish):")
                while True:
                    url = input(f"URL {len(urls) + 1}: ").strip()
                    if not url:
                        break
                    if not url.startswith('http'):
                        url = f"https://{url}"
                    urls.append(url)
        else:
            # Fallback to manual entry
            print("\n⚠️  Could not discover navigation links automatically")
            print("📝 Enter URLs to check (press Enter after each, empty line to finish):")
            while True:
                url = input(f"URL {len(urls) + 1}: ").strip()
                if not url:
                    break
                if not url.startswith('http'):
                    url = f"https://{url}"
                urls.append(url)
        
        # Remove duplicates and sort
        urls = sorted(list(set(urls)))
        self.results['urls_checked'] = urls
        
        print(f"\n✅ Will check {len(urls)} URLs")
        
        # Check each URL
        for url in urls:
            await self.check_page(browser, url)
        
        await browser.close()
        
        # Update check statuses based on findings
        if self.results['console_errors']:
            print(f"\n⚠️  Found {len(self.results['console_errors'])} console errors")
        
        if self.results['network_errors']:
            self.results['checks']['missing_assets']['status'] = 'Fail'
            self.results['checks']['missing_assets']['notes'] = f"Found {len(self.results['network_errors'])} failed network requests"
            print(f"❌ Found {len(self.results['network_errors'])} network errors")
    
    def generate_report(self):
        """Generate the QA report in plain text format"""
        report = f"""📝 Internal - Migration QA Report
Agent: {self.agent_name}

⚙️ Technical Verification
* WP Version: {self.results['wp_version']}
* PHP Version: {self.results['php_version']}
* Migration Method: {self.results['migration_method']}

🔗 QA Scope (URLs Checked)
"""
        
        for i, url in enumerate(self.results['urls_checked'], 1):
            report += f"* {url}\n"
        
        report += """
✅ Quality Check Results

Checkpoint                 | Result | Description
--------------------------|--------|------------------------------------------
"""
        
        checks_display = {
            'account_match': 'Account/Install Match',
            'visuals_css': 'Visuals & CSS',
            'missing_assets': 'Missing Assets',
            'links_nav': 'Links & Navigation',
            'url_mapping': 'URL Mapping',
            'admin_access': 'Admin Access'
        }
        
        for key, label in checks_display.items():
            status = self.results['checks'][key]['status']
            desc = self.results['checks'][key]['notes'] or ('Matches Zendesk sidebar' if key == 'account_match' else 
                                                            'Images, layout, and styling' if key == 'visuals_css' else
                                                            "Check Browser 'Network Tab'" if key == 'missing_assets' else
                                                            'Menus, buttons, 404 check' if key == 'links_nav' else
                                                            'No redirects to source' if key == 'url_mapping' else
                                                            'Can log into /wp-admin')
            report += f"{label:26}| {status:7}| {desc}\n"
        
        # Add failure details if any
        failures = [k for k, v in self.results['checks'].items() if v['status'] == 'Fail']
        if failures:
            report += "\n⚠️ Failure Details\n"
            for check in failures:
                if self.results['checks'][check]['notes']:
                    report += f"* {checks_display[check]}: {self.results['checks'][check]['notes']}\n"
        
        # Add console/network errors if any
        if self.results['console_errors']:
            report += f"\n🔍 Console Errors Found ({len(self.results['console_errors'])})\n"
            for err in self.results['console_errors'][:5]:  # Show first 5
                report += f"* {err}\n"
        
        if self.results['network_errors']:
            report += f"\n🔍 Network Errors Found ({len(self.results['network_errors'])})\n"
            for err in self.results['network_errors'][:5]:  # Show first 5
                report += f"* {err}\n"
        
        # Screenshots
        report += "\n📷 Screenshot\n"
        if self.results['screenshots']:
            report += f"* Screenshots saved: {len(self.results['screenshots'])} files\n"
            for screenshot in self.results['screenshots']:
                report += f"  - {screenshot}\n"
        else:
            report += "* [No screenshots captured]\n"
        
        # Summary
        overall_status = "Ready for Final Macro" if not failures else "Requires Escalation"
        report += f"""
➡️ Summary / Next Steps
* Overall Status: {overall_status}
* Action Required: {'Review failure details above' if failures else 'Proceed with final checks'}
"""
        
        return report
    
    async def run(self):
        """Main execution flow"""
        print(f"\n{'='*60}")
        print(f"🚀 Migration QA Automation - {self.domain}")
        print(f"{'='*60}")
        
        # Step 0: Check if site is accessible
        site_available, _ = await self.check_site_availability()
        if not site_available:
            print("\n❌ Aborting QA - site is not accessible")
            return
        
        # Step 1: Check server versions via SSH
        self.check_server_versions()
        
        # Step 2: Run browser checks
        await self.run_browser_checks()
        
        # Step 3: Manual checks reminder
        print("\n📋 Manual Checks Required:")
        print("  1. Verify account matches Zendesk sidebar")
        print("  2. Check URL mapping (no source site redirects)")
        print("  3. Test admin access at /wp-admin")
        
        input("\nPress Enter when manual checks are complete...")
        
        # Get manual check results
        print("\nUpdate check results:")
        for check_key, check_name in [
            ('account_match', 'Account/Install Match'),
            ('url_mapping', 'URL Mapping'),
            ('admin_access', 'Admin Access')
        ]:
            status = input(f"{check_name} (Pass/Fail) [Pass]: ").strip() or 'Pass'
            self.results['checks'][check_key]['status'] = status
            if status == 'Fail':
                notes = input(f"  Notes for {check_name}: ").strip()
                self.results['checks'][check_key]['notes'] = notes
        
        # Step 4: Generate report
        report = self.generate_report()
        
        # Save report
        report_file = f"/home/claude/migration-qa-automation/qa_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w') as f:
            f.write(report)
        
        print(f"\n{'='*60}")
        print(f"✅ Report Generated: {report_file}")
        print(f"{'='*60}\n")
        print(report)
        print(f"\n📄 Report saved to: {report_file}")
        print("Copy the report above and paste it into your QA system.\n")


async def main():
    if len(sys.argv) < 2:
        print("Usage: python3 migration_qa.py <domain>")
        print("Example: python3 migration_qa.py https://example.com")
        sys.exit(1)
    
    domain = sys.argv[1]
    qa = MigrationQA(domain)
    await qa.run()


if __name__ == "__main__":
    asyncio.run(main())
