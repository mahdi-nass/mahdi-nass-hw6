from flask import Flask, render_template, jsonify
from scraper import HarvardEventsScraper
import json
import os
from datetime import datetime
import threading
import time

app = Flask(__name__)

# Global variable to store events
events_data = []
last_update = None

def load_events():
    """Load events from JSON file or scrape if file doesn't exist"""
    global events_data, last_update
    
    if os.path.exists('events.json'):
        try:
            with open('events.json', 'r', encoding='utf-8') as f:
                events_data = json.load(f)
            last_update = datetime.now()
            print(f"Loaded {len(events_data)} events from file")
        except Exception as e:
            print(f"Error loading events from file: {e}")
            scrape_fresh_events()
    else:
        scrape_fresh_events()

def scrape_fresh_events():
    """Scrape fresh events from the website"""
    global events_data, last_update
    
    print("Scraping fresh events...")
    scraper = HarvardEventsScraper()
    events_data = scraper.scrape_events(max_pages=3)
    scraper.save_events_to_json(events_data)
    last_update = datetime.now()
    print(f"Scraped {len(events_data)} fresh events")

def background_update():
    """Background thread to update events periodically"""
    while True:
        time.sleep(3600)  # Update every hour
        try:
            scrape_fresh_events()
        except Exception as e:
            print(f"Error in background update: {e}")

@app.route('/')
def index():
    """Main page displaying all events"""
    return render_template('index.html', 
                         events=events_data, 
                         total_events=len(events_data),
                         last_update=last_update)

@app.route('/api/events')
def api_events():
    """API endpoint to get events as JSON"""
    return jsonify({
        'events': events_data,
        'total': len(events_data),
        'last_update': last_update.isoformat() if last_update else None
    })

@app.route('/api/refresh')
def api_refresh():
    """API endpoint to refresh events"""
    try:
        scrape_fresh_events()
        return jsonify({
            'success': True,
            'message': f'Successfully scraped {len(events_data)} events',
            'total': len(events_data)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error refreshing events: {str(e)}'
        }), 500

@app.route('/event/<int:event_id>')
def event_detail(event_id):
    """Display details for a specific event"""
    if 0 <= event_id < len(events_data):
        event = events_data[event_id]
        return render_template('event_detail.html', event=event, event_id=event_id)
    else:
        return "Event not found", 404

if __name__ == '__main__':
    # Load initial events
    load_events()
    
    # Start background update thread
    update_thread = threading.Thread(target=background_update, daemon=True)
    update_thread.start()
    
    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=8080)
