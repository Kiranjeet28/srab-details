import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd

def start_browser():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


def extract_contacts(soup):
    """Extract public phone and email from the HTML page"""
    phone = ""
    email = ""

    # email
    email_tags = soup.find_all(text=lambda t: "@" in t and "." in t)
    if email_tags:
        email = email_tags[0].strip()

    # phone
    phone_tags = soup.find_all(text=lambda t: t and any(c.isdigit() for c in t))
    for tag in phone_tags:
        st = tag.strip()
        if len(st) >= 10 and any(x in st for x in ["+91", " ", "-", "(", ")"]):
            phone = st
            break

    return phone, email


# -----------------------------------------
# SCRAPE FUNCTIONS FOR EACH WEBSITE
# -----------------------------------------

def scrape_naukri(driver, keyword):
    print("[naukri] Scraping...")
    url = f"https://www.naukri.com/{keyword}-jobs"
    driver.get(url)
    time.sleep(4)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    links = [a["href"] for a in soup.select("a.title") if a.get("href")]
    print(f"[naukri] Found {len(links)} job links")
    return links


def scrape_indeed(driver, keyword):
    print("[indeed] Scraping...")
    url = f"https://in.indeed.com/jobs?q={keyword}"
    driver.get(url)
    time.sleep(4)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    links = []

    for card in soup.select("a.tapItem"):
        href = card.get("href")
        if href:
            links.append("https://in.indeed.com" + href)

    print(f"[indeed] Found {len(links)} job links")
    return links


def scrape_monster(driver, keyword):
    print("[monster] Scraping...")
    url = f"https://www.foundit.in/srp/results?query={keyword}"
    driver.get(url)
    time.sleep(4)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    links = [a.get("href") for a in soup.select("a.title") if a.get("href")]
    print(f"[monster] Found {len(links)} job links")
    return links


def scrape_shine(driver, keyword):
    print("[shine] Scraping...")
    url = f"https://www.shine.com/job-search/{keyword}-jobs"
    driver.get(url)
    time.sleep(4)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    links = [a.get("href") for a in soup.select("a.js_jobLink")]
    print(f"[shine] Found {len(links)} job links")
    return links


def scrape_timesjobs(driver, keyword):
    print("[timesjobs] Scraping...")
    url = f"https://www.timesjobs.com/candidate/job-search.html?searchType=personalizedSearch&txtKeywords={keyword}"
    driver.get(url)
    time.sleep(5)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    links = []

    for job in soup.select("h2 a"):
        href = job.get("href")
        if href:
            links.append(href)

    print(f"[timesjobs] Found {len(links)} job links")
    return links


def scrape_internshala(driver, keyword):
    print("[internshala] Scraping...")
    url = f"https://internshala.com/jobs/{keyword}-jobs"
    driver.get(url)
    time.sleep(4)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    links = []

    for a in soup.select("a.view_detail_button"):
        href = a.get("href")
        if href:
            links.append("https://internshala.com" + href)

    print(f"[internshala] Found {len(links)} job links")
    return links


# -----------------------------------------
# MAIN EXECUTION
# -----------------------------------------
def scrape_all(keyword="hr"):
    driver = start_browser()
    all_links = []

    try:
        all_links += scrape_naukri(driver, keyword)
        all_links += scrape_indeed(driver, keyword)
        all_links += scrape_monster(driver, keyword)
        all_links += scrape_shine(driver, keyword)
        all_links += scrape_timesjobs(driver, keyword)
        all_links += scrape_internshala(driver, keyword)

    except Exception as e:
        print("Error scraping:", e)

    print(f"\n TOTAL LINKS FOUND: {len(all_links)}\n")
    print("Extracting contact details...\n")

    data = []
    for link in all_links:
        try:
            driver.get(link)
            time.sleep(4)
            soup = BeautifulSoup(driver.page_source, "html.parser")
            phone, email = extract_contacts(soup)

            data.append({
                "job_url": link,
                "phone": phone,
                "email": email
            })

        except Exception as e:
            print("Failed:", e)
            continue

    driver.quit()

    df = pd.DataFrame(data)
    df.to_csv("hr_contacts.csv", index=False)
    print("\nSaved → hr_contacts.csv\n")

    return df


if __name__ == "__main__":
    scrape_all("hr")
