# Harvard Events Data Exporter

A web-based data export tool that scrapes Harvard Career Center events and allows users to filter and export data to CSV, Excel, JSON, or TSV formats with advanced analytics.

## Features

- **Web-based interface** with intuitive filtering controls
- **Multiple export formats** - CSV, Excel, JSON, TSV
- **Advanced filtering** by event type, time of day, virtual/in-person
- **Real-time preview** of filtered data before export
- **Analytics dashboard** with event statistics and breakdowns
- **Automatic categorization** of events by type and timing
- **Professional data export** with comprehensive metadata

## Quick Start

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation & Usage

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the web application**:
   ```bash
   python export_webapp.py
   ```

4. **Open your browser** and navigate to:
   ```
   http://localhost:8080
   ```

5. **Use the interface to**:
   - Select filters (event types, time of day, virtual only)
   - Preview filtered events and analytics
   - Export to your preferred format

## Project Structure

```
harvard-events-exporter/
├── export_webapp.py     # Main web application
├── events_exporter.py   # Data export engine with analytics
├── scraper.py          # Event scraping logic
├── requirements.txt    # Python dependencies
├── templates/          # HTML templates
│   └── export_form.html # Main export interface
├── README.md          # This file
├── PROJECT_STRUCTURE.md # Detailed project documentation
└── .gitignore         # Git ignore rules
```


## How It Works

### CLI Tool (`cli_events.py`)
- Command-line interface with argument parsing
- Interactive mode for exploring events
- Keyword filtering and history tracking
- Clean terminal output with emojis and formatting

### Web Scraper (`scraper.py`)
- Uses `requests` and `BeautifulSoup` to parse the Harvard Career Center events page
- Extracts event titles, dates, times, locations, and URLs
- Handles multiple pages of events
- Reusable scraping logic for different interfaces

## CLI Commands

- `python cli_events.py` - Show all current events
- `python cli_events.py -k "keywords"` - Filter by keywords
- `python cli_events.py -i` - Interactive mode
- `python cli_events.py -d` - Show detailed information

## Configuration

The CLI tool can be configured by modifying these variables:
- `max_pages` in scraper calls: Number of pages to scrape (default: 2)
- `history_file`: Location of event history file (default: events_history.json)

## Dependencies

- **requests**: HTTP library for web scraping
- **beautifulsoup4**: HTML parsing library
- **argparse**: Command-line argument parsing (built-in)

## Examples

```bash
# Show all events
python cli_events.py

# Filter for consulting events
python cli_events.py -k "consulting"

# Show only new events with details
python cli_events.py -n -d

# Interactive mode
python cli_events.py -i
```

## License

This project is for educational purposes. Please respect Harvard's website terms of service and don't overload their servers with requests.

## Troubleshooting

**Events not loading?**
- Check your internet connection
- Verify the Harvard website is accessible
- Try refreshing events manually

**Application won't start?**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that port 5000 is available
- Verify Python version compatibility (3.7+)

**Scraping errors?**
- The website structure may have changed
- Check the console output for specific error messages
- Try reducing the number of pages scraped

## License

This project is for educational use. Please respect the source website's terms of service and robots.txt file.
