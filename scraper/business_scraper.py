# import time
# import csv
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.chrome.options import Options
# from selenium.common.exceptions import TimeoutException, NoSuchElementException
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.common.action_chains import ActionChains
# import pandas as pd
# import re
# import os
# import urllib.parse

# class BusinessScraper:
#     def __init__(self, headless=False):
#         """Initialize the business scraper"""
#         self.options = Options()
#         if headless:
#             self.options.add_argument("--headless")
        
#         self.options.add_argument("--no-sandbox")
#         self.options.add_argument("--disable-dev-shm-usage")
#         self.options.add_argument("--disable-blink-features=AutomationControlled")
#         self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
#         self.options.add_experimental_option('useAutomationExtension', False)
#         self.options.add_argument("--window-size=1920,1080")
#         self.options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
#     def scrape_businesses_comprehensive(self, location, business_type, max_results=25):
#         """Comprehensive business scraping for startups, manufacturing, and consultants"""
#         driver = webdriver.Chrome(options=self.options)
#         driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
#         all_businesses = []
#         all_urls = set()
        
#         try:
#             # Define search terms based on business type
#             search_terms = self.get_search_terms(business_type, location)
            
#             for search_term in search_terms:
#                 try:
#                     print(f"\n🔍 Searching: {search_term}")
                    
#                     driver.get("https://www.google.com/maps")
#                     time.sleep(3)
                    
#                     search_box = WebDriverWait(driver, 15).until(
#                         EC.element_to_be_clickable((By.ID, "searchboxinput"))
#                     )
#                     search_box.clear()
#                     search_box.send_keys(search_term)
#                     search_box.send_keys(Keys.ENTER)
#                     time.sleep(5)
                    
#                     urls = self.enhanced_url_collection(driver, max_results)
#                     new_urls = [url for url in urls if url not in all_urls]
#                     all_urls.update(new_urls)
                    
#                     print(f"   Found {len(new_urls)} new business URLs")
                    
#                     if len(all_urls) >= max_results:
#                         break
                        
#                 except Exception as e:
#                     print(f"   Error with search term '{search_term}': {e}")
#                     continue
            
#             print(f"\n📊 Total unique business URLs collected: {len(all_urls)}")
#             url_list = list(all_urls)[:max_results]
            
#             for i, url in enumerate(url_list):
#                 try:
#                     print(f"\n📍 Processing business {i+1}/{len(url_list)}...")
#                     driver.get(url)
#                     time.sleep(4)
#                     business_data = self.extract_complete_business_data(driver)
#                     if business_data and business_data.get('name') and business_data['name'] != 'Results':
#                         business_data['category'] = business_type.capitalize()
#                         all_businesses.append(business_data)
#                         print(f"   ✅ {business_data['name']}")
#                 except Exception as e:
#                     print(f"   Error processing URL {url}: {e}")
#                     continue
        
#         finally:
#             driver.quit()
        
#         return all_businesses

#     def get_search_terms(self, business_type, location):
#         """Get search terms based on business type"""
#         base_terms = {
#             'startup': [
#                 f"startup companies {location}",
#                 f"tech startups {location}",
#             ],
#             'manufacturing': [
#                 f"manufacturing companies {location}",
#                 f"industrial units {location}",
#             ],
#             'consultant': [
#                 f"business consultants {location}",
#                 f"management consultants {location}",
#             ]
#         }
        
#         return base_terms.get(business_type, [f"{business_type} {location}"])

#     def enhanced_url_collection(self, driver, target_count):
#         """Enhanced URL collection with scrolling"""
#         business_urls = []
#         time.sleep(5)
        
#         scroll_attempts = 0
#         max_scroll_attempts = 10
        
#         while scroll_attempts < max_scroll_attempts and len(business_urls) < target_count:
#             links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
            
#             for link in links:
#                 try:
#                     href = link.get_attribute('href')
#                     if href and href not in business_urls:
#                         business_urls.append(href)
#                 except:
#                     continue
            
#             try:
#                 results_panel = driver.find_element(By.CSS_SELECTOR, "[role='main']")
#                 driver.execute_script("arguments[0].scrollTop += 500;", results_panel)
#                 time.sleep(2)
#             except:
#                 driver.execute_script("window.scrollBy(0, 500);")
#                 time.sleep(2)
            
#             scroll_attempts += 1
        
#         return business_urls
    
