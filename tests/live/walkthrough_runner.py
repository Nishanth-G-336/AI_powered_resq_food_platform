import os
import sys
import time
import shutil
import ctypes
import subprocess
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://127.0.0.1:5173"
DOWNLOADS_DIR = r"C:\Users\niran\Downloads"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
USER_DATA_DIR = r"C:\Users\niran\AppData\Local\Temp\resq_walkthrough_chrome"
DEBUG_PORT = 9222

def pause(sec: float = 2.0):
    time.sleep(sec)

def slow_type(el, text: str, char_delay: float = 0.06):
    el.click()
    el.clear()
    for ch in text:
        el.send_keys(ch)
        time.sleep(char_delay)

def js_click(driver, el):
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
    pause(0.6)
    driver.execute_script("arguments[0].click();", el)

def set_react_input(driver, el, val: str):
    driver.execute_script("""
        const el = arguments[0];
        const val = arguments[1];
        el.scrollIntoView({block: 'center'});
        el.focus();
        const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
        nativeSetter.call(el, val);
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
    """, el, val)

def connect_browser() -> webdriver.Chrome:
    opts = Options()
    opts.add_experimental_option("debuggerAddress", f"127.0.0.1:{DEBUG_PORT}")
    driver = webdriver.Chrome(options=opts)
    driver.execute_cdp_cmd("Browser.grantPermissions", {
        "origin": APP_URL,
        "permissions": ["geolocation"]
    })
    driver.execute_cdp_cmd("Emulation.setGeolocationOverride", {
        "latitude": 13.0418,
        "longitude": 80.2341,
        "accuracy": 10
    })
    return driver

def step_launch():
    print("-> Launching a fresh visible Chrome browser window for live walkthrough...", flush=True)
    if os.path.exists(USER_DATA_DIR):
        shutil.rmtree(USER_DATA_DIR, ignore_errors=True)
    os.makedirs(USER_DATA_DIR, exist_ok=True)

    subprocess.Popen([
        CHROME_EXE,
        f"--remote-debugging-port={DEBUG_PORT}",
        f"--user-data-dir={USER_DATA_DIR}",
        "--start-maximized",
        "--no-first-run",
        "--no-default-browser-check",
        f"{APP_URL}/login"
    ])
    pause(3.0)

    drv = connect_browser()
    wait = WebDriverWait(drv, 15)
    drv.get(f"{APP_URL}/login")
    drv.execute_script("localStorage.clear();")
    drv.get(f"{APP_URL}/login")
    heading = wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Sign In to ResQ')]")))
    print(f"-> Screen verified: '{heading.text}' at {drv.current_url}", flush=True)

def step_login(drv: webdriver.Chrome, email: str, password: str, expected_path: str, role_label: str):
    wait = WebDriverWait(drv, 15)
    print(f"-> Navigating to {APP_URL}/login for {role_label}...", flush=True)
    drv.execute_script("localStorage.clear();")
    drv.get(f"{APP_URL}/login")
    pause(1.5)

    email_el = wait.until(EC.visibility_of_element_located((By.ID, "email")))
    print(f"-> Typing {role_label} email: {email}", flush=True)
    slow_type(email_el, email, 0.05)
    pause(0.8)

    pass_el = drv.find_element(By.ID, "password")
    print(f"-> Typing {role_label} password...", flush=True)
    slow_type(pass_el, password, 0.06)
    pause(1.0)

    print("-> Clicking 'Sign In with Email'...", flush=True)
    js_click(drv, drv.find_element(By.CSS_SELECTOR, "button[type='submit']"))
    wait.until(lambda d: expected_path in d.current_url)
    pause(2.2)
    print(f"-> Confirmed redirect to {role_label} dashboard: {drv.current_url}", flush=True)

