#!/usr/bin/env python3
"""
Facebook Fanpage Manager - Hermes
Dùng: python3 fb-manager.py post "Nội dung"
      python3 fb-manager.py login           (test login)
      python3 fb-manager.py pages           (liệt kê pages)
"""

import json, os, sys, time, urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

CONFIG_FILE = os.path.expanduser("~/.fb-config.json")

def get_driver():
    chrome_bin = "/data/data/com.termux/files/usr/lib/chromium/chrome"
    cd_bin = "/data/data/com.termux/files/usr/bin/chromedriver"
    if not os.path.exists(chrome_bin):
        chrome_bin = "/usr/lib/chromium/chrome"
        cd_bin = "/usr/bin/chromedriver"
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,800")
    options.binary_location = chrome_bin
    return webdriver.Chrome(service=webdriver.chrome.service.Service(cd_bin), options=options)

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return json.load(f)
    return {}

def main():
    if len(sys.argv) < 2:
        print("Usage: fb-manager.py login|pages|post|config")
        return
    
    cmd = sys.argv[1]
    
    if cmd == "config":
        cfg = load_config()
        e = input(f"Email [{cfg.get('email','')}]: ") or cfg.get("email")
        p = input("Password: ") or cfg.get("password")
        with open(CONFIG_FILE, "w") as f:
            json.dump({"email": e, "password": p}, f, indent=2)
        os.chmod(CONFIG_FILE, 0o600)
        print("✅ Config saved")
        return
    
    if cmd == "post":
        content = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else sys.stdin.read().strip()
        cfg = load_config()
        page = cfg.get("page") or "forex4daily"
        driver = get_driver()
        try:
            driver.get("https://mbasic.facebook.com/login.php")
            driver.find_element(By.NAME, "email").send_keys(cfg["email"])
            driver.find_element(By.NAME, "pass").send_keys(cfg["password"])
            driver.find_element(By.NAME, "login").click()
            time.sleep(5)
            driver.get(f"https://mbasic.facebook.com/{page}")
            time.sleep(3)
            status = driver.find_element(By.NAME, "xc_message")
            status.send_keys(content)
            driver.find_element(By.NAME, "view_post").click()
            time.sleep(3)
            print(f"✅ Posted to {page}")
        finally:
            driver.quit()

if __name__ == "__main__":
    main()
