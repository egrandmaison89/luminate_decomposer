#!/usr/bin/env python3
"""
Secure Luminate Online PageBuilder Uploader

This module provides secure browser automation to upload PageBuilder content
to Luminate Online. Credentials are kept in a separate config file that is
gitignored to prevent accidental exposure.
"""

import json
import os
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import (
    TimeoutException, 
    NoSuchElementException, 
    WebDriverException
)
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import click
from colorama import init, Fore, Style
from tqdm import tqdm

# Initialize colorama for cross-platform colored output
init()

class LuminateUploadError(Exception):
    """Custom exception for Luminate upload errors"""
    pass

class SecureLuminateUploader:
    """Secure browser automation for uploading PageBuilder content to Luminate Online"""
    
    def __init__(self, config_file: str = "config.json"):
        """Initialize with secure configuration"""
        self.config = self._load_secure_config(config_file)
        self.driver: Optional[webdriver.Chrome] = None
        self.session_active = False
        
        # Setup logging
        self._setup_logging()
        
        # Create backup directory if needed
        if self.config.get('security', {}).get('enable_backups', True):
            backup_dir = Path(self.config.get('security', {}).get('backup_directory', './backups'))
            backup_dir.mkdir(exist_ok=True)
    
    def _load_secure_config(self, config_file: str) -> Dict:
        """Load credentials from secure config file"""
        config_path = Path(config_file)
        
        if not config_path.exists():
            raise LuminateUploadError(
                f"Config file '{config_file}' not found. "
                f"Copy 'config.json.template' to 'config.json' and fill in your credentials."
            )
        
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Validate required fields
            required_fields = ['luminate.username', 'luminate.password', 'luminate.base_url']
            for field in required_fields:
                keys = field.split('.')
                value = config
                for key in keys:
                    value = value.get(key, {})
                if not value or value in ['YOUR_LUMINATE_USERNAME', 'YOUR_LUMINATE_PASSWORD']:
                    raise LuminateUploadError(f"Please configure '{field}' in {config_file}")
            
            return config
            
        except json.JSONDecodeError as e:
            raise LuminateUploadError(f"Invalid JSON in config file: {e}")
    
    def _setup_logging(self):
        """Setup secure logging"""
        log_level = logging.INFO
        if self.config.get('security', {}).get('log_uploads', True):
            logging.basicConfig(
                level=log_level,
                format='%(asctime)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler('luminate_upload.log'),
                    logging.StreamHandler()
                ]
            )
        else:
            logging.basicConfig(level=log_level, handlers=[logging.StreamHandler()])
        
        self.logger = logging.getLogger(__name__)
    
    def _init_browser(self) -> webdriver.Chrome:
        """Initialize Chrome browser with secure options"""
        options = Options()
        
        # Security and privacy options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-images')  # Faster loading
        options.add_argument('--disable-javascript-harmony-shipping')
        
        # Run headless if configured
        if self.config.get('upload_settings', {}).get('headless_browser', True):
            options.add_argument('--headless')
        
        # User agent to appear more legitimate
        options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        
        try:
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            
            # Set timeouts
            timeout = self.config.get('upload_settings', {}).get('browser_timeout', 30)
            driver.set_page_load_timeout(timeout)
            driver.implicitly_wait(5)
            
            return driver
            
        except Exception as e:
            raise LuminateUploadError(f"Failed to initialize browser: {e}")
    
    def authenticate(self) -> bool:
        """Securely authenticate with Luminate Online"""
        if self.session_active:
            return True
            
        self.logger.info("🔐 Authenticating with Luminate Online...")
        
        try:
            self.driver = self._init_browser()
            
            # Navigate to login page
            base_url = self.config['luminate']['base_url']
            login_url = f"{base_url}/admin"
            
            self.logger.info(f"📱 Navigating to: {login_url}")
            self.driver.get(login_url)
            
            # Wait for login form
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "user_name"))
            )
            
            password_field = self.driver.find_element(By.NAME, "password")
            
            # Enter credentials
            username_field.clear()
            username_field.send_keys(self.config['luminate']['username'])
            
            password_field.clear()
            password_field.send_keys(self.config['luminate']['password'])
            
            # Submit login
            login_button = self.driver.find_element(By.XPATH, "//input[@type='submit']")
            login_button.click()
            
            # Wait for successful login (look for PageBuilder link)
            WebDriverWait(self.driver, 15).until(
                EC.any_of(
                    EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "PageBuilder")),
                    EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "Content"))
                )
            )
            
            self.session_active = True
            self.logger.info("✅ Authentication successful")
            return True
            
        except TimeoutException:
            self.logger.error("❌ Login timeout - check credentials or network")
            return False
        except Exception as e:
            self.logger.error(f"❌ Authentication failed: {e}")
            return False
    
    def backup_pagebuilder(self, pagebuilder_name: str) -> Optional[str]:
        """Backup existing PageBuilder content before upload"""
        if not self.config.get('security', {}).get('enable_backups', True):
            return None
            
        try:
            # Navigate to PageBuilder list
            base_url = self.config['luminate']['base_url']
            pagebuilder_url = f"{base_url}/admin/PageBuilder"
            self.driver.get(pagebuilder_url)
            
            # Search for the PageBuilder
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "search_text"))
            )
            search_box.clear()
            search_box.send_keys(pagebuilder_name)
            
            # Click search
            search_button = self.driver.find_element(By.XPATH, "//input[@value='Search']")
            search_button.click()
            
            # Find edit link
            edit_link = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Edit Content"))
            )
            edit_link.click()
            
            # Switch to content editor window
            WebDriverWait(self.driver, 10).until(lambda d: len(d.window_handles) > 1)
            original_window = self.driver.current_window_handle
            
            for handle in self.driver.window_handles:
                if handle != original_window:
                    self.driver.switch_to.window(handle)
                    break
            
            # Get existing content
            html_editor = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "plainTextEditor"))
            )
            
            existing_content = html_editor.get_attribute('value')
            
            # Save backup
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir = Path(self.config.get('security', {}).get('backup_directory', './backups'))
            backup_file = backup_dir / f"{pagebuilder_name}_backup_{timestamp}.html"
            
            with open(backup_file, 'w', encoding='utf-8') as f:
                f.write(existing_content)
            
            # Close editor window and return to main window
            self.driver.close()
            self.driver.switch_to.window(original_window)
            
            self.logger.info(f"💾 Backup saved: {backup_file}")
            return str(backup_file)
            
        except Exception as e:
            self.logger.warning(f"⚠️  Backup failed for {pagebuilder_name}: {e}")
            return None
    
    def upload_pagebuilder(self, pagebuilder_name: str, html_content: str) -> bool:
        """Upload HTML content to a specific PageBuilder"""
        self.logger.info(f"📤 Uploading: {pagebuilder_name}")
        
        try:
            # Backup existing content
            backup_file = self.backup_pagebuilder(pagebuilder_name)
            
            # Navigate to PageBuilder list
            base_url = self.config['luminate']['base_url']
            pagebuilder_url = f"{base_url}/admin/PageBuilder"
            self.driver.get(pagebuilder_url)
            
            # Search for the PageBuilder
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "search_text"))
            )
            search_box.clear()
            search_box.send_keys(pagebuilder_name)
            
            # Click search
            search_button = self.driver.find_element(By.XPATH, "//input[@value='Search']")
            search_button.click()
            
            # Find and click edit link
            edit_link = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Edit Content"))
            )
            edit_link.click()
            
            # Switch to content editor window
            WebDriverWait(self.driver, 10).until(lambda d: len(d.window_handles) > 1)
            original_window = self.driver.current_window_handle
            
            for handle in self.driver.window_handles:
                if handle != original_window:
                    self.driver.switch_to.window(handle)
                    break
            
            # Wait for editor to load and find HTML content area
            html_editor = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CLASS_NAME, "plainTextEditor"))
            )
            
            # Clear existing content and add new content
            self.driver.execute_script("arguments[0].value = '';", html_editor)
            html_editor.send_keys(html_content)
            
            # Save changes
            save_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//input[@value='Save']"))
            )
            save_button.click()
            
            # Wait for save confirmation
            time.sleep(2)
            
            # Close editor window and return to main window
            self.driver.close()
            self.driver.switch_to.window(original_window)
            
            self.logger.info(f"✅ Successfully uploaded: {pagebuilder_name}")
            
            # Add delay between uploads
            delay = self.config.get('upload_settings', {}).get('delay_between_uploads', 2)
            if delay > 0:
                time.sleep(delay)
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to upload {pagebuilder_name}: {e}")
            return False
    
    def batch_upload(self, decomposed_files: Dict[str, str]) -> Dict[str, bool]:
        """Upload multiple PageBuilders from decomposed files"""
        if not self.authenticate():
            raise LuminateUploadError("Authentication failed")
        
        results = {}
        total_files = len(decomposed_files)
        
        print(f"\n{Fore.CYAN}🚀 Starting batch upload of {total_files} PageBuilders{Style.RESET_ALL}")
        
        with tqdm(total=total_files, desc="Uploading PageBuilders", 
                  bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]") as pbar:
            
            for pagebuilder_name, file_path in decomposed_files.items():
                pbar.set_description(f"Uploading {pagebuilder_name}")
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        html_content = f.read()
                    
                    success = self.upload_pagebuilder(pagebuilder_name, html_content)
                    results[pagebuilder_name] = success
                    
                    if success:
                        pbar.set_postfix(status="✅", refresh=True)
                    else:
                        pbar.set_postfix(status="❌", refresh=True)
                        
                except Exception as e:
                    self.logger.error(f"Error reading file {file_path}: {e}")
                    results[pagebuilder_name] = False
                    pbar.set_postfix(status="❌", refresh=True)
                
                pbar.update(1)
        
        return results
    
    def close(self):
        """Clean up browser session"""
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            finally:
                self.driver = None
                self.session_active = False
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close() 