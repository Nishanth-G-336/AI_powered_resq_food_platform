import time
import os
import shutil
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def get_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--window-size=1280,900")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(options=chrome_options)

def capture_full_page(driver, out_path, min_height=850):
    time.sleep(2.5)
    scroll_height = driver.execute_script("return Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")
    target_height = max(min_height, min(int(scroll_height) + 40, 1800))
    driver.set_window_size(1280, target_height)
    time.sleep(0.8)
    driver.save_screenshot(out_path)
    print(f"Saved {out_path} ({os.path.getsize(out_path)} bytes) at 1280x{target_height}")

def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    out_dir = os.path.join(root_dir, "assets", "screenshots", "main_ui")
    art_dir = r"C:\Users\niran\.gemini\antigravity\brain\0a2996d5-0be2-45cb-849e-767b5d84c784"
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(art_dir, exist_ok=True)

    driver = get_driver()
    try:
        # 1. Login Page
        driver.get("http://localhost:5173/login")
        p_login = os.path.join(out_dir, "login_page.png")
        capture_full_page(driver, p_login, min_height=820)

        # 2. Volunteer Dashboard (Main UI only)
        volunteer_user = {
            "id": 3,
            "name": "Arun Kumar",
            "email": "volunteer@resq.org",
            "role": "VOLUNTEER",
            "organization_name": "ResQ City Responders"
        }
        driver.execute_script(f"""
            localStorage.setItem('resq_token', 'demo_volunteer_jwt_token_resq_2026');
            localStorage.setItem('resq_user', JSON.stringify({volunteer_user}));
        """)
        driver.get("http://localhost:5173/volunteer")
        p_vol = os.path.join(out_dir, "volunteer_dashboard.png")
        capture_full_page(driver, p_vol, min_height=900)

        # 3. Admin Dashboard (Main UI only)
        admin_user = {
            "id": 4,
            "name": "System Administrator",
            "email": "admin@resq.org",
            "role": "ADMIN",
            "organization_name": "ResQ Platform Operations HQ"
        }
        driver.execute_script(f"""
            localStorage.setItem('resq_token', 'demo_admin_jwt_token_resq_2026');
            localStorage.setItem('resq_user', JSON.stringify({admin_user}));
        """)
        driver.get("http://localhost:5173/admin")
        p_adm = os.path.join(out_dir, "admin_dashboard.png")
        capture_full_page(driver, p_adm, min_height=900)

        # Copy to artifact directory as well
        for fname in ["login_page.png", "volunteer_dashboard.png", "admin_dashboard.png"]:
            shutil.copy2(os.path.join(out_dir, fname), os.path.join(art_dir, fname))
            print(f"Copied {fname} to artifact directory.")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
