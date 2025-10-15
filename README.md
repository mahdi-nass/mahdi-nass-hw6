# Harvard Career Center Events Scraper

A web application that scrapes events from the Harvard Career Center website and displays them in a beautiful, modern interface.

## Features

- **Automated Scraping**: Scrapes events from https://careerservices.fas.harvard.edu/events/
- **Modern UI**: Beautiful, responsive web interface built with Bootstrap 5
- **Real-time Updates**: Refresh events with a single click
- **Event Details**: View comprehensive information for each event including date, time, and location
- **Auto-refresh**: Background updates every hour to keep events current
- **API Endpoints**: JSON API for programmatic access to event data

## Screenshots

The application displays events in an organized card layout with:
- Event titles and descriptions
- Date and time information
- Location details (Virtual/Physical)
- Direct links to original event pages
- Responsive design that works on all devices

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python api/index.py
   ```

4. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## Project Structure

```
harvard-events-scraper/
├── api/
│   └── index.py          # Vercel-compatible Flask application
├── scraper.py            # Event scraping logic (NO sample data)
├── requirements.txt      # Python dependencies
├── vercel.json          # Vercel deployment configuration
├── README.md            # This file
├── PROJECT_STRUCTURE.md  # Detailed project documentation
├── .gitignore           # Git ignore rules
└── templates/           # HTML templates
    ├── index.html       # Main events listing page
    └── event_detail.html # Individual event details
```


### Web Scraper (`scraper.py`)
- Uses `requests` and `BeautifulSoup` to parse the Harvard Career Center events page
- Extracts event titles, dates, times, locations, and URLs
- Handles multiple pages of events
- No persistent storage (serverless-compatible)

### Vercel Flask App (`api/index.py`)
- Serverless Flask application optimized for Vercel deployment
- Scrapes fresh events on each request (no caching)
- Provides REST API endpoints (`/api/events`, `/api/refresh`)
- Responsive Bootstrap UI with event cards
- No background processes (stateless) to reduce load on Harvard's servers

### Frontend Templates
- Modern, responsive design using Bootstrap 5
- Font Awesome icons for visual appeal
- Interactive features like refresh buttons and alerts

## API Endpoints

- `GET /` - Main web interface
- `GET /api/events` - JSON API returning all events
- `GET /api/refresh` - Trigger manual refresh of events
- `GET /event/<id>` - Individual event detail page

## Configuration

The scraper can be configured by modifying these variables in `scraper.py`:
- `max_pages`: Number of pages to scrape (default: 3)
- Update frequency can be changed in `app.py` (default: 1 hour)

## Dependencies

- **Flask**: Web framework for the application
- **requests**: HTTP library for web scraping
- **beautifulsoup4**: HTML parsing library
- **lxml**: XML/HTML parser (faster than default)

## Usage Examples

### Running the Scraper Standalone
```python
from scraper import HarvardEventsScraper

scraper = HarvardEventsScraper()
events = scraper.scrape_events(max_pages=5)
print(f"Found {len(events)} events")
```

### Accessing the API
```bash
# Get all events as JSON
curl http://localhost:5000/api/events

# Refresh events
curl http://localhost:5000/api/refresh
```

## Error Handling

The application includes robust error handling:
- Network timeouts and connection errors
- HTML parsing errors
- Missing event information
- Background update failures

## Performance Considerations

- Events are cached in `events.json` to reduce server load
- Background updates prevent blocking the main application
- Efficient HTML parsing with targeted selectors
- Responsive design minimizes data transfer

## Future Enhancements

Potential improvements could include:
- Event filtering by category or date
- Email notifications for new events
- Calendar integration (iCal export)
- Search functionality
- Event favorites/bookmarking
- Database storage instead of JSON files

## Legal Notice

This scraper is for educational purposes. Please respect Harvard's robots.txt and terms of service. The scraper includes appropriate delays and user-agent headers to be respectful of the source website.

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
