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

class SimplifiedGoogleMapsEbikeShowroomScraper:
    def __init__(self, headless=False):
        """Initialize the enhanced e-bike showroom scraper"""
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

    def scrape_showrooms_comprehensive(self, location, max_results=25):
        """Comprehensive e-bike showroom scraping with multiple strategies"""
        driver = webdriver.Chrome(options=self.options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        all_showrooms = []
        all_urls = set()
        
        try:
            is_near_me = "near me" in location.lower()
            if is_near_me:
                search_terms = [
                    f"electric bike showroom near me",
                    f"ebike dealer near me",
                    f"electric scooter showroom near me",
                    f"e bike store near me",
                    f"electric vehicle showroom near me"
                ]
                self.logger.info("🎯 Detected 'near me' search - will limit to ~15km radius")
            else:
                search_terms = [
                    f"electric bike showroom {location}",
                    f"ebike dealer {location}",
                    f"electric scooter showroom {location}",
                    f"e bike store {location}",
                    f"electric vehicle dealer {location}",
                    f"electric motorcycle showroom {location}",
                    f"battery bike showroom {location}",
                    f"ev showroom {location}",
                    f"electric two wheeler dealer {location}",
                    f"ebike shop {location}"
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
                    
                    urls = self.enhanced_url_collection(driver, max_results, is_near_me)
                    new_urls = [url for url in urls if url not in all_urls]
                    all_urls.update(new_urls)
                    self.logger.info(f"Found {len(new_urls)} new showroom URLs")
                    
                    if len(all_urls) >= max_results:
                        break
                except (TimeoutException, NoSuchElementException, WebDriverException) as e:
                    self.logger.error(f"Error with search term '{search_term}': {e}")
                    continue
            
            self.logger.info(f"Total unique showroom URLs collected: {len(all_urls)}")
            url_list = list(all_urls)[:max_results]
            
            for i, url in enumerate(url_list):
                try:
                    self.logger.info(f"Processing showroom {i+1}/{len(url_list)}: {url}")
                    driver.get(url)
                    time.sleep(random.uniform(3, 6))
                    showroom_data = self.extract_complete_showroom_data(driver)
                    if showroom_data and showroom_data.get('name') and showroom_data['name'] != 'Results':
                        showroom_data['category'] = 'E-Bike Showroom'
                        all_showrooms.append(showroom_data)
                        self.logger.info(f"Successfully extracted: {showroom_data['name']}")
                except (TimeoutException, WebDriverException) as e:
                    self.logger.error(f"Error processing URL {url}: {e}")
                    continue
        
        finally:
            driver.quit()
        
        return all_showrooms

    def enhanced_url_collection(self, driver, target_count, is_near_me):
        """Enhanced URL collection with dynamic scrolling"""
        showroom_urls = set()
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='main']"))
            )
            time.sleep(random.uniform(2, 5))
            results_panel = driver.find_element(By.CSS_SELECTOR, "[role='main']")
            last_height = driver.execute_script("return arguments[0].scrollHeight", results_panel)
            
            while len(showroom_urls) < target_count:
                links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
                for link in links:
                    try:
                        href = link.get_attribute('href')
                        if href and href not in showroom_urls:
                            showroom_urls.add(href)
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
        
        return list(showroom_urls)

    def extract_complete_showroom_data(self, driver):
        """Extract essential showroom data from Google Maps page"""
        showroom_data = {}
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
                        showroom_data['name'] = name_text
                        break
                except NoSuchElementException:
                    continue
            
      
            address_selectors = ["[data-item-id='address']", ".rogA2c"]
            for selector in address_selectors:
                try:
                    address = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    showroom_data['address'] = address
                    encoded_address = urllib.parse.quote(address)
                    showroom_data['directions_url'] = f"https://www.google.com/maps/dir/?api=1&destination={encoded_address}"
                    break
                except NoSuchElementException:
                    showroom_data['address'] = ''
                    showroom_data['directions_url'] = ''
            
        
            try:
                phone = driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone']").text.strip()
                showroom_data['phone'] = phone
            except NoSuchElementException:
                showroom_data['phone'] = ''
            
         
            try:
                website_element = driver.find_element(By.CSS_SELECTOR, "[data-item-id='authority']")
                aria_label = website_element.get_attribute('aria-label') or ''
                if 'book' in aria_label.lower() or 'reserve' in aria_label.lower() or 'appointment' in aria_label.lower():
                    self.logger.warning(f"Skipping booking link: {aria_label}")
                    showroom_data['website'] = ''
                else:
                    href = website_element.get_attribute('href')
                    if 'google.com/url' in href:
                        parsed = urlparse(href)
                        query = parse_qs(parsed.query)
                        website = query.get('q', [''])[0]
                    else:
                        website = href
                    showroom_data['website'] = website
                    self.logger.info(f"Found valid website: {website}")
            except NoSuchElementException:
                showroom_data['website'] = ''
                self.logger.warning("No valid website found for this showroom")
            
            
            try:
                rating = driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-hidden]").text.strip()
                showroom_data['rating'] = rating
                reviews_count = driver.find_element(By.CSS_SELECTOR, "div.F7nice span:last-child").text.strip()
                showroom_data['reviews_count'] = reviews_count.replace('(', '').replace(')', '')
            except NoSuchElementException:
                showroom_data['rating'] = ''
                showroom_data['reviews_count'] = ''
        
        except (TimeoutException, WebDriverException) as e:
            self.logger.error(f"Error extracting showroom data: {e}")
        
        return showroom_data

    def save_simplified_csv(self, showrooms, filename, base_dir='output'):
        """Save showroom data to CSV in the specified base directory"""
        if not showrooms:
            self.logger.warning("No showroom data to save")
            return 0
      
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        full_path = os.path.join(base_dir, filename)
       
        try:
            os.makedirs(base_dir, exist_ok=True)
        except OSError as e:
            self.logger.error(f"Failed to create directory {base_dir}: {e}")
            return 0
        showroom_data = [
            {
                'name': showroom.get('name', ''),
                'address': showroom.get('address', ''),
                'phone': showroom.get('phone', ''),
                'website': showroom.get('website', ''),
                'rating': showroom.get('rating', ''),
                'reviews_count': showroom.get('reviews_count', ''),
                'category': showroom.get('category', 'E-Bike Showroom'),
                'directions_url': showroom.get('directions_url', '')
            }
            for showroom in showrooms
        ]
        try:
            df = pd.DataFrame(showroom_data)
            df.to_csv(full_path, index=False, encoding="utf-8-sig")
            self.logger.info(f"CSV saved to: {full_path}")
            return len(showroom_data)
        except Exception as e:
            self.logger.error(f"Failed to save CSV to {full_path}: {e}")
            return 0

    def to_dict(self, showrooms):
        """Convert showrooms list to a list of dictionaries for Django"""
        return [
            {
                'name': showroom.get('name', ''),
                'address': showroom.get('address', ''),
                'phone': showroom.get('phone', ''),
                'website': showroom.get('website', ''),
                'rating': showroom.get('rating', ''),
                'reviews_count': showroom.get('reviews_count', ''),
                'category': showroom.get('category', 'E-Bike Showroom'),
                'directions_url': showroom.get('directions_url', '')
            }
            for showroom in showrooms
        ]

def scrape_ebike(location, max_results, csv_filename="showrooms.csv"):
    scraper = SimplifiedGoogleMapsEbikeShowroomScraper(headless=True)
    showrooms = scraper.scrape_showrooms_comprehensive(location, max_results)
    scraper.save_simplified_csv(showrooms, csv_filename)
    return scraper.to_dict(showrooms)