#     def extract_complete_business_data(self, driver):
#         """Extract business data from Google Maps page"""
#         business_data = {}
        
#         try:
#             WebDriverWait(driver, 10).until(
#                 EC.presence_of_element_located((By.TAG_NAME, "h1"))
#             )
#             time.sleep(3)
            
#             # Extract name
#             name_selectors = ["h1.DUwDvf", "h1"]
#             for selector in name_selectors:
#                 try:
#                     name_element = driver.find_element(By.CSS_SELECTOR, selector)
#                     name_text = name_element.text.strip()
#                     if name_text and len(name_text) > 1:
#                         business_data['name'] = name_text
#                         break
#                 except:
#                     continue
            
#             # Address
#             try:
#                 address = driver.find_element(By.CSS_SELECTOR, "[data-item-id='address']").text.strip()
#                 business_data['address'] = address
#                 encoded_address = urllib.parse.quote(address)
#                 business_data['directions_url'] = f"https://www.google.com/maps/dir/?api=1&destination={encoded_address}"
#             except:
#                 business_data['address'] = ''
#                 business_data['directions_url'] = ''
#             # Phone
#             try:
#                 phone = driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone']").text.strip()
#                 business_data['phone'] = phone
#             except:
#                 business_data['phone'] = ''
#             # Website
#             try:
#                 website = driver.find_element(By.CSS_SELECTOR, "[data-item-id='authority']").get_attribute('href')
#                 business_data['website'] = website
#             except:
#                 business_data['website'] = ''
#             # Rating and reviews
#             try:
#                 rating = driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-hidden]").text.strip()
#                 business_data['rating'] = rating
#                 reviews_count = driver.find_element(By.CSS_SELECTOR, "div.F7nice span:last-child").text.strip()
#                 business_data['reviews_count'] = reviews_count.replace('(', '').replace(')', '')
#             except:
#                 business_data['rating'] = ''
#                 business_data['reviews_count'] = ''
#         except Exception as e:
#             print(f"   Error extracting business data: {e}")
            
#         return business_data

#     def save_business_csv(self, businesses, filename, business_type):
#         """Save business data to CSV"""
#         if not businesses:
#             return 0
#         os.makedirs(os.path.dirname(filename), exist_ok=True)
#         business_data = [
#             {
#                 'name': business.get('name', ''),
#                 'address': business.get('address', ''),
#                 'phone': business.get('phone', ''),
#                 'website': business.get('website', ''),
#                 'rating': business.get('rating', ''),
#                 'reviews_count': business.get('reviews_count', ''),
#                 'category': business.get('category', business_type.capitalize()),
#                 'directions_url': business.get('directions_url', '')
#             }
#             for business in businesses
#         ]
#         df = pd.DataFrame(business_data)
#         df.to_csv(filename, index=False, encoding="utf-8-sig")
#         print(f"\n🔗 CSV FILE LOCATION: {filename}")
#         return len(business_data)

# def scrape_business_type(business_type, location, max_results=25):
#     """Main function to scrape specific business type"""
#     scraper = BusinessScraper(headless=True)
    
#     print(f"\n🚀 Starting {business_type} scraping in {location}")
#     print(f"📊 Target: {max_results} businesses")
    
#     businesses = scraper.scrape_businesses_comprehensive(location, business_type, max_results)
    
#     if businesses:
#         filename = f'{business_type}_{location.replace(" ", "_").replace(",", "").lower()}_businesses.csv'
#         valid_count = scraper.save_business_csv(businesses, filename, business_type)
#         return businesses
#     else:
#         print(f"❌ No {business_type} businesses found")
#         return []

# def main():
#     print("📈 Google Maps Business Scraper")
#     print("=" * 55)
#     print("Business Types Available:")
#     print("1. Startup Companies")
#     print("2. Manufacturing Companies")
#     print("3. Business Consultants")
#     print("4. All Business Types")
    
#     choice = input("\nChoose business type (1-4, default=1): ").strip() or "1"
#     location = input("Enter location (e.g., 'Chennai Tamil Nadu'): ")
#     max_results = int(input("Max results per type (default=25): ") or "25")
    
#     business_types = {
#         "1": ["startup"],
#         "2": ["manufacturing"],
#         "3": ["consultant"],
#         "4": ["startup", "manufacturing", "consultant"]
#     }
    
#     types_to_scrape = business_types.get(choice, ["startup"])
    
#     all_results = {}
#     all_file_paths = []
    
