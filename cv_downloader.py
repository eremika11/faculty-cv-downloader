#!/usr/bin/env python3
"""
Faculty CV Downloader
A tool to automatically download faculty CVs from university department pages.
"""

import requests
from bs4 import BeautifulSoup
import os
import time
import csv
from urllib.parse import urljoin, urlparse
import re
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from datetime import datetime

class CVDownloader:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.downloaded_cvs = []
        self.failed_downloads = []
        
    def get_faculty_links(self, main_url, faculty_link_selector):
        """Extract all faculty profile links from the main department page."""
        try:
            response = self.session.get(main_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find faculty links using the provided selector
            faculty_elements = soup.select(faculty_link_selector)
            faculty_links = []
            
            for element in faculty_elements:
                if element.name == 'a':
                    href = element.get('href')
                else:
                    # If it's not an <a> tag, look for <a> tags within it
                    link = element.find('a')
                    href = link.get('href') if link else None
                
                if href:
                    # Convert relative URLs to absolute
                    full_url = urljoin(main_url, href)
                    faculty_links.append(full_url)
            
            return faculty_links
            
        except Exception as e:
            print(f"Error getting faculty links: {e}")
            return []
    
    def find_download_link(self, faculty_url, download_selector):
        """Find the CV download link on a faculty member's page."""
        try:
            response = self.session.get(faculty_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try the provided selector first
            download_elements = soup.select(download_selector)
            
            for element in download_elements:
                if element.name == 'a':
                    href = element.get('href')
                else:
                    link = element.find('a')
                    href = link.get('href') if link else None
                
                if href:
                    # Check if it looks like a CV/resume file
                    if any(ext in href.lower() for ext in ['.pdf', '.doc', '.docx', 'cv', 'resume']):
                        return urljoin(faculty_url, href)
            
            # If no specific selector works, look for common CV patterns
            cv_patterns = [
                'a[href*="cv"]',
                'a[href*="resume"]',
                'a[href*=".pdf"]',
                'a[href*=".doc"]',
                'a[href*=".docx"]'
            ]
            
            for pattern in cv_patterns:
                elements = soup.select(pattern)
                for element in elements:
                    href = element.get('href')
                    if href and any(ext in href.lower() for ext in ['.pdf', '.doc', '.docx']):
                        return urljoin(faculty_url, href)
            
            return None
            
        except Exception as e:
            print(f"Error finding download link for {faculty_url}: {e}")
            return None
    
    def download_cv(self, download_url, faculty_name, output_dir):
        """Download a CV file."""
        try:
            response = self.session.get(download_url, timeout=30)
            response.raise_for_status()
            
            # Get filename from URL or Content-Disposition header
            filename = os.path.basename(urlparse(download_url).path)
            if not filename or '.' not in filename:
                content_disposition = response.headers.get('Content-Disposition', '')
                if 'filename=' in content_disposition:
                    filename = content_disposition.split('filename=')[1].strip('"')
                else:
                    # Generate filename based on faculty name
                    ext = '.pdf'  # Default extension
                    if '.doc' in download_url.lower():
                        ext = '.doc'
                    elif '.docx' in download_url.lower():
                        ext = '.docx'
                    filename = f"{faculty_name.replace(' ', '_')}_CV{ext}"
            
            # Clean filename
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
            filepath = os.path.join(output_dir, filename)
            
            # Save file
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            return filepath, True
            
        except Exception as e:
            print(f"Error downloading CV from {download_url}: {e}")
            return None, False
    
    def extract_faculty_name(self, faculty_url, name_selector=None):
        """Extract faculty name from their profile page."""
        try:
            response = self.session.get(faculty_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            if name_selector:
                name_element = soup.select_one(name_selector)
                if name_element:
                    return name_element.get_text(strip=True)
            
            # Try common patterns for faculty names
            title_patterns = [
                'h1',
                'h2',
                '.faculty-name',
                '.profile-name',
                '.person-name',
                'title'
            ]
            
            for pattern in title_patterns:
                element = soup.select_one(pattern)
                if element:
                    text = element.get_text(strip=True)
                    if len(text) < 100:  # Reasonable name length
                        return text
            
            # Fallback: use URL path
            path = urlparse(faculty_url).path
            name = os.path.basename(path).replace('-', ' ').replace('_', ' ')
            return name.title()
            
        except Exception as e:
            print(f"Error extracting name from {faculty_url}: {e}")
            return "Unknown_Faculty"
    
    def download_all_cvs(self, main_url, faculty_selector, download_selector, name_selector, output_dir, progress_callback=None):
        """Main method to download all CVs from a department page."""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Get all faculty links
        if progress_callback:
            progress_callback("Getting faculty links...", 0)
        
        faculty_links = self.get_faculty_links(main_url, faculty_selector)
        
        if not faculty_links:
            if progress_callback:
                progress_callback("No faculty links found!", 100)
            return
        
        total = len(faculty_links)
        successful = 0
        
        for i, faculty_url in enumerate(faculty_links):
            try:
                if progress_callback:
                    progress_callback(f"Processing {i+1}/{total}: {faculty_url}", (i/total)*100)
                
                # Extract faculty name
                faculty_name = self.extract_faculty_name(faculty_url, name_selector)
                
                # Find download link
                download_url = self.find_download_link(faculty_url, download_selector)
                
                if download_url:
                    # Download CV
                    filepath, success = self.download_cv(download_url, faculty_name, output_dir)
                    
                    if success:
                        self.downloaded_cvs.append({
                            'faculty_name': faculty_name,
                            'faculty_url': faculty_url,
                            'download_url': download_url,
                            'filepath': filepath,
                            'timestamp': datetime.now().isoformat()
                        })
                        successful += 1
                        print(f"✓ Downloaded: {faculty_name}")
                    else:
                        self.failed_downloads.append({
                            'faculty_name': faculty_name,
                            'faculty_url': faculty_url,
                            'error': 'Download failed'
                        })
                        print(f"✗ Failed to download: {faculty_name}")
                else:
                    self.failed_downloads.append({
                        'faculty_name': faculty_name,
                        'faculty_url': faculty_url,
                        'error': 'No CV link found'
                    })
                    print(f"✗ No CV found for: {faculty_name}")
                
                # Be respectful to the server
                time.sleep(1)
                
            except Exception as e:
                print(f"Error processing {faculty_url}: {e}")
                self.failed_downloads.append({
                    'faculty_name': 'Unknown',
                    'faculty_url': faculty_url,
                    'error': str(e)
                })
        
        if progress_callback:
            progress_callback(f"Completed! Downloaded {successful}/{total} CVs", 100)
        
        # Save results to CSV
        self.save_results_to_csv(output_dir)
    
    def save_results_to_csv(self, output_dir):
        """Save download results to CSV files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save successful downloads
        if self.downloaded_cvs:
            csv_path = os.path.join(output_dir, f"downloaded_cvs_{timestamp}.csv")
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['faculty_name', 'faculty_url', 'download_url', 'filepath', 'timestamp'])
                writer.writeheader()
                writer.writerows(self.downloaded_cvs)
            print(f"Download log saved to: {csv_path}")
        
        # Save failed downloads
        if self.failed_downloads:
            csv_path = os.path.join(output_dir, f"failed_downloads_{timestamp}.csv")
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['faculty_name', 'faculty_url', 'error'])
                writer.writeheader()
                writer.writerows(self.failed_downloads)
            print(f"Failed downloads log saved to: {csv_path}")


class CVDownloaderGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Faculty CV Downloader")
        self.root.geometry("800x600")
        
        self.downloader = CVDownloader()
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # URL input
        ttk.Label(main_frame, text="Department URL:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.url_var = tk.StringVar(value="https://www.hbs.edu/faculty/Pages/browse.aspx?faculty=Current")
        url_entry = ttk.Entry(main_frame, textvariable=self.url_var, width=80)
        url_entry.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Faculty link selector
        ttk.Label(main_frame, text="Faculty Link Selector:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.faculty_selector_var = tk.StringVar(value="a[href*='faculty']")
        faculty_entry = ttk.Entry(main_frame, textvariable=self.faculty_selector_var, width=80)
        faculty_entry.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Download button selector
        ttk.Label(main_frame, text="Download Button Selector:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.download_selector_var = tk.StringVar(value="a[href*='cv'], a[href*='resume'], a[href*='.pdf']")
        download_entry = ttk.Entry(main_frame, textvariable=self.download_selector_var, width=80)
        download_entry.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Name selector
        ttk.Label(main_frame, text="Name Selector (optional):").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.name_selector_var = tk.StringVar(value="h1, h2, .faculty-name")
        name_entry = ttk.Entry(main_frame, textvariable=self.name_selector_var, width=80)
        name_entry.grid(row=3, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Output directory
        ttk.Label(main_frame, text="Output Directory:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.output_dir_var = tk.StringVar(value="./downloaded_cvs")
        output_entry = ttk.Entry(main_frame, textvariable=self.output_dir_var, width=60)
        output_entry.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_directory).grid(row=4, column=2, padx=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        self.download_btn = ttk.Button(button_frame, text="Start Download", command=self.start_download)
        self.download_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Test Selectors", command=self.test_selectors).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Status label
        self.status_var = tk.StringVar(value="Ready to download")
        status_label = ttk.Label(main_frame, textvariable=self.status_var)
        status_label.grid(row=7, column=0, columnspan=3, pady=5)
        
        # Log text area
        ttk.Label(main_frame, text="Log:").grid(row=8, column=0, sticky=tk.W, pady=5)
        log_frame = ttk.Frame(main_frame)
        log_frame.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.log_text = tk.Text(log_frame, height=15, width=80)
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(9, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
    
    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)
    
    def log_message(self, message):
        self.log_text.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')} - {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
    
    def progress_callback(self, message, progress):
        self.status_var.set(message)
        self.progress_var.set(progress)
        self.log_message(message)
        self.root.update_idletasks()
    
    def test_selectors(self):
        """Test the selectors on the main page."""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a URL")
            return
        
        try:
            self.log_message("Testing selectors...")
            faculty_links = self.downloader.get_faculty_links(url, self.faculty_selector_var.get())
            self.log_message(f"Found {len(faculty_links)} faculty links")
            
            if faculty_links:
                self.log_message("First few faculty links:")
                for i, link in enumerate(faculty_links[:5]):
                    self.log_message(f"  {i+1}. {link}")
                
                # Test download selector on first faculty page
                if len(faculty_links) > 0:
                    download_url = self.downloader.find_download_link(
                        faculty_links[0], 
                        self.download_selector_var.get()
                    )
                    if download_url:
                        self.log_message(f"Found download link: {download_url}")
                    else:
                        self.log_message("No download link found on first faculty page")
            
        except Exception as e:
            self.log_message(f"Error testing selectors: {e}")
    
    def start_download(self):
        """Start the download process in a separate thread."""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a URL")
            return
        
        self.download_btn.config(state='disabled')
        self.clear_log()
        
        def download_thread():
            try:
                self.downloader.download_all_cvs(
                    url,
                    self.faculty_selector_var.get(),
                    self.download_selector_var.get(),
                    self.name_selector_var.get(),
                    self.output_dir_var.get(),
                    self.progress_callback
                )
            except Exception as e:
                self.log_message(f"Download error: {e}")
            finally:
                self.download_btn.config(state='normal')
        
        thread = threading.Thread(target=download_thread)
        thread.daemon = True
        thread.start()
    
    def run(self):
        self.root.mainloop()


def main():
    """Main function to run the application."""
    print("Faculty CV Downloader")
    print("=" * 50)
    
    # Check if we should run GUI or CLI
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == '--cli':
        # CLI mode
        downloader = CVDownloader()
        
        # Example usage
        main_url = input("Enter department URL: ").strip()
        faculty_selector = input("Enter faculty link selector: ").strip()
        download_selector = input("Enter download button selector: ").strip()
        name_selector = input("Enter name selector (optional): ").strip()
        output_dir = input("Enter output directory: ").strip()
        
        if not output_dir:
            output_dir = "./downloaded_cvs"
        
        def progress_callback(message, progress):
            print(f"[{progress:.1f}%] {message}")
        
        downloader.download_all_cvs(
            main_url, faculty_selector, download_selector, 
            name_selector, output_dir, progress_callback
        )
    else:
        # GUI mode
        app = CVDownloaderGUI()
        app.run()


if __name__ == "__main__":
    main()

