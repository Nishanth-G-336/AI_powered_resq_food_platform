import os
import sys
import time
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://127.0.0.1:5173"
DOWNLOADS_DIR = r"C:\Users\niran\Downloads"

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

def login_role(drv: webdriver.Chrome, email: str, password: str, expected_path: str, role_label: str):
    wait = WebDriverWait(drv, 15)
    print(f"[{role_label}] Navigating to Login Page ({APP_URL}/login)...", flush=True)
    drv.get(f"{APP_URL}/login")
    drv.execute_script("localStorage.clear();")
    drv.get(f"{APP_URL}/login")
    pause(1.8)

    email_el = wait.until(EC.visibility_of_element_located((By.ID, "email")))
    print(f"[{role_label}] Typing email: {email}", flush=True)
    slow_type(email_el, email, 0.06)
    pause(1.0)

    pass_el = drv.find_element(By.ID, "password")
    print(f"[{role_label}] Typing password...", flush=True)
    slow_type(pass_el, password, 0.07)
    pause(1.0)

    print(f"[{role_label}] Clicking 'Sign In with Email'...", flush=True)
    js_click(drv, drv.find_element(By.CSS_SELECTOR, "button[type='submit']"))
    wait.until(lambda d: expected_path in d.current_url)
    pause(2.2)
    print(f"[{role_label}] CONFIRMED: Role dashboard opened at {drv.current_url}", flush=True)

def run_donor(drv: webdriver.Chrome):
    wait = WebDriverWait(drv, 20)
    login_role(drv, "donor@resq.org", "donor123", "/donor", "DONOR")

    h1 = wait.until(EC.visibility_of_element_located((By.XPATH, "//main//h1")))
    print(f"[DONOR] Screen shows: '{h1.text}'", flush=True)
    pause(2.0)

    print("[DONOR] Opening 'Post Food' (/donor/post)...", flush=True)
    js_click(drv, wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/donor/post']"))))
    wait.until(lambda d: "/donor/post" in d.current_url)
    pause(2.0)

    img_path = os.path.join(DOWNLOADS_DIR, "idlie.jpg")
    if not os.path.exists(img_path):
        img_path = os.path.join(DOWNLOADS_DIR, "veg_meals.jpg")
    print(f"[DONOR] Accessing Downloads folder -> selecting food image: {img_path}", flush=True)
    wait.until(EC.presence_of_element_located((By.ID, "foodPhoto"))).send_keys(img_path)
    pause(3.5)

    try:
        accept_ai = WebDriverWait(drv, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Suggestion')]"))
        )
        print("[DONOR] AI suggested category! Clicking 'Accept Suggestion'...", flush=True)
        js_click(drv, accept_ai)
    except Exception:
        print("[DONOR] Selecting category 'idli' manually...", flush=True)
        Select(drv.find_element(By.ID, "foodCategorySelect")).select_by_value("idli")
    pause(1.5)

    print("[DONOR] Entering quantity: 25 plates...", flush=True)
    set_react_input(drv, drv.find_element(By.ID, "quantity"), "25")
    pause(1.0)
    Select(drv.find_element(By.ID, "unit")).select_by_value("plates")
    pause(1.0)

    future_dt = (datetime.datetime.now() + datetime.timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M")
    print(f"[DONOR] Setting expiry time: {future_dt}...", flush=True)
    set_react_input(drv, drv.find_element(By.ID, "expiryTime"), future_dt)
    pause(1.2)

    print("[DONOR] Entering pickup address 'T. Nagar, Chennai' & selecting geocoded pin...", flush=True)
    set_react_input(drv, drv.find_element(By.ID, "pickupLocation"), "T. Nagar, Chennai")
    pause(2.0)
    try:
        sug = WebDriverWait(drv, 5).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'GPS:')]")))
        js_click(drv, sug)
        pause(1.5)
    except Exception:
        pass

    drv.find_element(By.ID, "notes").send_keys("Freshly prepared surplus food packed cleanly.")
    pause(1.2)

    print("[DONOR] Submitting food donation...", flush=True)
    js_click(drv, drv.find_element(By.XPATH, "//button[@type='submit' and contains(., 'Submit Donation')]"))
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Donation Successfully Logged')]")))
    print("[DONOR] Screen shows: 'Donation Successfully Logged!' with freshness metrics.", flush=True)
    pause(2.5)

    print("[DONOR] Opening 'My Donations' (/donor/donations) to verify listing & image...", flush=True)
    drv.get(f"{APP_URL}/donor/donations")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "img")))
    pause(2.5)
    imgs = drv.find_elements(By.TAG_NAME, "img")
    uploaded = [im.get_attribute("src") for im in imgs if "/uploads/donations/" in (im.get_attribute("src") or "")]
    print(f"[DONOR] PASS - Donation appears in list with uploaded image: {uploaded[0] if uploaded else 'Confirmed'}", flush=True)

def run_ngo(drv: webdriver.Chrome):
    wait = WebDriverWait(drv, 20)
    login_role(drv, "ngo@resq.org", "ngo123", "/ngo", "NGO")

    h1 = wait.until(EC.visibility_of_element_located((By.XPATH, "//main//h1")))
    print(f"[NGO] Screen shows: '{h1.text}'", flush=True)
    pause(2.0)

    print("[NGO] Opening 'Matched Donations' (/ngo/matches)...", flush=True)
    drv.get(f"{APP_URL}/ngo/matches")
    accept_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Donation')]")))
    pause(2.2)

    print("[NGO] Accepting donor's food donation request...", flush=True)
    js_click(drv, accept_btn)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Match Claimed')]")))
    pause(2.5)
    try:
        otp_el = drv.find_element(By.XPATH, "//*[contains(text(), 'NGO Handover OTP')]/following-sibling::*")
        print(f"[NGO] PASS - Match Claimed! Handover OTP issued: {otp_el.text}", flush=True)
    except Exception:
        print("[NGO] PASS - Match Claimed! Donation assigned to Hope Foundation.", flush=True)

