from flask import Flask, render_template, jsonify
import sys
import os

# Add the parent directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import HarvardEventsScraper
from datetime import datetime

app = Flask(__name__, 
           template_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates'),
           static_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static'))

@app.route('/')
def index():
    """Main page showing all events"""
    try:
        # Scrape events fresh for each request (Vercel serverless limitation)
        scraper = HarvardEventsScraper()
        events = scraper.scrape_events(max_pages=2)  # Limit to 2 pages for faster response
        
        return render_template('index.html', 
                             events=events, 
                             last_update=datetime.now())
    except Exception as e:
        return render_template('index.html', 
                             events=[], 
                             error=f"Error loading events: {str(e)}")

@app.route('/api/events')
def api_events():
    """API endpoint to get events as JSON"""
    try:
        scraper = HarvardEventsScraper()
        events = scraper.scrape_events(max_pages=2)
        
        return jsonify({
            'events': events,
            'total': len(events),
            'last_update': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'events': [],
            'total': 0
        }), 500

@app.route('/api/refresh')
def api_refresh():
    """API endpoint to refresh events"""
    try:
        scraper = HarvardEventsScraper()
        events = scraper.scrape_events(max_pages=2)
        
        return jsonify({
            'success': True,
            'message': f'Successfully refreshed {len(events)} events',
            'events': events,
            'last_update': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error refreshing events: {str(e)}'
        }), 500

@app.route('/event/<int:event_id>')
def event_detail(event_id):
    """Display details for a specific event"""
    try:
        scraper = HarvardEventsScraper()
        events = scraper.scrape_events(max_pages=2)
        
        if 0 <= event_id < len(events):
            event = events[event_id]
            return render_template('event_detail.html', event=event, event_id=event_id)
        else:
            return "Event not found", 404
    except Exception as e:
        return f"Error loading event: {str(e)}", 500

# For Vercel deployment
application = app

if __name__ == '__main__':
    app.run(debug=True)