#     for business_type in types_to_scrape:
#         print(f"\n" + "="*60)
#         print(f"SCRAPING {business_type.upper().replace('_', ' ')} COMPANIES")
#         print(f"="*60)
        
#         results = scrape_business_type(business_type, location, max_results)
#         all_results[business_type] = results
        
#         if results:
#             filename = f'{business_type}_{location.replace(" ", "_").replace(",", "").lower()}_businesses.csv'
#             all_file_paths.append(os.path.abspath(filename))
        
#         print(f"\n✅ Completed {business_type.replace('_', ' ')} scraping: {len(results)} businesses found")
        
#         # Add delay between business types
#         if len(types_to_scrape) > 1:
#             time.sleep(10)
    
#     # Final Summary with all file paths
#     total_businesses = sum(len(results) for results in all_results.values())
#     print(f"\n🎉 FINAL SUMMARY:")
#     print(f"=" * 60)
#     print(f"Total businesses scraped: {total_businesses}")
    
#     for business_type, results in all_results.items():
#         if results:
#             print(f"{business_type.replace('_', ' ').capitalize()}: {len(results)} businesses")
    
#     if all_file_paths:
#         print(f"\n📁 ALL CSV FILES CREATED:")
#         print(f"=" * 60)
#         for i, file_path in enumerate(all_file_paths, 1):
#             print(f"{i}. {file_path}")
        
#         print(f"\n🔗 COPY THESE PATHS TO ACCESS YOUR FILES:")
#         for file_path in all_file_paths:
#             print(file_path)

# if __name__ == "__main__":
#     main()




import time
import csv
import re  # Added for URL parsing
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