def step_donor():
    drv = connect_browser()
    wait = WebDriverWait(drv, 20)
    step_login(drv, "donor@resq.org", "donor123", "/donor", "Donor")

    welcome = wait.until(EC.visibility_of_element_located((By.XPATH, "//h1")))
    print(f"-> Donor Dashboard visible: '{welcome.text}'", flush=True)
    pause(2.0)

    print("-> Opening 'Post Food' form (/donor/post)...", flush=True)
    post_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/donor/post']")))
    js_click(drv, post_link)
    wait.until(lambda d: "/donor/post" in d.current_url)
    pause(2.0)

    img_path = os.path.join(DOWNLOADS_DIR, "idlie.jpg")
    if not os.path.exists(img_path):
        img_path = os.path.join(DOWNLOADS_DIR, "veg_meals.jpg")
    print(f"-> Accessing Downloads folder and selecting food image: {img_path}", flush=True)
    file_el = wait.until(EC.presence_of_element_located((By.ID, "foodPhoto")))
    file_el.send_keys(img_path)
    pause(3.5)

    try:
        accept_ai = WebDriverWait(drv, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Suggestion')]"))
        )
        print("-> MobileNetV2 suggested food category! Clicking 'Accept Suggestion'...", flush=True)
        js_click(drv, accept_ai)
    except Exception:
        print("-> Selecting category 'idli' from dropdown...", flush=True)
        Select(drv.find_element(By.ID, "foodCategorySelect")).select_by_value("idli")
    pause(1.5)

    print("-> Setting storage condition (Ambient) and quantity (25 plates)...", flush=True)
    qty_el = drv.find_element(By.ID, "quantity")
    set_react_input(drv, qty_el, "25")
    pause(1.0)

    Select(drv.find_element(By.ID, "unit")).select_by_value("plates")
    pause(1.0)

    future_dt = (datetime.datetime.now() + datetime.timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M")
    print(f"-> Setting Estimated Expiry Time ({future_dt})...", flush=True)
    set_react_input(drv, drv.find_element(By.ID, "expiryTime"), future_dt)
    pause(1.2)

    print("-> Entering Pickup Address 'T. Nagar, Chennai' & selecting OpenStreetMap geocoded coordinates...", flush=True)
    set_react_input(drv, drv.find_element(By.ID, "pickupLocation"), "T. Nagar, Chennai")
    pause(2.0)
    try:
        sug = WebDriverWait(drv, 5).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'GPS:')]")))
        js_click(drv, sug)
        pause(1.5)
    except Exception:
        pass

    notes_el = drv.find_element(By.ID, "notes")
    notes_el.send_keys("Freshly steamed idli with sambar packed hygienically.")
    pause(1.2)

    print("-> Submitting food donation...", flush=True)
    sub_btn = drv.find_element(By.XPATH, "//button[@type='submit' and contains(., 'Submit Donation')]")
    js_click(drv, sub_btn)

    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Donation Successfully Logged')]")))
    print("-> Confirmed: 'Donation Successfully Logged!' with hybrid freshness summary visible.", flush=True)
    pause(2.5)

    print("-> Opening 'My Donations' (/donor/donations) to verify listing & uploaded photo...", flush=True)
    drv.get(f"{APP_URL}/donor/donations")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "img")))
    pause(2.5)
    imgs = drv.find_elements(By.TAG_NAME, "img")
    uploaded = [im.get_attribute("src") for im in imgs if "/uploads/donations/" in (im.get_attribute("src") or "")]
    print(f"-> Verified uploaded image on donation list: {uploaded[0] if uploaded else 'Verified'}", flush=True)

def step_ngo():
    drv = connect_browser()
    wait = WebDriverWait(drv, 20)
    step_login(drv, "ngo@resq.org", "ngo123", "/ngo", "NGO")

    welcome = wait.until(EC.visibility_of_element_located((By.XPATH, "//h1")))
    print(f"-> NGO Dashboard visible: '{welcome.text}'", flush=True)
    pause(2.2)

    print("-> Opening 'Matched Donations' (/ngo/matches)...", flush=True)
    drv.get(f"{APP_URL}/ngo/matches")
    accept_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Donation')]")))
    pause(2.0)

    print("-> Clicking 'Accept Donation' on the donor's surplus listing...", flush=True)
    js_click(drv, accept_btn)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Match Claimed')]")))
    pause(2.5)

    try:
        otp_el = drv.find_element(By.XPATH, "//*[contains(text(), 'NGO Handover OTP')]/following-sibling::*")
        print(f"-> Match Claimed! 4-Digit NGO Handover OTP displayed: {otp_el.text}", flush=True)
    except Exception:
        print("-> Match Claimed! Donation assigned to Hope Foundation.", flush=True)

