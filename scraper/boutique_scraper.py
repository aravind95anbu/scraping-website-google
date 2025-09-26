import time
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
import pandas as pd
import os
import urllib.parse

class SimplifiedGoogleMapsBoutiqueScraper:
    def __init__(self, headless=False):
        """Initialize the simplified boutique scraper"""
        self.options = Options()
        if headless:
            self.options.add_argument("--headless")
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option('useAutomationExtension', False)
        self.options.add_argument("--window-size=1920,1080")
        self.options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
    def scrape_boutiques_comprehensive(self, location, max_results=None):
        """Simplified boutique scraping focused on essential data only"""
        driver = webdriver.Chrome(options=self.options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        all_boutiques = []
        all_urls = set()
        
        try:
            is_near_me = "near me" in location.lower()
            if is_near_me:
                search_terms = [
                    f"boutique shops near me",
                    f"fashion boutiques near me",
                    f"designer boutiques near me",
                    f"clothing boutiques near me",
                    f"women's boutiques near me",
                    f"bridal boutiques near me"
                ]
                print("🎯 Detected 'near me' search - will limit to ~15km radius")
            else:
                search_terms = [
                    f"boutique shops {location}",
                    f"fashion boutiques {location}",
                    f"designer boutiques {location}",
                    f"clothing boutiques {location}",
                    f"women's boutiques {location}",
                    f"bridal boutiques {location}",
                    f"boutique stores {location}",
                    f"designer wear shops {location}",
                    f"fashion stores {location}",
                    f"ethnic wear boutiques {location}",
                    f"saree boutiques {location}",
                    f"men's boutiques {location}"
                ]
            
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
                    print(f"   Found {len(new_urls)} new boutique URLs")
                    
                    if max_results and len(all_urls) >= max_results:
                        break
                except Exception as e:
                    print(f"   Error with search term '{search_term}': {e}")
                    continue
            
            print(f"\n📊 Total unique boutique URLs collected: {len(all_urls)}")
            url_list = list(all_urls)[:max_results] if max_results else list(all_urls)
            
            for i, url in enumerate(url_list):
                try:
                    print(f"\n📍 Processing boutique {i+1}/{len(url_list)}...")
                    driver.get(url)
                    time.sleep(4)
                    boutique_data = self.extract_complete_boutique_data(driver)
                    if boutique_data and boutique_data.get('name') and boutique_data['name'] != 'Results':
                        boutique_data['category'] = 'Boutique'
                        all_boutiques.append(boutique_data)
                        print(f"   ✅ {boutique_data['name']}")
                except Exception as e:
                    print(f"   Error processing URL {url}: {e}")
                    continue
        
        finally:
            driver.quit()
        
        return all_boutiques

    def enhanced_url_collection(self, driver, target_count):
        """Enhanced URL collection with scrolling"""
        boutique_urls = []
        time.sleep(5)
        scroll_attempts = 0
        max_scroll_attempts = 10
        
        while scroll_attempts < max_scroll_attempts and (not target_count or len(boutique_urls) < target_count):
            links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
            for link in links:
                try:
                    href = link.get_attribute('href')
                    if href and href not in boutique_urls:
                        boutique_urls.append(href)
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
        
        return boutique_urls

    def extract_complete_boutique_data(self, driver):
        """Extract essential boutique data from Google Maps page"""
        boutique_data = {}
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
                        boutique_data['name'] = name_text
                        break
                except:
                    continue
            
            try:
                address = driver.find_element(By.CSS_SELECTOR, "[data-item-id='address']").text.strip()
                boutique_data['address'] = address
                encoded_address = urllib.parse.quote(address)
                boutique_data['directions_url'] = f"https://www.google.com/maps/dir/?api=1&destination={encoded_address}"
            except:
                boutique_data['address'] = ''
                boutique_data['directions_url'] = ''
         
            try:
                phone = driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone']").text.strip()
                boutique_data['phone'] = phone
            except:
                boutique_data['phone'] = ''
         
            try:
                website = driver.find_element(By.CSS_SELECTOR, "[data-item-id='authority']").get_attribute('href')
                boutique_data['website'] = website
            except:
                boutique_data['website'] = ''
           
            try:
                rating = driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-hidden]").text.strip()
                boutique_data['rating'] = rating
                reviews_count = driver.find_element(By.CSS_SELECTOR, "div.F7nice span:last-child").text.strip()
                boutique_data['reviews_count'] = reviews_count.replace('(', '').replace(')', '')
            except:
                boutique_data['rating'] = ''
                boutique_data['reviews_count'] = ''
            
            try:
                category = driver.find_element(By.CSS_SELECTOR, "button.DkEaL").text.strip()
                boutique_data['category'] = category
            except:
                boutique_data['category'] = 'Boutique'
        except Exception as e:
            print(f"   Error extracting boutique data: {e}")
        
        return boutique_data

    def save_simplified_csv(self, boutiques, filename):
        """Save boutique data to CSV"""
        if not boutiques:
            return 0
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        boutique_data = [
            {
                'name': boutique.get('name', ''),
                'address': boutique.get('address', ''),
                'phone': boutique.get('phone', ''),
                'website': boutique.get('website', ''),
                'rating': boutique.get('rating', ''),
                'reviews_count': boutique.get('reviews_count', ''),
                'category': boutique.get('category', 'Boutique'),
                'directions_url': boutique.get('directions_url', '')
            }
            for boutique in boutiques
        ]
        df = pd.DataFrame(boutique_data)
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        print(f"\n🔗 CSV FILE LOCATION: {filename}")
        return len(boutique_data)

def scrape_boutique(location, max_results):
    scraper = SimplifiedGoogleMapsBoutiqueScraper(headless=True)
    return scraper.scrape_boutiques_comprehensive(location, max_results)
