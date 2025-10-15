# Harvard Career Center Events Scraper

A web application that scrapes events from the Harvard Career Center website and displays them in a beautiful, modern interface.

## Features

- **Real-time scraping** of Harvard Career Center events
- **Keyword filtering** to find relevant events
- **History tracking** to identify new events
- **Interactive mode** for exploring events
- **Clean terminal interface** with emojis and formatting
- **No web dependencies** - pure command-line tool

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

3. **Run the CLI tool**:
   ```bash
   python cli_events.py
   ```

4. **Or use with options**:
   ```bash
   python cli_events.py --keywords "consulting,internship"
   python cli_events.py --interactive
   python cli_events.py --new-only --details
   ```

## Project Structure

```
harvard-events-cli/
├── cli_events.py        # Main CLI application
├── scraper.py           # Event scraping logic
├── requirements.txt     # Python dependencies
├── events_history.json  # Event history (auto-generated)
├── README.md           # This file
├── PROJECT_STRUCTURE.md # Detailed project documentation
└── .gitignore          # Git ignore rules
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
