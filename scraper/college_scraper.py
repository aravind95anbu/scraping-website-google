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

class SimplifiedGoogleMapsCollegeScraper:
    def __init__(self, headless=False):
        """Initialize the enhanced college scraper"""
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

    def scrape_colleges_comprehensive(self, location, max_results=25):
        """Comprehensive college scraping with multiple strategies"""
        driver = webdriver.Chrome(options=self.options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        all_colleges = []
        all_urls = set()
        
        try:
            is_near_me = "near me" in location.lower()
            if is_near_me:
                search_terms = [
                    f"engineering colleges near me",
                    f"arts and science colleges near me",
                ]
                self.logger.info("🎯 Detected 'near me' search - will limit to ~15km radius")
            else:
                search_terms = [
                    f"engineering colleges {location}",
                    f"arts and science colleges {location}",
                    f"engineering college {location}",
                    f"arts science college {location}",
                    f"technical colleges {location}",
                    f"degree colleges {location}",
                    f"autonomous colleges {location}",
                    f"university colleges {location}",
                    f"polytechnic colleges {location}",
                    f"technology colleges {location}"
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
                    self.logger.info(f"Found {len(new_urls)} new college URLs")
                    
                    if len(all_urls) >= max_results:
                        break
                except (TimeoutException, NoSuchElementException, WebDriverException) as e:
                    self.logger.error(f"Error with search term '{search_term}': {e}")
                    continue
            
            self.logger.info(f"Total unique college URLs collected: {len(all_urls)}")
            url_list = list(all_urls)[:max_results]
            
            for i, url in enumerate(url_list):
                try:
                    self.logger.info(f"Processing college {i+1}/{len(url_list)}: {url}")
                    driver.get(url)
                    time.sleep(random.uniform(3, 6))
                    college_data = self.extract_complete_college_data(driver)
                    if college_data and college_data.get('name') and college_data['name'] != 'Results':
                        college_data['category'] = 'College'
                        all_colleges.append(college_data)
                        self.logger.info(f"Successfully extracted: {college_data['name']}")
                except (TimeoutException, WebDriverException) as e:
                    self.logger.error(f"Error processing URL {url}: {e}")
                    continue
        
        finally:
            driver.quit()
        
        return all_colleges

    def enhanced_url_collection(self, driver, target_count):
        """Enhanced URL collection with dynamic scrolling"""
        college_urls = set()
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='main']"))
            )
            time.sleep(random.uniform(2, 5))
            results_panel = driver.find_element(By.CSS_SELECTOR, "[role='main']")
            last_height = driver.execute_script("return arguments[0].scrollHeight", results_panel)
            
            while len(college_urls) < target_count:
                links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
                for link in links:
                    try:
                        href = link.get_attribute('href')
                        if href and href not in college_urls:
                            college_urls.add(href)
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
        
        return list(college_urls)

    def extract_complete_college_data(self, driver):
        """Extract essential college data from Google Maps page"""
        college_data = {}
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
                        college_data['name'] = name_text
                        break
                except NoSuchElementException:
                    continue
            
            
            address_selectors = ["[data-item-id='address']", ".rogA2c"]
            for selector in address_selectors:
                try:
                    address = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                    college_data['address'] = address
                    encoded_address = urllib.parse.quote(address)
                    college_data['directions_url'] = f"https://www.google.com/maps/dir/?api=1&destination={encoded_address}"
                    break
                except NoSuchElementException:
                    college_data['address'] = ''
                    college_data['directions_url'] = ''
            
            
            try:
                phone = driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone']").text.strip()
                college_data['phone'] = phone
            except NoSuchElementException:
                college_data['phone'] = ''
            
            
            try:
                website_element = driver.find_element(By.CSS_SELECTOR, "[data-item-id='authority']")
                aria_label = website_element.get_attribute('aria-label') or ''
                if 'book' in aria_label.lower() or 'reserve' in aria_label.lower() or 'appointment' in aria_label.lower():
                    self.logger.warning(f"Skipping booking link: {aria_label}")
                    college_data['website'] = ''
                else:
                    href = website_element.get_attribute('href')
                    if 'google.com/url' in href:
                        parsed = urlparse(href)
                        query = parse_qs(parsed.query)
                        website = query.get('q', [''])[0]
                    else:
                        website = href
                    college_data['website'] = website
                    self.logger.info(f"Found valid website: {website}")
            except NoSuchElementException:
                college_data['website'] = ''
                self.logger.warning("No valid website found for this college")
            
            
            try:
                rating = driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-hidden]").text.strip()
                college_data['rating'] = rating
                reviews_count = driver.find_element(By.CSS_SELECTOR, "div.F7nice span:last-child").text.strip()
                college_data['reviews_count'] = reviews_count.replace('(', '').replace(')', '')
            except NoSuchElementException:
                college_data['rating'] = ''
                college_data['reviews_count'] = ''
            
            
            try:
                category = driver.find_element(By.CSS_SELECTOR, "button.DkEaL").text.strip()
                college_data['category'] = category
            except NoSuchElementException:
                college_data['category'] = 'College'
        
        except (TimeoutException, WebDriverException) as e:
            self.logger.error(f"Error extracting college data: {e}")
        
        return college_data

    def save_simplified_csv(self, colleges, filename, base_dir='output'):
        """Save college data to CSV in the specified base directory"""
        if not colleges:
            self.logger.warning("No college data to save")
            return 0
        
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        full_path = os.path.join(base_dir, filename)
        
        try:
            os.makedirs(base_dir, exist_ok=True)
        except OSError as e:
            self.logger.error(f"Failed to create directory {base_dir}: {e}")
            return 0
        college_data = [
            {
                'name': college.get('name', ''),
                'address': college.get('address', ''),
                'phone': college.get('phone', ''),
                'website': college.get('website', ''),
                'rating': college.get('rating', ''),
                'reviews_count': college.get('reviews_count', ''),
                'category': college.get('category', 'College'),
                'directions_url': college.get('directions_url', '')
            }
            for college in colleges
        ]
        try:
            df = pd.DataFrame(college_data)
            df.to_csv(full_path, index=False, encoding="utf-8-sig")
            self.logger.info(f"CSV saved to: {full_path}")
            return len(college_data)
        except Exception as e:
            self.logger.error(f"Failed to save CSV to {full_path}: {e}")
            return 0

def scrape_college(location, max_results):
    scraper = SimplifiedGoogleMapsCollegeScraper(headless=True)
    colleges = scraper.scrape_colleges_comprehensive(location, max_results)
    return colleges