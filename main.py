from playwright.sync_api import sync_playwright
import pytz
import os
import threading
from datetime import datetime
from sites.ot import *
from sites.li import *
from fastapi import FastAPI
import uvicorn


config = {
    "Ac": {
        "login": os.environ.get("LOGIN", ""),
        "password": os.environ.get("PASSWORD", ""),
        "mainUrl": os.environ.get("MAIN_URl", ""),
    },
    "testApi": {
        "url": os.environ.get("TEST_API_URL", ""),
    },
    "type": {
        "type": os.environ.get("TYPE", ""),
    },
}

browser = None
stage = 1

app = FastAPI()


def run():
    global browser
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir="/app/browser_data",
            headless=True,
            viewport={"width": 1920, "height": 1080},
            bypass_csp=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
            permissions=["geolocation", "notifications"],
            java_script_enabled=True,
            extra_http_headers={"Accept-Language": "en-US,en;q=0.9"},
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--disable-blink-features=AutomationControlled",
                "--disable-web-security",
                "--disable-features=IsolateOrigins,site-per-process",
                "--window-size=1920,1080",
            ],
        )

        browser.add_init_script("""
            delete navigator.__proto__.webdriver;
            window.chrome = { runtime: {} };
            Object.defineProperty(navigator, 'languages', { value: ['en-US', 'en'] });
            Object.defineProperty(navigator, 'plugins', { value: [1, 2, 3, 4, 5] });
        """)

        runSites()
        browser.close()


def runSites():
    print(f"runSites")
    global stage
    moscow_tz = pytz.timezone('Europe/Moscow')
    now = datetime.now(moscow_tz)
    print(f"Этап: {stage}  Текущее время: {now}")
    if config['type']['type'] == "ot" :
        Ot(browser, config)
    else :
        Li(browser, config)    

    print(f"Этап: {stage} завершен.")
    print("")


@app.api_route("/ping", methods=["GET", "HEAD"])
def ping():
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return {"status": "ok"}


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
