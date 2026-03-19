#!/usr/bin/env python3
"""
Example usage of the Faculty CV Downloader
This script demonstrates how to use the CVDownloader class programmatically.
"""

from cv_downloader import CVDownloader

def example_harvard_business_school():
    """Example: Download CVs from Harvard Business School"""
    
    # Initialize the downloader
    downloader = CVDownloader()
    
    # Configuration for Harvard Business School
    main_url = "https://www.hbs.edu/faculty/Pages/browse.aspx?faculty=Current"
    faculty_selector = "a[href*='faculty']"  # Links containing 'faculty'
    download_selector = "a[href*='cv'], a[href*='resume'], a[href*='.pdf']"  # CV/PDF links
    name_selector = "h1, h2, .faculty-name"  # Faculty name elements
    output_dir = "./hbs_cvs"  # Output directory
    
    def progress_callback(message, progress):
        print(f"[{progress:.1f}%] {message}")
    
    print("Starting Harvard Business School CV download...")
    print("=" * 50)
    
    # Download all CVs
    downloader.download_all_cvs(
        main_url=main_url,
        faculty_selector=faculty_selector,
        download_selector=download_selector,
        name_selector=name_selector,
        output_dir=output_dir,
        progress_callback=progress_callback
    )
    
    print("=" * 50)
    print(f"Download complete!")
    print(f"Successfully downloaded: {len(downloader.downloaded_cvs)} CVs")
    print(f"Failed downloads: {len(downloader.failed_downloads)}")

def example_custom_university():
    """Example: Download CVs from a custom university"""
    
    downloader = CVDownloader()
    
    # Replace these with your university's specific selectors
    main_url = "https://example-university.edu/faculty"
    faculty_selector = ".faculty-member a"  # Adjust based on the website structure
    download_selector = "a[href*='cv'], a[href*='resume']"
    name_selector = ".faculty-name"
    output_dir = "./custom_university_cvs"
    
    def progress_callback(message, progress):
        print(f"[{progress:.1f}%] {message}")
    
    print("Starting custom university CV download...")
    print("=" * 50)
    
    # Test selectors first
    print("Testing selectors...")
    faculty_links = downloader.get_faculty_links(main_url, faculty_selector)
    print(f"Found {len(faculty_links)} faculty links")
    
    if faculty_links:
        print("First few faculty links:")
        for i, link in enumerate(faculty_links[:3]):
            print(f"  {i+1}. {link}")
        
        # Test download selector on first faculty page
        if len(faculty_links) > 0:
            download_url = downloader.find_download_link(
                faculty_links[0], 
                download_selector
            )
            if download_url:
                print(f"Found download link: {download_url}")
            else:
                print("No download link found on first faculty page")
    
    # Uncomment the following lines to actually download
    # downloader.download_all_cvs(
    #     main_url=main_url,
    #     faculty_selector=faculty_selector,
    #     download_selector=download_selector,
    #     name_selector=name_selector,
    #     output_dir=output_dir,
    #     progress_callback=progress_callback
    # )

if __name__ == "__main__":
    print("Faculty CV Downloader - Example Usage")
    print("=" * 50)
    
    # Choose which example to run
    choice = input("Choose example (1: Harvard Business School, 2: Custom University): ").strip()
    
    if choice == "1":
        example_harvard_business_school()
    elif choice == "2":
        example_custom_university()
    else:
        print("Invalid choice. Running Harvard Business School example...")
        example_harvard_business_school()