class BusinessScraper:
    def __init__(self, headless=False):
        """Initialize the business scraper"""
        self.options = Options()
        if headless:
            self.options.add_argument("--headless")
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option('useAutomationExtension', False)
        self.options.add_argument("--window-size=1920,1080")
        self.options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")
        self.options.add_experimental_option("prefs", {
            "profile.default_content_setting_values.geolocation": 1  # Allow geolocation
        })
        
    def scrape_business_type(self, business_type, location, max_results=25):
        """Comprehensive business scraping for various business types"""
        driver = webdriver.Chrome(options=self.options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        all_businesses = []
        all_urls = set()
        
        try:
            if 'near me' in location.lower():
                driver.execute_cdp_cmd('Emulation.setGeolocationOverride', {
                    "latitude": 13.0827,
                    "longitude": 80.2707,
                    "accuracy": 100
                })
            search_terms = self.get_business_search_terms(business_type, location)
            
            for search_term in search_terms:
                try:
                    print(f"\n🔍 Searching: {search_term}")
                    
                    driver.get("https://www.google.com/maps")
                    time.sleep(3)
                    
                    search_box = WebDriverWait(driver, 15).until(
                        EC.element_to_be_clickable((By.ID, "searchboxinput"))
                    )
                    search_box.clear()
                    search_box.send_keys(search_term)
                    search_box.send_keys(Keys.ENTER)
                    time.sleep(5)
                    
                    urls = self.enhanced_url_collection(driver, max_results)
                    new_urls = [url for url in urls if url not in all_urls]
                    all_urls.update(new_urls)
                    
                    print(f"   Found {len(new_urls)} new business URLs")
                    
                    if len(all_urls) >= max_results:
                        break
                        
                except Exception as e:
                    print(f"   Error with search term '{search_term}': {e}")
                    logger.error(f"Search term error: {str(e)}")
                    continue
            
            print(f"\n📊 Total unique business URLs collected: {len(all_urls)}")
            
            url_list = list(all_urls)[:max_results]
            
            for i, url in enumerate(url_list):
                try:
                    print(f"   Processing URL {i+1}/{len(url_list)}: {url}")
                    driver.get(url)
                    time.sleep(3)
                    
                    business_data = self.extract_complete_business_data(driver, url)  # Pass URL for directions
                    if business_data.get('name'):
                        all_businesses.append(business_data)
                except Exception as e:
                    print(f"   Error processing URL {url}: {e}")
                    logger.error(f"URL processing error: {str(e)}")
                    continue
        except Exception as e:
            logger.error(f"Scraping error: {str(e)}")
            print(f"Debug: {driver.page_source}")
        finally:
            driver.quit()
        
        return all_businesses
    
    def get_business_search_terms(self, business_type, location):
        """Get search terms based on business type"""
        base_terms = {
            'startup': [
                f"startup companies {location}",
                f"tech startups {location}",
                f"startup offices {location}",
            ],
            'manufacturing': [
                f"manufacturing companies {location}",
                f"factory {location}",
                f"production units {location}",
            ],
            'consultant': [
                f"business consultants {location}",
                f"management consultants {location}",
                f"consulting firms {location}",
            ]
        }
        
        return base_terms.get(business_type, [f"{business_type} {location}"])
    
    def enhanced_url_collection(self, driver, target_count):
        """Enhanced URL collection with scrolling"""
        business_urls = []
        time.sleep(5)
        
        scroll_attempts = 0
        max_scroll_attempts = 10
        
        while scroll_attempts < max_scroll_attempts and len(business_urls) < target_count:
            links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
            
            for link in links:
                try:
                    href = link.get_attribute('href')
                    if href and href not in business_urls:
                        business_urls.append(href)
                except:
                    continue
            
            try:
                results_panel = driver.find_element(By.CSS_SELECTOR, "[role='main']")
                driver.execute_script("arguments[0].scrollTop += 500;", results_panel)
                time.sleep(2)
            except:
                driver.execute_script("window.scrollBy(0, 500);")
                time.sleep(2)
            
            scroll_attempts += 1
        
        return business_urls[:target_count]
    
    def extract_complete_business_data(self, driver, place_url):
        """Extract business data from Google Maps page, including directions URL"""
        business_data = {}
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "h1"))
            )
            time.sleep(3)
            
            # Extract name (unchanged)
            name_selectors = ["h1.DUwDvf", "h1.x3AX1-LfntMc-header-title-title", "h1", ".qrShPb", ".x3AX1-LfntMc-header-title-title"]
            for selector in name_selectors:
                try:
                    name_element = driver.find_element(By.CSS_SELECTOR, selector)
                    name_text = name_element.text.strip()
                    if name_text and len(name_text) > 1:
                        business_data['name'] = name_text
                        break
                except:
                    continue
            
     
            address_selectors = [
                "button[data-item-id='address'] .Io6YTe",
                "button[data-item-id='address'] span",
                "[data-item-id='address'] .Io6YTe",
                "button[aria-label*='Address'] .fontBodyMedium",
                ".rogA2c[data-item-id='address']"
            ]
            for selector in address_selectors:
                try:
                    address_element = driver.find_element(By.CSS_SELECTOR, selector)
                    address_text = address_element.text.strip()
                    if address_text and len(address_text) > 10:
                        business_data['address'] = address_text
                        break
                except:
                    continue
           
            phone_selectors = [
                "button[data-item-id*='phone'] .Io6YTe",
                "button[data-item-id*='phone'] span",
                "a[href^='tel:']",
                "button[aria-label*='phone'] .fontBodyMedium",
                "span[dir='ltr']"
            ]
            for selector in phone_selectors:
                try:
                    phone_element = driver.find_element(By.CSS_SELECTOR, selector)
                    if phone_element.tag_name.lower() == 'a':
                        href = phone_element.get_attribute('href')
                        if href and href.startswith('tel:'):
                            business_data['phone'] = href.replace('tel:', '').strip()
                            break
                    else:
                        phone_text = phone_element.text.strip()
                        if phone_text and re.search(r'[\+\d\s\-\(\)]{8,}', phone_text):  # Fixed: full regex
                            business_data['phone'] = phone_text
                            break
                except:
                    continue
            
            website_selectors = [
                'a[data-item-id="authority"]',
                'button[data-item-id="authority"]',
                'a[data-value="Website"]',
                'a[href^="http"]:not([href*="google"]):not([href*="maps"])',
                'button[aria-label*="Website"]',
                '.CsEnBe a'
            ]
            for selector in website_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.tag_name.lower() == 'a':
                            href = element.get_attribute('href')
                            if href and 'google' not in href.lower():
                                business_data['website'] = href
                                break
                    if 'website' in business_data:
                        break
                except:
                    continue
          
            rating_selectors = [".MW4etd", "span.ceNzKf", ".fontDisplayLarge", "[data-value]", ".Ob2kfd .ceNzKf", "div[role='img'][aria-label*='star']", "span[aria-label*='star']"]
            for selector in rating_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip()
                        if text and 0 <= float(text) <= 5:
                            business_data['rating'] = text
                            break
                    if 'rating' in business_data:
                        break
                except:
                    continue
            
            reviews_count = ""
            review_selectors = ["button[aria-label*='review']", "span[aria-label*='review']", "a[href*='review']", ".UY7F9"]
            for selector in review_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip()
                        number_match = re.search(r'(\d+(?:,\d+)*)\s*review', text.lower())
                        if number_match:
                            reviews_count = number_match.group(1)
                            break
                    if reviews_count:
                        business_data['reviews_count'] = reviews_count
                        break
                except:
                    continue
            
            try:
                email_elements = driver.find_elements(By.CSS_SELECTOR, 'a[href^="mailto:"]')
                if email_elements:
                    href = email_elements[0].get_attribute('href')
                    business_data['email'] = href.replace('mailto:', '').strip()
                else:
                    page_text = driver.page_source
                    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                    email_matches = re.findall(email_pattern, page_text)
                    if email_matches:
                        business_data['email'] = email_matches[0]
            except:
                business_data['email'] = ''
            
            try:
                hours_selectors = [
                    "button[data-item-id='oh'] .Io6YTe",
                    "button[aria-label*='Hours'] .fontBodyMedium",
                    ".t39EBf .G8aQO"
                ]
                for selector in hours_selectors:
                    try:
                        hours_element = driver.find_element(By.CSS_SELECTOR, selector)
                        hours_text = hours_element.text.strip()
                        if hours_text:
                            business_data['hours'] = hours_text
                            break
                    except:
                        continue
            except:
                business_data['hours'] = ''
            
            category_selectors = ["button[jsaction*='pane.category'] .DkEaL", ".DkEaL", ".YhemCb"]
            for selector in category_selectors:
                try:
                    category_element = driver.find_element(By.CSS_SELECTOR, selector)
                    category_text = category_element.text.strip()
                    if category_text and len(category_text) < 100:
                        business_data['category'] = category_text
                        break
                except:
                    continue
            if 'category' not in business_data:
                business_data['category'] = ''
            
            
            try:
              
                data_match = re.search(r'data=!4m7!3m6!1s0x[^:]+:0x[^!]+!8m2!3d([-\d.]+)!4d([-\d.]+)', place_url)
                if data_match:
                    lat = data_match.group(1)
                    lng = data_match.group(2)
                   
                    business_data['directions_url'] = f"{place_url}&dirflg=d&dir_action=navigate&travelmode=driving&ll={lat}%2C{lng}"
                else:
                    
                    business_data['directions_url'] = f"{place_url}&dirflg=d"
                print(f"   📍 Generated directions URL for {business_data.get('name', 'Unknown')}")
            except Exception as e:
                logger.warning(f"Failed to generate directions URL: {e}")
                business_data['directions_url'] = place_url  
                
        except Exception as e:
            print(f"   Error extracting business data: {e}")
            logger.error(f"Data extraction error: {str(e)}")
            
        return business_data

    def save_simplified_csv(self, businesses, filename, business_type=None, base_dir='.'):
        """Save business data to CSV with optional base directory for path consistency"""
        if not businesses:
            return 0
        
        
        full_filename = os.path.join(base_dir, filename)
        full_dir = os.path.dirname(full_filename)
        
        
        os.makedirs(full_dir, exist_ok=True)
        
        business_data = [
            {
                'name': business.get('name', ''),
                'address': business.get('address', ''),
                'phone': business.get('phone', ''),
                'email': business.get('email', ''),
                'website': business.get('website', ''),
                'rating': business.get('rating', ''),
                'reviews_count': business.get('reviews_count', ''),
                'hours': business.get('hours', ''),
                'category': business.get('category', business_type.capitalize() if business_type else ''),
                'directions_url': business.get('directions_url', '')  
            }
            for business in businesses
        ]
        df = pd.DataFrame(business_data)
        df.to_csv(full_filename, index=False, encoding="utf-8-sig")
        print(f"\n🔗 CSV FILE LOCATION: {full_filename}")
        return len(business_data)

def scrape_business_type(business_type, location, max_results):
    scraper = BusinessScraper(headless=False)
    businesses = scraper.scrape_business_type(business_type, location, max_results)
    if businesses:
        filename = f'{business_type}_{location.replace(" ", "_").replace(",", "").lower()}_businesses.csv'
        scraper.save_simplified_csv(businesses, filename, business_type, base_dir='.') 
    return businesses


if __name__ == "__main__":
    
    pass