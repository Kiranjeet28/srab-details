from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

chrome_options = Options()
chrome_options.add_argument("--start-maximized")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
# chrome_options.add_experimental_option("detach", True)  # REMOVE THIS

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

driver.get("https://www.linkedin.com/login")
input("🔐 Log in manually, then press ENTER to continue...")

# Now the session will not close unexpectedly
driver.get("https://www.linkedin.com/search/results/people/?keywords=HR%20Recruiter")
time.sleep(5)

# -------------------------------
# 4. SCROLL AND LOAD PROFILES
# -------------------------------
print("🔄 Scrolling to load profiles...")

total_scrolls = 100  # Adjust for more profiles
for i in range(total_scrolls):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(3)  # wait for new profiles to load
    print(f"Scrolled {i+1}/{total_scrolls}")

# -------------------------------
# 5. COLLECT PROFILE LINKS
# -------------------------------
print("🔍 Collecting LinkedIn profile URLs...")

profile_elements = driver.find_elements(By.XPATH, '//a[contains(@href,"/in/")]')
profile_links = []

for el in profile_elements:
    href = el.get_attribute("href")
    if href and "/in/" in href:
        profile_links.append(href.split("?")[0])

# Remove duplicates
profile_links = list(dict.fromkeys(profile_links))

# Limit to first 500 profiles
profile_links = profile_links[:500]

print(f"✅ Collected {len(profile_links)} recruiter profiles.")

# -------------------------------
# 6. SAVE TO CSV
# -------------------------------
df = pd.DataFrame(profile_links, columns=["LinkedInProfile"])
df.to_csv("linkedin_recruiters.csv", index=False)
print("📁 Saved all profile links to linkedin_recruiters.csv")

driver.quit()
