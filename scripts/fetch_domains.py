import csv
import os
from urllib.parse import urlparse
import validators
from tqdm import tqdm

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COMPANY_SOURCE_FILE = os.path.join(BASE_DIR, "company_sources", "companies.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "results", "company_domains.csv")
ERROR_LOG = os.path.join(BASE_DIR, "results", "domain_errors.log")


def normalize_url(url):
    """Ensure URL always starts with http/https."""
    if not url.startswith(("http://", "https://")):
        return "https://" + url.strip()
    return url.strip()


def extract_domain(url):
    """Extract clean domain (remove subdomains like careers.tcs.com → tcs.com)."""
    try:
        parsed = urlparse(url)
        host = parsed.netloc.replace("www.", "")

        parts = host.split(".")

        if len(parts) >= 2:
            return ".".join(parts[-2:])  # last two chunks = domain.tld
        else:
            return host
    except:
        return None


def log_error(message):
    """Add error to log file."""
    with open(ERROR_LOG, "a") as f:
        f.write(message + "\n")


def fetch_domains():
    print("📥 Reading company list...")

    if not os.path.exists(COMPANY_SOURCE_FILE):
        print(f"❌ ERROR: File not found → {COMPANY_SOURCE_FILE}")
        return

    results = []
    unique_domains = set()

    with open(COMPANY_SOURCE_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"📊 Total companies found: {len(rows)}")
    print("🔍 Extracting domains...\n")

    for row in tqdm(rows, desc="Processing", colour="cyan"):
        company = (row.get("company_name") or "").strip()
        website = (row.get("website") or "").strip()

        if not company or not website:
            log_error(f"Missing fields → {company}, {website}")
            continue

        url = normalize_url(website)

        if not validators.url(url):
            log_error(f"Invalid URL → {company}: {website}")
            continue

        domain = extract_domain(url)

        if not domain:
            log_error(f"Domain extraction failed → {company}: {website}")
            continue

        if domain in unique_domains:
            continue

        unique_domains.add(domain)

        results.append([
            company,
            website,
            domain,
            "OK"
        ])

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["company_name", "website", "domain", "status"])
        writer.writerows(results)

    print(f"\n🎉 DONE! Saved {len(results)} unique domains → {OUTPUT_FILE}")
    print(f"📝 Errors logged → {ERROR_LOG}")


if __name__ == "__main__":
    fetch_domains()
