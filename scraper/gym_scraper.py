import time
import csv
import re  
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

class GymScraper:
    def __init__(self, headless=False):
        """Initialize the gym scraper"""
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
            "profile.default_content_setting_values.geolocation": 1   
        })
        
    def scrape_gyms_comprehensive(self, location, gym_type="gym", max_results=25):
        """Comprehensive gym scraping for various fitness facilities"""
        driver = webdriver.Chrome(options=self.options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        all_gyms = []
        all_urls = set()
        
        try:
            
            search_terms = self.get_gym_search_terms(gym_type, location)
            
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
                    
                    print(f"   Found {len(new_urls)} new gym URLs")
                    
                    if len(all_urls) >= max_results:
                        break
                        
                except Exception as e:
                    print(f"   Error with search term '{search_term}': {e}")
                    continue
            
            print(f"\n📊 Total unique gym URLs collected: {len(all_urls)}")
            
            url_list = list(all_urls)[:max_results]
            
            for i, url in enumerate(url_list):
                try:
                    print(f"\n🏋️ Processing gym {i+1}/{len(url_list)}...")
                    driver.get(url)
                    time.sleep(4)
                    
                    gym_data = self.extract_complete_gym_data(driver, url)  
                    
                    if gym_data and gym_data.get('name') and gym_data['name'] != 'Results':
                        gym_data['gym_type'] = gym_type
                        all_gyms.append(gym_data)
                        print(f"   ✅ {gym_data['name']}")
                        
                        if gym_data.get('phone'):
                            print(f"      📞 {gym_data['phone']}")
                        if gym_data.get('address'):
                            address_preview = gym_data['address'][:50] + "..." if len(gym_data['address']) > 50 else gym_data['address']
                            print(f"      📍 {address_preview}")
                        if gym_data.get('rating'):
                            print(f"      ⭐ {gym_data['rating']} ({gym_data.get('reviews_count', 'N/A')})")
                        if gym_data.get('membership_fee'):
                            print(f"      💰 {gym_data['membership_fee']}")
                        if gym_data.get('facilities'):
                            print(f"      🏋️ Facilities: {gym_data['facilities'][:50]}...")
                    else:
                        print(f"   ❌ Failed to extract valid data")
                    
                except Exception as e:
                    print(f"   ❌ Error processing gym {i+1}: {e}")
                    continue
            
            return all_gyms
            
        except Exception as e:
            print(f"Error in comprehensive scraping: {e}")
            return []
        finally:
            driver.quit()
    
    def get_gym_search_terms(self, gym_type, location):
        """Get search terms based on gym type"""
        base_terms = {
            'gym': [
                f"gym {location}",
                f"fitness center {location}",
                f"health club {location}",
                f"workout gym {location}",
                f"fitness club {location}",
                f"gymnasium {location}"
            ],
            'crossfit': [
                f"crossfit gym {location}",
                f"crossfit box {location}",
                f"crossfit training {location}",
                f"crossfit center {location}"
            ],
            'yoga': [
                f"yoga studio {location}",
                f"yoga center {location}",
                f"yoga classes {location}",
                f"yoga institute {location}"
            ],
            'pilates': [
                f"pilates studio {location}",
                f"pilates center {location}",
                f"pilates classes {location}"
            ],
            'martial_arts': [
                f"martial arts {location}",
                f"karate dojo {location}",
                f"boxing gym {location}",
                f"mma gym {location}",
                f"taekwondo {location}"
            ],
            'swimming': [
                f"swimming pool {location}",
                f"swim center {location}",
                f"aquatic center {location}"
            ]
        }
        
        return base_terms.get(gym_type, [f"{gym_type} {location}"])
    
    def enhanced_url_collection(self, driver, target_count):
        """Enhanced URL collection with aggressive scrolling"""
        gym_urls = []
        time.sleep(5)
        
        scroll_attempts = 0
        max_scroll_attempts = 30
        last_count = 0
        stagnant_scrolls = 0
        
        while scroll_attempts < max_scroll_attempts and len(gym_urls) < target_count:
            links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
            
            for link in links:
                try:
                    href = link.get_attribute('href')
                    if href and href not in gym_urls:
                        gym_urls.append(href)
                except:
                    continue
            
            current_count = len(gym_urls)
            if current_count == last_count:
                stagnant_scrolls += 1
                if stagnant_scrolls >= 3:
                    break
            else:
                stagnant_scrolls = 0
            last_count = current_count
            
            try:
                results_panel = driver.find_element(By.CSS_SELECTOR, "[role='feed']")
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", results_panel)
            except:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            scroll_attempts += 1
        
        return gym_urls[:target_count]
    
    def extract_complete_gym_data(self, driver, place_url):
        """Extract gym data from Google Maps page, including directions URL"""
        gym_data = {}
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "h1"))
            )
            time.sleep(3)
            
            name_selectors = ["h1.DUwDvf", "h1"]
            for selector in name_selectors:
                try:
                    name_element = driver.find_element(By.CSS_SELECTOR, selector)
                    name_text = name_element.text.strip()
                    if name_text and len(name_text) > 1:
                        gym_data['name'] = name_text
                        break
                except:
                    continue
            
          
            address_selectors = [
                "[data-item-id='address']",
                "button[data-item-id='address']"
            ]
            for selector in address_selectors:
                try:
                    address = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    gym_data['address'] = address
                    break
                except:
                    continue
            
            
            phone_selectors = [
                "[data-item-id*='phone']",
                "div.Io6YTe.fontBodyMedium[data-item-id*='phone']",
                "div[role='main'] div[contains(text(), '+')]"
            ]
            for selector in phone_selectors:
                try:
                    phone = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    if re.match(r'\+?\d[\d\s-]{8,}\d', phone):
                        gym_data['phone'] = phone
                        break
                except:
                    continue
            if 'phone' not in gym_data:
                gym_data['phone'] = ''

            
            website_selectors = [
                "[data-item-id='authority']",
                "a[href][data-item-id='authority']",
                "div[role='main'] a[href*='http']"
            ]
            for selector in website_selectors:
                try:
                    website = driver.find_element(By.CSS_SELECTOR, selector).get_attribute('href')
                    if website and website.startswith('http'):
                        gym_data['website'] = website
                        break
                except:
                    continue
            if 'website' not in gym_data:
                gym_data['website'] = ''

            rating_selectors = ["div.F7nice span[aria-hidden]", "span[role='img'][aria-label*='stars']"]
            for selector in rating_selectors:
                try:
                    rating = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    if rating and re.match(r'\d\.\d', rating):
                        gym_data['rating'] = rating
                        break
                except:
                    continue
            if 'rating' not in gym_data:
                gym_data['rating'] = ''

            reviews_selectors = ["div.F7nice span:last-child", "span[aria-label*='reviews']"]
            for selector in reviews_selectors:
                try:
                    reviews_count = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    reviews_count = re.sub(r'[^\d]', '', reviews_count)
                    if reviews_count.isdigit():
                        gym_data['reviews_count'] = reviews_count
                        break
                except:
                    continue
            if 'reviews_count' not in gym_data:
                gym_data['reviews_count'] = ''

            
            category_selectors = ["button.DkEaL", "div[role='main'] button[jsaction*='pane']"]
            for selector in category_selectors:
                try:
                    category = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    if category:
                        gym_data['category'] = category
                        break
                except:
                    continue
            if 'category' not in gym_data:
                gym_data['category'] = 'Gym'
            
            
            try:
                
                data_match = re.search(r'data=!4m7!3m6!1s0x[^:]+:0x[^!]+!8m2!3d([-\d.]+)!4d([-\d.]+)', place_url)
                if data_match:
                    lat = data_match.group(1)
                    lng = data_match.group(2)
                   
                    gym_data['directions_url'] = f"{place_url}&dirflg=d&dir_action=navigate&travelmode=driving&ll={lat}%2C{lng}"
                else:
                   
                    gym_data['directions_url'] = f"{place_url}&dirflg=d"
                print(f"   📍 Generated directions URL for {gym_data.get('name', 'Unknown')}")
            except Exception as e:
                logger.warning(f"Failed to generate directions URL: {e}")
                gym_data['directions_url'] = place_url  
        except Exception as e:
            print(f"   Error extracting gym data: {e}")
            return {}

        return gym_data if gym_data.get('name') else {}

    def save_gym_csv(self, gyms, filename, gym_type, base_dir='.'):
        """Save gym data to CSV with optional base directory"""
        if not gyms:
            return 0
        
       
        full_filename = os.path.join(base_dir, filename)
        full_dir = os.path.dirname(full_filename)
        
        os.makedirs(full_dir, exist_ok=True)
        gym_data = [
            {
                'name': gym.get('name', ''),
                'address': gym.get('address', ''),
                'phone': gym.get('phone', ''),
                'website': gym.get('website', ''),
                'rating': gym.get('rating', ''),
                'reviews_count': gym.get('reviews_count', ''),
                'category': gym.get('category', gym_type.capitalize()),
                'directions_url': gym.get('directions_url', '')  
            }
            for gym in gyms
        ]
        df = pd.DataFrame(gym_data)
        df.to_csv(full_filename, index=False, encoding="utf-8-sig")
        print(f"\n🔗 CSV FILE LOCATION: {full_filename}")
        return len(gym_data)

def scrape_gym_type(gym_type, location, max_results):
    scraper = GymScraper(headless=True)
    return scraper.scrape_gyms_comprehensive(location, gym_type, max_results)   