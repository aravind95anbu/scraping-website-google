import time
import csv
import random
import logging
import re
from urllib.parse import urlparse, parse_qs
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException, ElementClickInterceptedException
from selenium.webdriver.common.keys import Keys
import pandas as pd
import os
import urllib.parse


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class SimplifiedGoogleMapsElectronicShopScraper:
    def __init__(self, headless=False):
        """Initialize the enhanced electronic shop scraper"""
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
        self.logger = logging.getLogger(__name__)

    def scrape_shops_comprehensive(self, location, max_results=25):
        """Comprehensive electronic shop scraping with multiple strategies"""
        driver = webdriver.Chrome(options=self.options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        all_shops = []
        all_urls = set()
        
        try:
            is_near_me = "near me" in location.lower()
            if is_near_me:
                search_terms = [
                    f"electronics shop near me",
                    f"electronics store near me",
                    f"mobile shop near me",
                    f"computer shop near me",
                    f"electronic goods store near me",
                    f"home appliances store near me"
                ]
                self.logger.info("🎯 Detected 'near me' search - will limit to ~15km radius")
            else:
                search_terms = [
                    f"electronics shop {location}",
                    f"electronics store {location}",
                    f"electronic goods shop {location}",
                    f"mobile shop {location}",
                    f"computer shop {location}",
                    f"home appliances store {location}",
                    f"electronic accessories shop {location}",
                    f"gadgets store {location}",
                    f"electronic repair shop {location}",
                    f"electronic mart {location}"
                ]
            
            for search_term in search_terms:
                try:
                    self.logger.info(f"Searching: {search_term}")
                    driver.get("https://www.google.com/maps")
                    time.sleep(random.uniform(2, 5))  # Random delay
                    search_box = WebDriverWait(driver, 15).until(
                        EC.element_to_be_clickable((By.ID, "searchboxinput"))
                    )
                    search_box.clear()
                    search_box.send_keys(search_term)
                    search_box.send_keys(Keys.ENTER)
                    time.sleep(random.uniform(3, 6))
                    
                    urls = self.enhanced_url_collection(driver, max_results)
                    new_urls = [url for url in urls if url not in all_urls]
                    all_urls.update(new_urls)
                    self.logger.info(f"Found {len(new_urls)} new shop URLs")
                    
                    if len(all_urls) >= max_results:
                        break
                except (TimeoutException, NoSuchElementException, WebDriverException) as e:
                    self.logger.error(f"Error with search term '{search_term}': {e}")
                    continue
            
            self.logger.info(f"Total unique shop URLs collected: {len(all_urls)}")
            url_list = list(all_urls)[:max_results]
            
            for i, url in enumerate(url_list):
                try:
                    self.logger.info(f"Processing shop {i+1}/{len(url_list)}: {url}")
                    driver.get(url)
                    time.sleep(random.uniform(3, 6))
                    shop_data = self.extract_complete_shop_data(driver)
                    if shop_data and shop_data.get('name') and shop_data['name'] != 'Results':
                        shop_data['category'] = 'Electronic Shop'
                        all_shops.append(shop_data)
                        self.logger.info(f"Successfully extracted: {shop_data['name']}")
                except (TimeoutException, WebDriverException) as e:
                    self.logger.error(f"Error processing URL {url}: {e}")
                    continue
        
        finally:
            driver.quit()
        
        return all_shops

    def enhanced_url_collection(self, driver, target_count):
        """Enhanced URL collection with dynamic scrolling"""
        shop_urls = set()
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='main']"))
            )
            time.sleep(random.uniform(2, 5))
            results_panel = driver.find_element(By.CSS_SELECTOR, "[role='main']")
            last_height = driver.execute_script("return arguments[0].scrollHeight", results_panel)
            
            while len(shop_urls) < target_count:
                links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
                for link in links:
                    try:
                        href = link.get_attribute('href')
                        if href and href not in shop_urls:
                            shop_urls.add(href)
                    except:
                        continue
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", results_panel)
                time.sleep(random.uniform(1, 3))
                new_height = driver.execute_script("return arguments[0].scrollHeight", results_panel)
                if new_height == last_height:
                    break
                last_height = new_height
        except (NoSuchElementException, TimeoutException) as e:
            self.logger.error(f"Error during URL collection: {e}")
            driver.execute_script("window.scrollBy(0, 500);")
            time.sleep(random.uniform(1, 3))
        
        return list(shop_urls)

    def extract_complete_shop_data(self, driver):
        """Extract essential shop data from Google Maps page"""
        shop_data = {}
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "h1"))
            )
            time.sleep(random.uniform(2, 5))
            
            
            name_selectors = ["h1.DUwDvf", "h1", "div[role='main'] h1"]
            for selector in name_selectors:
                try:
                    name_element = driver.find_element(By.CSS_SELECTOR, selector)
                    name_text = name_element.text.strip()
                    if name_text and len(name_text) > 1:
                        shop_data['name'] = name_text
                        break
                except NoSuchElementException:
                    continue
            
            
            address_selectors = ["[data-item-id='address']", ".rogA2c"]
            for selector in address_selectors:
                try:
                    address = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    shop_data['address'] = address
                    encoded_address = urllib.parse.quote(address)
                    shop_data['directions_url'] = f"https://www.google.com/maps/dir/?api=1&destination={encoded_address}"
                    break
                except NoSuchElementException:
                    shop_data['address'] = ''
                    shop_data['directions_url'] = ''
            
          
            try:
                phone = driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone']").text.strip()
                shop_data['phone'] = phone
            except NoSuchElementException:
                shop_data['phone'] = ''
            
           
            try:
                website_element = driver.find_element(By.CSS_SELECTOR, "[data-item-id='authority']")
                aria_label = website_element.get_attribute('aria-label') or ''
                if 'book' in aria_label.lower() or 'reserve' in aria_label.lower() or 'appointment' in aria_label.lower():
                    self.logger.warning(f"Skipping booking link: {aria_label}")
                    shop_data['website'] = ''
                else:
                    href = website_element.get_attribute('href')
                    if 'google.com/url' in href:
                        parsed = urlparse(href)
                        query = parse_qs(parsed.query)
                        website = query.get('q', [''])[0]
                    else:
                        website = href
                    shop_data['website'] = website
                    self.logger.info(f"Found valid website: {website}")
            except NoSuchElementException:
                shop_data['website'] = ''
                self.logger.warning("No valid website found for this shop")
            
            
            try:
                rating = driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-hidden]").text.strip()
                shop_data['rating'] = rating
                reviews_count = driver.find_element(By.CSS_SELECTOR, "div.F7nice span:last-child").text.strip()
                shop_data['reviews_count'] = reviews_count.replace('(', '').replace(')', '')
            except NoSuchElementException:
                shop_data['rating'] = ''
                shop_data['reviews_count'] = ''
      
            try:
                category = driver.find_element(By.CSS_SELECTOR, "button.DkEaL").text.strip()
                shop_data['category'] = category
            except NoSuchElementException:
                shop_data['category'] = 'Electronic Shop'
        
        except (TimeoutException, WebDriverException) as e:
            self.logger.error(f"Error extracting shop data: {e}")
        
        return shop_data

    def save_simplified_csv(self, shops, filename, base_dir='output'):
        """Save shop data to CSV in the specified base directory"""
        if not shops:
            self.logger.warning("No shop data to save")
            return 0
        
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        full_path = os.path.join(base_dir, filename)
        
        try:
            os.makedirs(base_dir, exist_ok=True)
        except OSError as e:
            self.logger.error(f"Failed to create directory {base_dir}: {e}")
            return 0
        shop_data = [
            {
                'name': shop.get('name', ''),
                'address': shop.get('address', ''),
                'phone': shop.get('phone', ''),
                'website': shop.get('website', ''),
                'rating': shop.get('rating', ''),
                'reviews_count': shop.get('reviews_count', ''),
                'category': shop.get('category', 'Electronic Shop'),
                'directions_url': shop.get('directions_url', '')
            }
            for shop in shops
        ]
        try:
            df = pd.DataFrame(shop_data)
            df.to_csv(full_path, index=False, encoding="utf-8-sig")
            self.logger.info(f"CSV saved to: {full_path}")
            return len(shop_data)
        except Exception as e:
            self.logger.error(f"Failed to save CSV to {full_path}: {e}")
            return 0

def scrape_electronic_shop(location, max_results):
    scraper = SimplifiedGoogleMapsElectronicShopScraper(headless=True)
    shops = scraper.scrape_shops_comprehensive(location, max_results)
    return shops