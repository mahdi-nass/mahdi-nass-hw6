#!/usr/bin/env python3
"""
Harvard Events CLI Tool
A command-line interface for filtering and displaying Harvard Career Center events
"""

import argparse
import json
import os
from datetime import datetime
from scraper import HarvardEventsScraper
import sys

class EventsCLI:
    def __init__(self):
        self.history_file = 'events_history.json'
        self.scraper = HarvardEventsScraper()
    
    def load_history(self):
        """Load previously seen events to avoid duplicates"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                return []
        return []
    
    def save_history(self, events):
        """Save current events to history"""
        history = self.load_history()
        
        # Add new events to history
        for event in events:
            event_id = f"{event['title']}_{event['date']}"
            if event_id not in [h.get('id') for h in history]:
                history.append({
                    'id': event_id,
                    'title': event['title'],
                    'date': event['date'],
                    'seen_at': datetime.now().isoformat()
                })
        
        # Keep only last 100 events
        history = history[-100:]
        
        with open(self.history_file, 'w') as f:
            json.dump(history, f, indent=2)
    
    def filter_events(self, events, keywords=None, new_only=False):
        """Filter events based on keywords and newness"""
        filtered = events
        
        # Filter by keywords
        if keywords:
            keyword_list = [k.lower().strip() for k in keywords.split(',')]
            filtered = []
            for event in events:
                event_text = f"{event['title']} {event['location']}".lower()
                if any(keyword in event_text for keyword in keyword_list):
                    filtered.append(event)
        
        # Filter for new events only
        if new_only:
            history = self.load_history()
            seen_ids = [h.get('id') for h in history]
            filtered = [e for e in filtered if f"{e['title']}_{e['date']}" not in seen_ids]
        
        return filtered
    
    def display_events(self, events, show_details=False):
        """Display events in terminal with nice formatting"""
        if not events:
            print("🚫 No events found matching your criteria")
            return
        
        print(f"\n📅 Found {len(events)} Harvard Career Center Events")
        print("=" * 60)
        
        for i, event in enumerate(events, 1):
            # Event header
            print(f"\n{i}. 📍 {event['title']}")
            print(f"   📅 {event['date']}")
            print(f"   ⏰ {event['time']}")
            print(f"   🏢 {event['location']}")
            
            if show_details and event.get('url'):
                print(f"   🔗 {event['url']}")
            
            if show_details:
                print(f"   🕐 Scraped: {event.get('scraped_at', 'Unknown')}")
            
            print("-" * 40)
    
    def run_interactive(self):
        """Interactive mode for exploring events"""
        print("🎓 Harvard Events CLI - Interactive Mode")
        print("Type 'help' for commands, 'quit' to exit\n")
        
        while True:
            try:
                command = input("events> ").strip().lower()
                
                if command == 'quit' or command == 'exit':
                    print("👋 Goodbye!")
                    break
                elif command == 'help':
                    self.show_help()
                elif command == 'refresh' or command == 'scrape':
                    print("🔄 Scraping latest events...")
                    events = self.scraper.scrape_events(max_pages=2)
                    self.save_history(events)
                    self.display_events(events)
                elif command.startswith('filter '):
                    keywords = command[7:]  # Remove 'filter '
                    print(f"🔍 Filtering events for: {keywords}")
                    events = self.scraper.scrape_events(max_pages=2)
                    filtered = self.filter_events(events, keywords)
                    self.display_events(filtered)
                elif command == 'new':
                    print("🆕 Showing only new events...")
                    events = self.scraper.scrape_events(max_pages=2)
                    new_events = self.filter_events(events, new_only=True)
                    self.display_events(new_events, show_details=True)
                    self.save_history(events)
                elif command == 'all':
                    print("📋 Showing all events...")
                    events = self.scraper.scrape_events(max_pages=2)
                    self.display_events(events, show_details=True)
                else:
                    print("❓ Unknown command. Type 'help' for available commands.")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def show_help(self):
        """Show available commands"""
        print("""
📖 Available Commands:
  all              - Show all current events
  new              - Show only new events (not seen before)
  filter <keywords> - Filter events by keywords (comma-separated)
  refresh          - Refresh and show all events
  help             - Show this help message
  quit             - Exit the program

💡 Examples:
  filter internship,consulting
  filter virtual
  filter gsas
        """)

def main():
    parser = argparse.ArgumentParser(description='Harvard Career Center Events CLI')
    parser.add_argument('--keywords', '-k', help='Filter events by keywords (comma-separated)')
    parser.add_argument('--new-only', '-n', action='store_true', help='Show only new events')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    parser.add_argument('--details', '-d', action='store_true', help='Show detailed event information')
    
    args = parser.parse_args()
    
    cli = EventsCLI()
    
    if args.interactive:
        cli.run_interactive()
    else:
        try:
            print("🔄 Scraping Harvard Career Center events...")
            events = cli.scraper.scrape_events(max_pages=2)
            
            if not events:
                print("❌ No events found. Check your internet connection.")
                sys.exit(1)
            
            # Filter events
            filtered_events = cli.filter_events(events, args.keywords, args.new_only)
            
            # Display results
            cli.display_events(filtered_events, args.details)
            
            # Save to history
            cli.save_history(events)
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)

if __name__ == '__main__':
    main()
