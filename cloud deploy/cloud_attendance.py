# Cloud Attendance Automation Script (Headless)
import time
import os
import sys
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class AttendanceAutomation:
    def __init__(self):
        # Configuration from Environment Variables (Best for Cloud)
        self.semester = os.environ.get("SEMESTER", "odd").lower() # Default to odd
        self.prn = os.environ.get("PRN", "24UCS056")
        
        # Date of Birth Config
        self.dob_day = os.environ.get("DOB_DAY", "10")
        self.dob_month = os.environ.get("DOB_MONTH", "08")
        self.dob_year = os.environ.get("DOB_YEAR", "2006")
        
        # Determine URL
        if self.semester == "even":
            self.url = "https://online.dkte.ac.in/newparents/index.php"
        elif self.semester == "odd":
            self.url = "https://online.dkte.ac.in/newparentsodd/index.php"
        else:
            self.url = "https://online.dkte.ac.in/newparentsodd/index.php" # Fallback

        self.driver = None
        self.results = [] 
        self.target_date = os.environ.get("TARGET_DATE") # Optional: DD-MM-YYYY
        if not self.target_date:
            self.target_date = datetime.now().strftime("%d-%m-%Y")

    def setup_driver(self):
        """Initializes the Chrome driver in Headless mode."""
        print("Setting up Chrome driver (Headless)...")
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new") # Modern headless mode
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    def login(self):
        """Performs the login action."""
        try:
            print(f"Navigating to login page: {self.url}")
            self.driver.get(self.url)

            # Handle initial popups
            try:
                close_btn = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CLASS_NAME, "uk-modal-close"))
                )
                close_btn.click()
            except TimeoutException:
                pass 

            print(f"Logging in with PRN: {self.prn}")
            
            # Enter PRN
            username_field = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.ID, "username"))
            )
            try:
                username_field.clear()
                username_field.send_keys(self.prn)
            except Exception:
                self.driver.execute_script("arguments[0].value = arguments[1];", username_field, self.prn)

            # Helper for select
            def select_option_safe(element_id, value):
                try:
                    select = Select(self.driver.find_element(By.ID, element_id))
                    try:
                        select.select_by_value(value)
                    except NoSuchElementException:
                        select.select_by_visible_text(value)
                except Exception as e:
                    print(f"Warning: Could not select {element_id}='{value}': {e}")

            select_option_safe("dd", self.dob_day)
            select_option_safe("mm", self.dob_month)
            select_option_safe("yyyy", self.dob_year)

            # Click Login
            login_btn = self.driver.find_element(By.CLASS_NAME, "cn-login-btn")
            login_btn.click()

            # Handle Post-Login Popups
            print("Waiting for dashboard...")
            try:
                # Wait for potential modals or dashboard element
                WebDriverWait(self.driver, 10).until(
                    lambda d: d.find_elements(By.CLASS_NAME, "uk-modal-close") or 
                              d.find_elements(By.CLASS_NAME, "uk-card-header")
                )
                modals = self.driver.find_elements(By.CLASS_NAME, "uk-modal-close")
                for modal in modals:
                    if modal.is_displayed():
                        modal.click()
                        time.sleep(1)
            except Exception:
                pass

        except Exception as e:
            print(f"Login failed: {e}")
            raise

    def scrape_courses(self):
        """Scrapes the list of courses to check."""
        print("Finding Course Registration link...")
        try:
            # Try finding the link
            try:
                course_link = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//a[contains(., 'Course registration')]"))
                )
                self.driver.execute_script("arguments[0].click();", course_link)
            except Exception:
                # Fallback: check all links
                links = self.driver.find_elements(By.TAG_NAME, "a")
                found = False
                for link in links:
                    if "Course registration" in link.get_attribute("textContent"):
                        self.driver.execute_script("arguments[0].click();", link)
                        found = True
                        break
                if not found:
                    print("Could not find Course Registration link.")
                    return []
            
            # Wait for table
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "uk-table"))
            )
            
            rows = self.driver.find_elements(By.CSS_SELECTOR, "table.uk-table tbody tr")
            if not rows:
                 rows = self.driver.find_elements(By.CSS_SELECTOR, "table.uk-table tr")[1:]

            courses = []
            for row in rows:
                cols = row.find_elements(By.TAG_NAME, "td")
                if len(cols) >= 3:
                    code = cols[0].text.strip() or cols[0].get_attribute("textContent").strip()
                    name = cols[1].text.strip() or cols[1].get_attribute("textContent").strip()
                    
                    # Find attendance URL
                    url = None
                    try:
                        # Look for button/link
                        links = row.find_elements(By.TAG_NAME, "a")
                        for l in links:
                            if "attendencelist" in (l.get_attribute('href') or ""):
                                url = l.get_attribute('href')
                                break
                    except Exception:
                        pass
                    
                    if url:
                        courses.append({"code": code, "name": name, "url": url})

            print(f"Found {len(courses)} courses.")
            return courses

        except Exception as e:
            print(f"Error scraping courses: {e}")
            return []

    def navigate_via_dashboard(self, course):
        """Navigate via dashboard to reset context."""
        try:
            # Go to dashboard home if not there
            if "index.php" not in self.driver.current_url:
                self.driver.get(self.url)
            
            # Simple check if logged out
            if len(self.driver.find_elements(By.ID, "username")) > 0:
                self.login()

            # Wait for table
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "uk-table")))
            
            rows = self.driver.find_elements(By.CSS_SELECTOR, "table.uk-table tr")
            for row in rows:
                if course['code'].lower() in row.get_attribute("textContent").lower():
                    links = row.find_elements(By.TAG_NAME, "a")
                    for l in links:
                        if "attendencelist" in (l.get_attribute("href") or ""):
                             self.driver.execute_script("arguments[0].scrollIntoView(true);", l)
                             time.sleep(0.5)
                             self.driver.execute_script("arguments[0].click();", l)
                             return True
            return False
        except Exception:
            return False

    def check_attendance(self):
        try:
            courses = self.scrape_courses()
            if not courses:
                print("No courses found.")
                return

            print(f"Checking attendance for date: {self.target_date}")
            
            for i, course in enumerate(courses):
                print(f"Processing {course['code']}...")
                
                # Navigation Logic
                nav_success = False
                
                # 1. Try Top Nav if not first course
                if i > 0:
                    try:
                        links = self.driver.find_elements(By.CSS_SELECTOR, "ul.uk-tab li a")
                        for l in links:
                            if course['code'] == l.get_attribute("textContent").strip():
                                self.driver.execute_script("arguments[0].click();", l)
                                WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "uk-table")))
                                nav_success = True
                                break
                    except Exception:
                        pass

                # 2. Dashboard fallback
                if not nav_success:
                    if not self.navigate_via_dashboard(course):
                         self.driver.get(course['url'])

                # Check Session
                if len(self.driver.find_elements(By.ID, "username")) > 0:
                    self.login()
                    self.navigate_via_dashboard(course)

                # Find Status
                status = "Not Found"
                try:
                    WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
                    tables = self.driver.find_elements(By.TAG_NAME, "table")
                    found_statuses = []
                    
                    for table in tables:
                        rows = table.find_elements(By.TAG_NAME, "tr")
                        for row in rows:
                            if self.target_date in row.text:
                                row_text = row.text.lower()
                                current_s = "Unknown"
                                if "absent" in row_text or "uk-label-danger" in row.get_attribute("innerHTML"):
                                    current_s = "Absent"
                                elif "present" in row_text or "uk-label-success" in row.get_attribute("innerHTML"):
                                    current_s = "Present"
                                found_statuses.append(current_s)
                    
                    if found_statuses:
                        status = ", ".join(found_statuses)

                except Exception as e:
                     print(f"Error checking status: {e}")
                     status = "Error"

                self.results.append({
                    "code": course['code'],
                    "name": course['name'],
                    "status": status
                })
                print(f"  > Result: {status}")

        except Exception as e:
            print(f"Global error: {e}")

    def generate_report(self):
        """Prints a summary to stdout and saves a simple log file."""
        print("\n" + "="*40)
        print(f"ATTENDANCE REPORT: {self.target_date}")
        print("="*40)
        
        absent_count = 0
        
        for res in self.results:
            symbol = "[P]"
            if "Absent" in res['status']:
                symbol = "[!ABSENT!]"
                absent_count += 1
            elif "Error" in res['status'] or "Not Found" in res['status']:
                symbol = "[?]"
                
            print(f"{symbol} {res['code']} - {res['name']}: {res['status']}")
            
        print("-"*40)
        print(f"Total Absences: {absent_count}")
        print("="*40)
        
        # Save to file
        with open("attendance_log.txt", "a") as f:
            f.write(f"\nDate: {self.target_date} | Absences: {absent_count}\n")
            for res in self.results:
                f.write(f"{res['code']}: {res['status']}\n")

    def run(self):
        try:
            self.setup_driver()
            self.login()
            self.check_attendance()
            self.generate_report()
        finally:
            if self.driver:
                self.driver.quit()

if __name__ == "__main__":
    bot = AttendanceAutomation()
    bot.run()
