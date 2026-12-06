import os
import time
import ctypes
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://127.0.0.1:5173"
DOWNLOADS_DIR = r"C:\Users\niran\Downloads"

CREDENTIALS = {
    "DONOR": ("donor@resq.org", "donor123"),
    "NGO": ("ngo@resq.org", "ngo123"),
    "VOLUNTEER": ("volunteer@resq.org", "volunteer123"),
    "ADMIN": ("admin@resq.org", "admin123"),
}

LOCATIONS = {
    "DONOR": (13.0418, 80.2341),
    "NGO": (13.0850, 80.2101),
    "VOLUNTEER_START": (13.0250, 80.2280),
    "ADMIN": (13.0067, 80.2025),
}

VOLUNTEER_ROUTE_WAYPOINTS = [
    (13.0250, 80.2280),
    (13.0340, 80.2315),
    (13.0418, 80.2341),
    (13.0630, 80.2220),
    (13.0850, 80.2101),
]

def get_screen_size():
    user32 = ctypes.windll.user32
    user32.SetProcessDPIAware()
    return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)

def pick_food_image() -> str:
    for name in ["idlie.jpg", "veg_meals.jpg", "biriyani.jpg"]:
        p = os.path.join(DOWNLOADS_DIR, name)
        if os.path.exists(p):
            return p
    for f in os.listdir(DOWNLOADS_DIR):
        if f.lower().endswith((".jpg", ".jpeg", ".png")):
            return os.path.join(DOWNLOADS_DIR, f)
    raise FileNotFoundError("No image found in Downloads")

def create_visible_browser(x: int, y: int, w: int, h: int, lat: float, lng: float) -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("detach", True)
    driver = webdriver.Chrome(options=opts)
    driver.set_window_rect(x=x, y=y, width=w, height=h)

    driver.execute_cdp_cmd("Browser.grantPermissions", {
        "origin": APP_URL,
        "permissions": ["geolocation"]
    })
    driver.execute_cdp_cmd("Emulation.setGeolocationOverride", {
        "latitude": lat,
        "longitude": lng,
        "accuracy": 10
    })
    return driver

def js_click(driver, el):
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
    time.sleep(0.25)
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

def login_role(driver, email: str, password: str, expected_path: str):
    wait = WebDriverWait(driver, 15)
    driver.get(f"{APP_URL}/login")
    wait.until(EC.visibility_of_element_located((By.ID, "email"))).send_keys(email)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait.until(lambda d: expected_path in d.current_url)

def main():
    sw, sh = get_screen_size()
    hw, hh = sw // 2, sh // 2
    food_img = pick_food_image()
    print(f"Screen: {sw}x{sh} -> 4 quadrants of {hw}x{hh}", flush=True)
    print(f"Using Downloads image: {food_img}", flush=True)

    # Open 4 visible Chrome windows in a 2x2 grid
    donor = create_visible_browser(0, 0, hw, hh, *LOCATIONS["DONOR"])
    ngo = create_visible_browser(hw, 0, hw, hh, *LOCATIONS["NGO"])
    vol = create_visible_browser(0, hh, hw, hh, *LOCATIONS["VOLUNTEER_START"])
    admin = create_visible_browser(hw, hh, hw, hh, *LOCATIONS["ADMIN"])

    # Step 1: Log in to all 4 modules visibly
    print("Logging in all 4 modules...", flush=True)
    login_role(donor, *CREDENTIALS["DONOR"], "/donor")
    login_role(ngo, *CREDENTIALS["NGO"], "/ngo")
    login_role(vol, *CREDENTIALS["VOLUNTEER"], "/volunteer")
    login_role(admin, *CREDENTIALS["ADMIN"], "/admin")
    time.sleep(1.5)

    # Step 2 & 3: Donor posts food using image from Downloads
    print("Donor posting food donation with Downloads image...", flush=True)
    d_wait = WebDriverWait(donor, 20)
    donor.get(f"{APP_URL}/donor/post")
    d_wait.until(EC.presence_of_element_located((By.ID, "foodPhoto"))).send_keys(food_img)
    time.sleep(2.0)

    try:
        accept_ai = WebDriverWait(donor, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Suggestion')]"))
        )
        js_click(donor, accept_ai)
    except Exception:
        Select(donor.find_element(By.ID, "foodCategorySelect")).select_by_value("idli")

    set_react_input(donor, donor.find_element(By.ID, "quantity"), "40")
    Select(donor.find_element(By.ID, "unit")).select_by_value("plates")
    future_dt = (datetime.datetime.now() + datetime.timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M")
    set_react_input(donor, donor.find_element(By.ID, "expiryTime"), future_dt)
    set_react_input(donor, donor.find_element(By.ID, "pickupLocation"), "T. Nagar, Chennai")
    time.sleep(1.2)
    try:
        sug = WebDriverWait(donor, 4).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'GPS:')]")))
        js_click(donor, sug)
    except Exception:
        pass
    js_click(donor, donor.find_element(By.XPATH, "//button[@type='submit' and contains(., 'Submit Donation')]"))
    d_wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Donation Successfully Logged')]")))
    time.sleep(1.2)
    donor.get(f"{APP_URL}/donor/donations")

    # Step 2: NGO accepts donation
    print("NGO viewing & accepting match...", flush=True)
    n_wait = WebDriverWait(ngo, 15)
    ngo.get(f"{APP_URL}/ngo/matches")
    accept_btn = n_wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Donation')]")))
    js_click(ngo, accept_btn)
    n_wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Match Claimed')]")))
    time.sleep(1.5)

    # Step 2 & 4: Volunteer accepts, grants GPS permission & streams live route
    print("Volunteer starting delivery & real-time GPS tracking...", flush=True)
    v_wait = WebDriverWait(vol, 15)
    vol.get(f"{APP_URL}/volunteer")
    time.sleep(1.0)
    try:
        start_link = WebDriverWait(vol, 3).until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/volunteer/active']")))
        js_click(vol, start_link)
    except Exception:
        js_click(vol, v_wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Check Dispatch Queue')]"))))
        js_click(vol, v_wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept Pickup')]"))))
        time.sleep(1.0)
        vol.get(f"{APP_URL}/volunteer/active")

    js_click(vol, v_wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Enable Live Tracking')]"))))
    time.sleep(1.0)
    js_click(vol, v_wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Allow Real-Time Tracking')]"))))
    v_wait.until(EC.visibility_of_element_located((By.XPATH, "//button[contains(., 'GPS On')] | //*[contains(text(), 'Live GPS Active')]")))

    try:
        js_click(vol, vol.find_element(By.XPATH, "//button[contains(., 'Confirm Food Pickup')]"))
    except Exception:
        pass

    for idx, (lat, lng) in enumerate(VOLUNTEER_ROUTE_WAYPOINTS):
        vol.execute_cdp_cmd("Emulation.setGeolocationOverride", {
            "latitude": lat,
            "longitude": lng,
            "accuracy": 8
        })
        print(f"Live GPS Waypoint {idx+1}/{len(VOLUNTEER_ROUTE_WAYPOINTS)}: ({lat}, {lng})", flush=True)
        if idx == 1:
            admin.get(f"{APP_URL}/admin/users")
        elif idx == 2:
            ngo.get(f"{APP_URL}/ngo/history")
        elif idx == 3:
            admin.get(f"{APP_URL}/admin/donations")
        elif idx == 4:
            admin.get(f"{APP_URL}/admin")
        time.sleep(2.0)

    print("Live demo complete! All 4 visible Chrome windows remain open for inspection.", flush=True)

if __name__ == "__main__":
    main()
