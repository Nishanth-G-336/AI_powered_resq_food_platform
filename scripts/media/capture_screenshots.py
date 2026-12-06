import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

def get_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--window-size=1280,900")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def capture_all():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    out_dir = os.path.join(root_dir, "assets", "screenshots")
    os.makedirs(out_dir, exist_ok=True)
    
    driver = get_driver()
    try:
        print("Navigating to login...")
        driver.get("http://127.0.0.1:5173/login")
        time.sleep(2)
        driver.save_screenshot(os.path.join(out_dir, "auth_login.png"))
        print("Captured auth_login.png")

        # Capture Register
        driver.get("http://127.0.0.1:5173/register")
        time.sleep(2)
        driver.save_screenshot(os.path.join(out_dir, "auth_register.png"))
        print("Captured auth_register.png")

        # 1. VOLUNTEER MODULE
        # Set localStorage for Volunteer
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
        
        # Volunteer Dashboard
        driver.get("http://127.0.0.1:5173/volunteer")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "volunteer_dashboard.png"))
        print("Captured volunteer_dashboard.png")

        # Volunteer Active Delivery
        driver.get("http://127.0.0.1:5173/volunteer/active")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "volunteer_active.png"))
        print("Captured volunteer_active.png")

        # Volunteer History
        driver.get("http://127.0.0.1:5173/volunteer/history")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "volunteer_history.png"))
        print("Captured volunteer_history.png")

        # 2. ADMIN MODULE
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

        # Admin Dashboard
        driver.get("http://127.0.0.1:5173/admin")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "admin_dashboard.png"))
        print("Captured admin_dashboard.png")

        # Admin Users
        driver.get("http://127.0.0.1:5173/admin/users")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "admin_users.png"))
        print("Captured admin_users.png")

        # Admin Donations / Audit
        driver.get("http://127.0.0.1:5173/admin/donations")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "admin_donations.png"))
        print("Captured admin_donations.png")

        # Admin System
        driver.get("http://127.0.0.1:5173/admin/system")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "admin_system.png"))
        print("Captured admin_system.png")

        # 3. DONOR POST FOOD FULL PAGE
        donor_user = {
            "id": 1,
            "name": "Chef Ramesh Kumar",
            "email": "donor@resq.org",
            "role": "DONOR",
            "organization_name": "Green Harvest Bakery"
        }
        driver.execute_script(f"""
            localStorage.setItem('resq_token', 'demo_donor_jwt_token_resq_2026');
            localStorage.setItem('resq_user', JSON.stringify({donor_user}));
        """)

        driver.get("http://127.0.0.1:5173/donor/post")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "donor_post_full.png"))
        print("Captured donor_post_full.png")

        driver.get("http://127.0.0.1:5173/donor")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "donor_dashboard.png"))
        print("Captured donor_dashboard.png")

        driver.get("http://127.0.0.1:5173/donor/donations")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "donor_my_donations.png"))
        print("Captured donor_my_donations.png")

        # 4. NGO MODULE
        ngo_user = {
            "id": 2,
            "name": "Sister Mary",
            "email": "ngo@resq.org",
            "role": "NGO",
            "organization_name": "Hope Foundation"
        }
        driver.execute_script(f"""
            localStorage.setItem('resq_token', 'demo_ngo_jwt_token_resq_2026');
            localStorage.setItem('resq_user', JSON.stringify({ngo_user}));
        """)

        driver.get("http://127.0.0.1:5173/ngo")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "ngo_dashboard.png"))
        print("Captured ngo_dashboard.png")

        driver.get("http://127.0.0.1:5173/ngo/matched")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "ngo_matched.png"))
        print("Captured ngo_matched.png")

        driver.get("http://127.0.0.1:5173/ngo/history")
        time.sleep(3)
        driver.save_screenshot(os.path.join(out_dir, "ngo_history.png"))
        print("Captured ngo_history.png")

    finally:
        driver.quit()

if __name__ == "__main__":
    capture_all()
