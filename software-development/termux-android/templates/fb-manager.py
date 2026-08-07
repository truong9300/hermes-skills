#!/usr/bin/env python3
"""
Facebook Fanpage Manager — Termux Selenium + Xvfb
===================================================
Cách dùng:
  xvfb-run python3 fb-manager.py login          # Đăng nhập + lưu cookie
  xvfb-run python3 fb-manager.py post "Nội dung" # Đăng bài lên fanpage
  xvfb-run python3 fb-manager.py config          # Cấu hình email/pass

Config lưu ở ~/.fb-config.json (chmod 600)
Cookie lưu ở ~/.fb-cookies.pkl (tự động refresh khi login lại)
"""

import json, os, sys, time, pickle
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

CONFIG_FILE = os.path.expanduser("~/.fb-config.json")
COOKIE_FILE = os.path.expanduser("~/.fb-cookies.pkl")
CHROME_BIN = "/data/data/com.termux/files/usr/lib/chromium/chrome"
CHROMEDRIVER = "/data/data/com.termux/files/usr/bin/chromedriver"

def get_driver():
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,800")
    options.binary_location = CHROME_BIN
    service = webdriver.chrome.service.Service(CHROMEDRIVER)
    return webdriver.Chrome(service=service, options=options)

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return json.load(f)
    return {}

def save_config(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)
    os.chmod(CONFIG_FILE, 0o600)

def login(driver):
    cfg = load_config()
    email = cfg.get("email")
    password = cfg.get("password")
    if not email or not password:
        print("Thieu config. Run: python3 fb-manager.py config")
        return False
    # Try cookie restore first
    if os.path.exists(COOKIE_FILE):
        driver.get("https://facebook.com")
        time.sleep(2)
        with open(COOKIE_FILE, "rb") as f:
            for c in pickle.load(f):
                driver.add_cookie(c)
        driver.get("https://facebook.com")
        time.sleep(3)
        if "login" not in driver.current_url.lower():
            print("Login bang cookie thanh cong!")
            return True
    # Fresh login
    driver.get("https://facebook.com/login")
    time.sleep(3)
    driver.find_element(By.ID, "email").send_keys(email)
    driver.find_element(By.ID, "pass").send_keys(password + Keys.RETURN)
    time.sleep(5)
    if "login" in driver.current_url.lower():
        print("Can 2FA hoac captcha. Login manual roi nhan Enter...")
        input()
    with open(COOKIE_FILE, "wb") as f:
        pickle.dump(driver.get_cookies(), f)
    print("Login OK, cookie saved.")
    return True

def post(driver, page, content):
    driver.get(f"https://facebook.com/{page}/")
    time.sleep(3)
    driver.find_element(By.XPATH, "//span[contains(text(), 'Tao bai viet')]").click()
    time.sleep(2)
    driver.find_element(By.XPATH, "//div[@aria-label='Tao bai viet cong khai...']").send_keys(content)
    time.sleep(1)
    driver.find_element(By.XPATH, "//span[contains(text(), 'Dang')]").click()
    time.sleep(3)
    print("Da dang bai!")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Dung: fb-manager.py login|post|config")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "config":
        cfg = load_config()
        e = input(f"Email [{cfg.get('email','')}]: ") or cfg.get("email")
        p = input("Password: ") or cfg.get("password")
        save_config({"email": e, "password": p})
        print("Saved")
    elif cmd == "login":
        driver = get_driver()
        try: login(driver)
        finally: driver.quit()
    elif cmd == "post":
        content = " ".join(sys.argv[2:]) or input("Noi dung: ")
        cfg = load_config()
        page = cfg.get("page") or input("Fanpage slug: ")
        save_config({**cfg, "page": page})
        driver = get_driver()
        try:
            if login(driver): post(driver, page, content)
        finally: driver.quit()
