# Faculty CV Downloader

A Python tool that automatically downloads faculty CVs from university department pages. The tool uses CSS selectors to identify faculty profile links and CV download buttons, making it adaptable to different university websites.

## Features

- **GUI Interface**: Easy-to-use graphical interface for inputting URLs and CSS selectors
- **Flexible Selectors**: Customizable CSS selectors for different website layouts
- **Batch Processing**: Downloads CVs from all faculty members on a department page
- **Progress Tracking**: Real-time progress bar and logging
- **CSV Export**: Saves download results and failed attempts to CSV files
- **Error Handling**: Robust error handling with detailed logging
- **Respectful Scraping**: Built-in delays to be respectful to servers

## Installation

1. **Clone or download** the `cv_downloader.py` file
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### GUI Mode (Recommended)

Run the program without any arguments to launch the graphical interface:

```bash
python cv_downloader.py
```

### Command Line Mode

For command-line usage:

```bash
python cv_downloader.py --cli
```

## How to Use

### Step 1: Find the Department URL
Navigate to the university's faculty directory page (e.g., Harvard Business School Faculty members page).

### Step 2: Identify CSS Selectors

You'll need to find three CSS selectors:

1. **Faculty Link Selector**: Selects links to individual faculty profile pages
2. **Download Button Selector**: Selects CV/resume download links on faculty pages
3. **Name Selector** (optional): Selects faculty names for file naming

#### Finding CSS Selectors

1. **Right-click** on a faculty member's name/link and select "Inspect Element"
2. **Right-click** on the highlighted HTML element and select "Copy" → "Copy selector"
3. **Paste** the selector into the appropriate field

#### Common Selector Patterns

- Faculty links: `a[href*='faculty']`, `.faculty-member a`, `a[href*='/people/']`
- Download buttons: `a[href*='cv']`, `a[href*='resume']`, `a[href*='.pdf']`
- Names: `h1`, `h2`, `.faculty-name`, `.profile-name`

### Step 3: Configure and Run

1. **Enter the department URL** in the first field
2. **Enter the CSS selectors** in the appropriate fields
3. **Choose an output directory** for downloaded files
4. **Click "Test Selectors"** to verify your selectors work
5. **Click "Start Download"** to begin the process

## Example: Harvard Business School

For the Harvard Business School faculty page:
- **URL**: `https://www.hbs.edu/faculty/Pages/browse.aspx?faculty=Current`
- **Faculty Link Selector**: `a[href*='faculty']`
- **Download Button Selector**: `a[href*='cv'], a[href*='resume'], a[href*='.pdf']`
- **Name Selector**: `h1, h2, .faculty-name`

## Output

The tool creates:
- **Downloaded CVs**: PDF/DOC files named after faculty members
- **Download Log**: CSV file with successful downloads
- **Failed Downloads Log**: CSV file with failed attempts and reasons

## File Structure

```
downloaded_cvs/
├── John_Doe_CV.pdf
├── Jane_Smith_CV.pdf
├── downloaded_cvs_20231201_143022.csv
└── failed_downloads_20231201_143022.csv
```

## Troubleshooting

### Common Issues

1. **No faculty links found**: Check the faculty link selector
2. **No download links found**: Check the download button selector
3. **Permission errors**: Ensure you have write access to the output directory
4. **Network errors**: Check your internet connection and try again

### Tips for Better Results

1. **Test selectors first**: Use the "Test Selectors" button before running
2. **Be specific**: More specific selectors reduce false positives
3. **Check the logs**: Review the log output for detailed error messages
4. **Respect robots.txt**: Some sites may restrict automated access

## Technical Details

- **Python 3.6+** required
- **Dependencies**: requests, beautifulsoup4, lxml, tkinter
- **Rate Limiting**: 1-second delay between requests
- **File Formats**: Supports PDF, DOC, DOCX files
- **Encoding**: UTF-8 for all text files

## Legal and Ethical Considerations

- **Respect robots.txt**: Check the website's robots.txt file
- **Rate limiting**: The tool includes delays to avoid overwhelming servers
- **Terms of Service**: Ensure compliance with the website's terms of service
- **Personal Data**: Be mindful of privacy considerations when downloading personal documents

## Support

If you encounter issues:
1. Check the log output for error messages
2. Verify your CSS selectors using browser developer tools
3. Ensure the website allows automated access
4. Try different selector patterns if the default ones don't work

## License

This tool is provided as-is for educational and research purposes. Users are responsible for ensuring compliance with applicable laws and website terms of service.