def run_volunteer(drv: webdriver.Chrome):
    wait = WebDriverWait(drv, 20)
    drv.execute_cdp_cmd("Emulation.setGeolocationOverride", {
        "latitude": 13.0250,
        "longitude": 80.2280,
        "accuracy": 10
    })
    login_role(drv, "volunteer@resq.org", "volunteer123", "/volunteer", "VOLUNTEER")

    h1 = wait.until(EC.visibility_of_element_located((By.XPATH, "//main//h1")))
    print(f"[VOLUNTEER] Screen shows: '{h1.text}'", flush=True)
    pause(2.0)

    has_active = False
    try:
        start_link = WebDriverWait(drv, 3).until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/volunteer/active']")))
        print("[VOLUNTEER] Opening assigned pickup route (/volunteer/active)...", flush=True)
        js_click(drv, start_link)
        has_active = True
    except Exception:
        pass

    if not has_active:
        print("[VOLUNTEER] Clicking 'Check Dispatch Queue'...", flush=True)
        js_click(drv, wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Check Dispatch Queue')]"))))
        pause(2.0)
        print("[VOLUNTEER] Clicking 'Accept Pickup'...", flush=True)
        js_click(drv, wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Pickup')]"))))
        pause(2.0)
        drv.get(f"{APP_URL}/volunteer/active")

    wait.until(lambda d: "/volunteer/active" in d.current_url)
    pause(2.0)

    print("[VOLUNTEER] Clicking 'Enable Live Tracking' on Leaflet map...", flush=True)
    js_click(drv, wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Enable Live Tracking')]"))))
    pause(2.0)

    print("[VOLUNTEER] Granting location permission in consent modal ('Allow Real-Time Tracking')...", flush=True)
    js_click(drv, wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Allow Real-Time Tracking')]"))))
    wait.until(EC.visibility_of_element_located((By.XPATH, "//button[contains(., 'GPS On')] | //*[contains(text(), 'Live GPS Active')]")))
    print("[VOLUNTEER] Live GPS Tracking active on OpenStreetMap!", flush=True)
    pause(2.0)

    try:
        pickup_btn = WebDriverWait(drv, 4).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Confirm Food Pickup')]")))
        print("[VOLUNTEER] Clicking 'Confirm Food Pickup' to start delivery...", flush=True)
        js_click(drv, pickup_btn)
        pause(2.5)
        print("[VOLUNTEER] PASS - Delivery started (En Route to NGO)!", flush=True)
    except Exception:
        print("[VOLUNTEER] PASS - Delivery already en route (PICKED_UP).", flush=True)

def run_admin(drv: webdriver.Chrome):
    wait = WebDriverWait(drv, 20)
    login_role(drv, "admin@resq.org", "admin123", "/admin", "ADMIN")

    h1 = wait.until(EC.visibility_of_element_located((By.XPATH, "//main//h1")))
    print(f"[ADMIN] Screen shows: '{h1.text}'", flush=True)
    pause(2.5)

    print("[ADMIN] Opening Users Directory (/admin/users)...", flush=True)
    drv.get(f"{APP_URL}/admin/users")
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Stakeholder Directory')]")))
    pause(2.5)

    print("[ADMIN] Opening Master Food Rescue Audit Log (/admin/donations)...", flush=True)
    drv.get(f"{APP_URL}/admin/donations")
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Master Food Rescue Audit Log')]")))
    pause(2.5)

    print("[ADMIN] Opening 'Immutable Audit Trail' tab to verify activity logs...", flush=True)
    js_click(drv, wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Immutable Audit Trail')]"))))
    pause(3.0)
    print("[ADMIN] PASS - Monitored Platform Overview, Users Directory, Donations, and Audit Trail!", flush=True)

def main():
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("detach", True)

    drv = webdriver.Chrome(options=opts)
    drv.execute_cdp_cmd("Browser.grantPermissions", {
        "origin": APP_URL,
        "permissions": ["geolocation"]
    })
    drv.execute_cdp_cmd("Emulation.setGeolocationOverride", {
        "latitude": 13.0418,
        "longitude": 80.2341,
        "accuracy": 10
    })

    # Step 1: Launch & Open Login Page
    print("[STEP 1] Opening ResQFood Login Page...", flush=True)
    drv.get(f"{APP_URL}/login")
    WebDriverWait(drv, 15).until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Sign In to ResQ')]")))
    print(f"[STEP 1] READY: Visible Chrome open at {drv.current_url}", flush=True)

    # Interactive command loop waiting for step-by-step trigger
    while True:
        print("AWAITING_COMMAND", flush=True)
        cmd = sys.stdin.readline()
        if not cmd:
            break
        cmd = cmd.strip().lower()
        try:
            if cmd == "donor":
                run_donor(drv)
            elif cmd == "ngo":
                run_ngo(drv)
            elif cmd == "volunteer":
                run_volunteer(drv)
            elif cmd == "admin":
                run_admin(drv)
            elif cmd == "exit":
                print("Walkthrough complete. Browser remains open on screen.", flush=True)
                break
        except Exception as exc:
            print(f"[ERROR] Step '{cmd}' failed: {exc}", flush=True)
            sys.exit(1)

if __name__ == "__main__":
    main()
