# Harvard Career Center Events Scraper - Project Structure

## 📁 Core Files

### `scraper.py`
- **Main scraping logic** for Harvard Career Center events
- Handles web requests, HTML parsing, and event extraction
- Exports events to JSON format
- **No hardcoded sample data** - pure web scraping only

### `api/index.py`
- **Vercel-compatible Flask application** optimized for serverless deployment
- Scrapes fresh events on each request (no persistent storage)
- Provides web interface and REST API endpoints
- Stateless design for serverless environments

## 📁 Templates

### `templates/index.html`
- Main web interface for displaying events
- Bootstrap 5 responsive design
- Interactive refresh functionality

### `templates/event_detail.html`
- Individual event detail pages
- Event sharing and contact information

## 📁 Configuration

### `requirements.txt`
- Python package dependencies
- Flask, requests, beautifulsoup4

### `vercel.json`
- Vercel deployment configuration
- Serverless function setup

### `.gitignore`
- Excludes debug files, cache, and temporary files
- Excludes events.json (not used in serverless model)

### `README.md`
- Comprehensive project documentation
- Installation and usage instructions

## 🚀 Usage

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Start web app**: `python api/index.py`
3. **Access at**: http://localhost:5000
4. **Deploy to Vercel**: `vercel --prod`

## 🔧 Key Features

- **Real-time scraping** from Harvard Career Center
- **No sample/fake data** - all events are live
- **Responsive web interface**
- **Serverless deployment** compatible with Vercel
- **REST API endpoints**
- **Error handling and logging**

## 📊 Data Flow

```
Harvard Website → scraper.py → api/index.py → Web Interface
                                     ↓
                              Fresh data per request
```
