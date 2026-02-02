from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

import pandas as pd
from io import StringIO
import requests
import time

START_URL = "https://cheq.free.nf/sample-traffic-data.csv"

options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

csv_text = None

try:
    driver.get(START_URL)

    # Wait for JS redirect/challenge to complete
    WebDriverWait(driver, 30).until(
    lambda d: d.current_url != START_URL or "csv" in d.page_source.lower()
)


    final_url = driver.current_url
    print("Final URL:", final_url)

    # Let cookies fully settle
    time.sleep(2)

    # Grab browser User-Agent
    user_agent = driver.execute_script("return navigator.userAgent;")

    # Create requests session
    session = requests.Session()
    session.headers.update({
        "User-Agent": user_agent,
        "Accept": "text/csv,application/octet-stream,*/*;q=0.9",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": final_url,
    })

    # Copy cookies from Selenium
    for cookie in driver.get_cookies():
        session.cookies.set(
            cookie["name"],
            cookie["value"],
            domain=cookie.get("domain"),
            path=cookie.get("path", "/")
        )

    print("Cookies copied:", list(session.cookies.get_dict().keys()))

    # Fetch CSV (streamed to avoid timeout)
    response = session.get(final_url, timeout=60, stream=True)
    response.raise_for_status()

    chunks = []
    for chunk in response.iter_content(chunk_size=8192):
        if chunk:
            chunks.append(chunk)

    csv_text = b"".join(chunks).decode("utf-8", errors="replace")

    with open("sample-traffic-data.csv", "w", encoding="utf-8") as f:
        f.write(csv_text)

    print("CSV saved to sample-traffic-data.csv")

finally:
    driver.quit()

if csv_text is None:
    raise RuntimeError("CSV download failed")

# Load into pandas
df = pd.read_csv(StringIO(csv_text))
print(df.head())
print(df.info())
