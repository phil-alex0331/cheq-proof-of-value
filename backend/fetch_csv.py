from pathlib import Path
import time
import requests
from io import StringIO
import os

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager


# -------------------------------------------------------------------
# Paths & Constants
# -------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_CSV = BASE_DIR / "sample-traffic-data.csv"
START_URL = "https://cheq.free.nf/sample-traffic-data.csv"


# -------------------------------------------------------------------
# ChromeDriver Resolution (Fix webdriver-manager bug)
# -------------------------------------------------------------------

def get_chromedriver_path() -> str:
    driver_dir = Path(ChromeDriverManager().install()).parent

    # webdriver-manager sometimes returns a notices file instead of the binary
    for root, _, files in os.walk(driver_dir):
        if "chromedriver" in files:
            binary = Path(root) / "chromedriver"
            binary.chmod(0o755)
            return str(binary)

    raise RuntimeError("ChromeDriver binary not found")


# -------------------------------------------------------------------
# Main
# -------------------------------------------------------------------

def main():
    print("Fetching traffic CSV...")

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    chromedriver_path = get_chromedriver_path()

    driver = webdriver.Chrome(
        service=Service(chromedriver_path),
        options=options
    )

    csv_text = None

    try:
        driver.get(START_URL)

        WebDriverWait(driver, 30).until(
            lambda d: d.current_url != START_URL or "csv" in d.page_source.lower()
        )

        final_url = driver.current_url
        print("Final URL:", final_url)

        time.sleep(2)

        user_agent = driver.execute_script("return navigator.userAgent;")

        session = requests.Session()
        session.headers.update({
            "User-Agent": user_agent,
            "Accept": "text/csv,application/octet-stream,*/*;q=0.9",
            "Referer": final_url,
        })

        for cookie in driver.get_cookies():
            session.cookies.set(
                cookie["name"],
                cookie["value"],
                domain=cookie.get("domain"),
                path=cookie.get("path", "/")
            )

        print("Cookies copied:", list(session.cookies.get_dict().keys()))

        response = session.get(final_url, timeout=60, stream=True)
        response.raise_for_status()

        csv_text = b"".join(
            chunk for chunk in response.iter_content(chunk_size=8192) if chunk
        ).decode("utf-8", errors="replace")

        OUTPUT_CSV.write_text(csv_text, encoding="utf-8")
        print(f"CSV saved to {OUTPUT_CSV}")

    finally:
        driver.quit()

    if csv_text is None:
        raise RuntimeError("CSV download failed")

    df = pd.read_csv(StringIO(csv_text))
    print(df.head())
    print(df.info())


if __name__ == "__main__":
    main()