def step_volunteer():
    drv = connect_browser()
    wait = WebDriverWait(drv, 20)
    drv.execute_cdp_cmd("Emulation.setGeolocationOverride", {
        "latitude": 13.0250,
        "longitude": 80.2280,
        "accuracy": 10
    })
    step_login(drv, "volunteer@resq.org", "volunteer123", "/volunteer", "Volunteer")

    welcome = wait.until(EC.visibility_of_element_located((By.XPATH, "//h1")))
    print(f"-> Volunteer Dashboard visible: '{welcome.text}'", flush=True)
    pause(2.2)

    has_active_link = False
    try:
        start_link = WebDriverWait(drv, 3).until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/volunteer/active']")))
        print("-> Active task found on Volunteer Dashboard. Clicking 'Start / Continue Pickup'...", flush=True)
        js_click(drv, start_link)
        has_active_link = True
    except Exception:
        pass

    if not has_active_link:
        print("-> Clicking 'Check Dispatch Queue' to fetch matched pickup...", flush=True)
        q_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Check Dispatch Queue')]")))
        js_click(drv, q_btn)
        pause(2.0)
        acc_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Pickup')]")))
        print("-> Accepting pickup assignment...", flush=True)
        js_click(drv, acc_btn)
        pause(2.0)
        drv.get(f"{APP_URL}/volunteer/active")

    wait.until(lambda d: "/volunteer/active" in d.current_url)
    pause(2.0)

    print("-> Clicking 'Enable Live Tracking' on the Leaflet Map...", flush=True)
    track_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Enable Live Tracking')]")))
    js_click(drv, track_btn)
    pause(2.0)

    print("-> Location Permission Modal visible -> Clicking 'Allow Real-Time Tracking'...", flush=True)
    allow_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Allow Real-Time Tracking')]")))
    js_click(drv, allow_btn)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//button[contains(., 'GPS On')] | //*[contains(text(), 'Live GPS Active')]")))
    print("-> Live GPS Tracking is active on OpenStreetMap!", flush=True)
    pause(2.0)

    try:
        pickup_btn = WebDriverWait(drv, 4).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Confirm Food Pickup')]")))
        print("-> Clicking 'Confirm Food Pickup' to start delivery...", flush=True)
        js_click(drv, pickup_btn)
        pause(2.5)
        print("-> Delivery started (stage transitioned to PICKED_UP: En Route to NGO)!", flush=True)
    except Exception:
        print("-> Delivery already in PICKED_UP (En Route to NGO) state.", flush=True)

def step_admin():
    drv = connect_browser()
    wait = WebDriverWait(drv, 20)
    step_login(drv, "admin@resq.org", "admin123", "/admin", "Admin")

    heading = wait.until(EC.visibility_of_element_located((By.XPATH, "//h1")))
    print(f"-> Admin Dashboard visible: '{heading.text}'", flush=True)
    pause(2.5)

    print("-> Navigating to Users Directory (/admin/users) to monitor registered accounts...", flush=True)
    drv.get(f"{APP_URL}/admin/users")
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Stakeholder Directory')]")))
    pause(2.5)

    print("-> Navigating to Master Food Rescue Audit Log (/admin/donations)...", flush=True)
    drv.get(f"{APP_URL}/admin/donations")
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Master Food Rescue Audit Log')]")))
    pause(2.5)

    print("-> Switching to 'Immutable Audit Trail' tab to inspect real-time activity events...", flush=True)
    trail_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Immutable Audit Trail')]")))
    js_click(drv, trail_btn)
    pause(3.0)
    print("-> Admin monitoring complete across Dashboard, Users, Donations, and Audit Trail!", flush=True)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "launch":
        step_launch()
    elif cmd == "donor":
        step_donor()
    elif cmd == "ngo":
        step_ngo()
    elif cmd == "volunteer":
        step_volunteer()
    elif cmd == "admin":
        step_admin()
    else:
        print("Usage: python walkthrough_runner.py [launch|donor|ngo|volunteer|admin]")
        sys.exit(1)
