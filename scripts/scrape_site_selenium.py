# scripts/scrape_site_selenium.py
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from urllib.parse import urljoin, urlparse
import re
import time
import csv

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", re.I)
PHONE_RE = re.compile(r"(?:\+?\d[\d\s\-\(\)]{6,}\d)")

def setup_driver(headless=True):
    opts = Options()
    if headless:
        opts.add_argument("--headless=new")

    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")

    return webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opts
    )

# --------------------------
# 1. DISCOVER INTERNAL LINKS
# --------------------------

def get_internal_links(driver, base_url):
    print(f"[+] Scanning: {base_url}")

    driver.get(base_url)
    time.sleep(2)

    links = set()
    base_domain = urlparse(base_url).netloc

    a_tags = driver.find_elements("tag name", "a")

    for a in a_tags:
        href = a.get_attribute("href")
        if not href:
            continue

        parsed = urlparse(href)

        # Only internal links  
        if parsed.netloc == base_domain:
            clean = href.split("#")[0]  # remove fragments
            links.add(clean)

    print(f"[+] Found {len(links)} internal links")
    return list(links)

# --------------------------
# 2. SCRAPE TEXT FROM URL
# --------------------------

def extract_from_url(url, driver):
    print(f"[+] Extracting from: {url}")

    try:
        driver.get(url)
        time.sleep(2)

        text = driver.find_element("tag name", "body").text

        emails = set(re.findall(EMAIL_RE, text))
        phones = set(re.findall(PHONE_RE, text))

        return list(emails), list(phones)

    except Exception as e:
        print(f"[!] Error scraping {url}: {e}")
        return [], []


# --------------------------
# 3. MAIN WRAPPER
# --------------------------

def scrape_entire_site(base_url):
    driver = setup_driver()

    all_emails = set()
    all_phones = set()

    # Step 1: discover all routes
    links = get_internal_links(driver, base_url)

    # Always include homepage
    links.insert(0, base_url)

    # Step 2: scrape every discovered link
    for link in set(links):
        emails, phones = extract_from_url(link, driver)
        all_emails.update(emails)
        all_phones.update(phones)

    driver.quit()

    return list(all_emails), list(all_phones)


if __name__ == "__main__":
    
    companies_file = "../company_sources/companies.csv"
    
    with open(companies_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            url = row.get('url') or row.get('website') or row.get('URL') or row.get('Website')
            company_name = row.get('name') or row.get('company') or row.get('Name') or row.get('Company')
            
            if not url:
                print(f"[!] Skipping row - no URL found: {row}")
                continue
            
            print(f"\n{'='*60}")
            print(f"[*] Processing: {company_name or url}")
            print(f"{'='*60}")
            
            emails, phones = scrape_entire_site(url)
            
            print(f"\n[✓] Results for {company_name or url}:")
            print(f"    Emails found: {emails}")
            print(f"    Phones found: {phones}")
