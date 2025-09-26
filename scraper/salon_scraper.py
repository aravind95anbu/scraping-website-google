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


class EnhancedGoogleMapsScraper:
    def __init__(self, headless=False):
        """Initialize the enhanced scraper"""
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

    def scrape_salons_comprehensive(self, location, max_results=25):
        """Comprehensive salon scraping with multiple strategies"""
        driver = webdriver.Chrome(options=self.options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        all_salons = []
        all_urls = set()
        
        try:
            search_terms = [
                f"hair salons {location}",
                f"beauty salons {location}",
                f"unisex salons {location}",
                f"hair cutting {location}",
                f"barber shops {location}",
                f"beauty parlour {location}"
            ]
            
            for search_term in search_terms:
                try:
                    self.logger.info(f"Searching: {search_term}")
                    driver.get("https://www.google.com/maps")
                    time.sleep(random.uniform(2, 5))  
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
                    self.logger.info(f"Found {len(new_urls)} new salon URLs")
                    
                    if len(all_urls) >= max_results:
                        break
                except (TimeoutException, NoSuchElementException, WebDriverException) as e:
                    self.logger.error(f"Error with search term '{search_term}': {e}")
                    continue
            
            self.logger.info(f"Total unique salon URLs collected: {len(all_urls)}")
            url_list = list(all_urls)[:max_results]
            
            for i, url in enumerate(url_list):
                try:
                    self.logger.info(f"Processing salon {i+1}/{len(url_list)}: {url}")
                    driver.get(url)
                    time.sleep(random.uniform(3, 6))
                    salon_data = self.extract_complete_salon_data(driver)
                    if salon_data and salon_data.get('name') and salon_data['name'] != 'Results':
                        salon_data['category'] = 'Salon'
                        all_salons.append(salon_data)
                        self.logger.info(f"Successfully extracted: {salon_data['name']}")
                except (TimeoutException, WebDriverException) as e:
                    self.logger.error(f"Error processing URL {url}: {e}")
                    continue
        
        finally:
            driver.quit()
        
        return all_salons

    def enhanced_url_collection(self, driver, target_count):
        """Enhanced URL collection with dynamic scrolling"""
        salon_urls = set()
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='main']"))
            )
            time.sleep(random.uniform(2, 5))
            results_panel = driver.find_element(By.CSS_SELECTOR, "[role='main']")
            last_height = driver.execute_script("return arguments[0].scrollHeight", results_panel)
            
            while len(salon_urls) < target_count:
                links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
                for link in links:
                    try:
                        href = link.get_attribute('href')
                        if href and href not in salon_urls:
                            salon_urls.add(href)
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
            driver.execute_script("window.scrollBy(0, 10);")
            time.sleep(random.uniform(1, 3))
        
        return list(salon_urls)

    def extract_complete_salon_data(self, driver):
        """Extract essential salon data from Google Maps page"""
        salon_data = {}
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "h1"))
            )
            time.sleep(random.uniform(2, 5))
            
            # Name
            name_selectors = ["h1.DUwDvf", "h1", "div[role='main'] h1"]
            for selector in name_selectors:
                try:
                    name_element = driver.find_element(By.CSS_SELECTOR, selector)
                    name_text = name_element.text.strip()
                    if name_text and len(name_text) > 1:
                        salon_data['name'] = name_text
                        break
                except NoSuchElementException:
                    continue
            

            address_selectors = ["[data-item-id='address']", ".rogA2c"]
            for selector in address_selectors:
                try:
                    address = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    salon_data['address'] = address
                    encoded_address = urllib.parse.quote(address)
                    salon_data['directions_url'] = f"https://www.google.com/maps/dir/?api=1&destination={encoded_address}"
                    break
                except NoSuchElementException:
                    salon_data['address'] = ''
                    salon_data['directions_url'] = ''
      
            try:
                phone = driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone']").text.strip()
                salon_data['phone'] = phone
            except NoSuchElementException:
                salon_data['phone'] = ''
  
            try:
                website_element = driver.find_element(By.CSS_SELECTOR, "[data-item-id='authority']")
                aria_label = website_element.get_attribute('aria-label') or ''
                if 'book' in aria_label.lower() or 'reserve' in aria_label.lower() or 'appointment' in aria_label.lower():
                    self.logger.warning(f"Skipping booking link: {aria_label}")
                    salon_data['website'] = ''
                else:
                    href = website_element.get_attribute('href')
                    if 'google.com/url' in href:
                        parsed = urlparse(href)
                        query = parse_qs(parsed.query)
                        website = query.get('q', [''])[0]
                    else:
                        website = href
                    salon_data['website'] = website
                    self.logger.info(f"Found valid website: {website}")
            except NoSuchElementException:
                salon_data['website'] = ''
                self.logger.warning("No valid website found for this salon")
        
            try:
                rating = driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-hidden]").text.strip()
                salon_data['rating'] = rating
                reviews_count = driver.find_element(By.CSS_SELECTOR, "div.F7nice span:last-child").text.strip()
                salon_data['reviews_count'] = reviews_count.replace('(', '').replace(')', '')
            except NoSuchElementException:
                salon_data['rating'] = ''
                salon_data['reviews_count'] = ''
  
            try:
                category = driver.find_element(By.CSS_SELECTOR, "button.DkEaL").text.strip()
                salon_data['category'] = category
            except NoSuchElementException:
                salon_data['category'] = 'Salon'
        
        except (TimeoutException, WebDriverException) as e:
            self.logger.error(f"Error extracting salon data: {e}")
        
        return salon_data

    def save_simplified_csv(self, salons, filename, base_dir='output'):
        """Save salon data to CSV in the specified base directory"""
        if not salons:
            self.logger.warning("No salon data to save")
            return 0
       
        if not filename.endswith('.csv'):
            filename += '.csv'
      
        full_path = os.path.join(base_dir, filename)
       
        try:
            os.makedirs(base_dir, exist_ok=True)
        except OSError as e:
            self.logger.error(f"Failed to create directory {base_dir}: {e}")
            return 0
        salon_data = [
            {
                'name': salon.get('name', ''),
                'address': salon.get('address', ''),
                'phone': salon.get('phone', ''),
                'website': salon.get('website', ''),
                'rating': salon.get('rating', ''),
                'reviews_count': salon.get('reviews_count', ''),
                'category': salon.get('category', 'Salon'),
                'directions_url': salon.get('directions_url', '')
            }
            for salon in salons
        ]
        try:
            df = pd.DataFrame(salon_data)
            df.to_csv(full_path, index=False, encoding="utf-8-sig")
            self.logger.info(f"CSV saved to: {full_path}")
            return len(salon_data)
        except Exception as e:
            self.logger.error(f"Failed to save CSV to {full_path}: {e}")
            return 0

def scrape_salon(location, max_results):
    scraper = EnhancedGoogleMapsScraper(headless=True)
    salons = scraper.scrape_salons_comprehensive(location, max_results)
    return salons