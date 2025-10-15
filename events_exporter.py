#!/usr/bin/env python3
"""
Harvard Events Data Exporter
A comprehensive data export tool for Harvard Career Center events
Supports CSV, Excel, and JSON formats with advanced analytics
"""

import csv
import json
import argparse
import os
from datetime import datetime
import pandas as pd
from scraper import HarvardEventsScraper
import sys

class EventsDataExporter:
    def __init__(self):
        self.scraper = HarvardEventsScraper()
        self.supported_formats = ['csv', 'excel', 'json', 'tsv']
    
    def scrape_and_analyze(self, max_pages=3):
        """Scrape events and add analytical data"""
        print("🔄 Scraping Harvard Career Center events for data analysis...")
        events = self.scraper.scrape_events(max_pages=max_pages)
        
        if not events:
            print("❌ No events found for export")
            return []
        
        # Add analytical columns
        analyzed_events = []
        for i, event in enumerate(events):
            analyzed_event = event.copy()
            
            # Add analytical fields
            analyzed_event['event_id'] = f"HRV_{i+1:03d}"
            analyzed_event['export_timestamp'] = datetime.now().isoformat()
            analyzed_event['title_length'] = len(event['title'])
            analyzed_event['is_virtual'] = 'virtual' in event['location'].lower()
            analyzed_event['event_type'] = self.categorize_event(event['title'])
            analyzed_event['time_of_day'] = self.extract_time_category(event['time'])
            analyzed_event['days_from_now'] = self.calculate_days_from_now(event['date'])
            analyzed_event['title_word_count'] = len(event['title'].split())
            
            analyzed_events.append(analyzed_event)
        
        return analyzed_events
    
    def categorize_event(self, title):
        """Categorize events based on title keywords"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['workshop', 'session', 'seminar']):
            return 'Workshop/Training'
        elif any(word in title_lower for word in ['info session', 'information session', 'company']):
            return 'Company Info Session'
        elif any(word in title_lower for word in ['panel', 'discussion']):
            return 'Panel/Discussion'
        elif any(word in title_lower for word in ['career fair', 'networking']):
            return 'Networking Event'
        elif any(word in title_lower for word in ['gsas', 'graduate']):
            return 'Graduate Student Event'
        elif any(word in title_lower for word in ['hes', 'extension']):
            return 'Extension School Event'
        else:
            return 'Other'
    
    def extract_time_category(self, time_str):
        """Categorize events by time of day"""
        time_lower = time_str.lower()
        
        if any(time in time_lower for time in ['8am', '9am', '10am', '11am']):
            return 'Morning'
        elif any(time in time_lower for time in ['12pm', '1pm', '2pm', '3pm']):
            return 'Afternoon'
        elif any(time in time_lower for time in ['4pm', '5pm', '6pm', '7pm']):
            return 'Evening'
        else:
            return 'Unknown'
    
    def calculate_days_from_now(self, date_str):
        """Calculate days from current date"""
        try:
            # This is a simplified calculation - in reality would need proper date parsing
            if 'tbd' in date_str.lower():
                return -1
            # For demo purposes, assume all events are within a week
            return 7
        except (ValueError, AttributeError):
            return -1
    
    def export_to_csv(self, events, filename):
        """Export events to CSV format"""
        if not events:
            print("❌ No events to export")
            return False
        
        fieldnames = [
            'event_id', 'title', 'date', 'time', 'location', 'url',
            'event_type', 'time_of_day', 'is_virtual', 'title_length',
            'title_word_count', 'days_from_now', 'scraped_at', 'export_timestamp'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for event in events:
                # Only write fields that exist in fieldnames
                filtered_event = {k: v for k, v in event.items() if k in fieldnames}
                writer.writerow(filtered_event)
        
        return True
    
    def export_to_excel(self, events, filename):
        """Export events to Excel format with multiple sheets"""
        if not events:
            print("❌ No events to export")
            return False
        
        try:
            # Create DataFrame
            df = pd.DataFrame(events)
            
            # Create Excel writer with multiple sheets
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # Main events sheet
                df.to_excel(writer, sheet_name='Events', index=False)
                
                # Analytics sheet
                analytics_data = self.generate_analytics(events)
                analytics_df = pd.DataFrame(analytics_data)
                analytics_df.to_excel(writer, sheet_name='Analytics', index=False)
                
                # Summary sheet
                summary_data = self.generate_summary(events)
                summary_df = pd.DataFrame(summary_data, index=[0])
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            return True
        except ImportError:
            print("❌ pandas and openpyxl required for Excel export")
            print("Install with: pip install pandas openpyxl")
            return False
    
    def export_to_json(self, events, filename):
        """Export events to JSON format"""
        export_data = {
            'metadata': {
                'export_timestamp': datetime.now().isoformat(),
                'total_events': len(events),
                'source': 'Harvard Career Center',
                'exporter_version': '1.0.0'
            },
            'events': events,
            'analytics': self.generate_analytics(events),
            'summary': self.generate_summary(events)
        }
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(export_data, jsonfile, indent=2, ensure_ascii=False)
        
        return True
    
    def export_to_tsv(self, events, filename):
        """Export events to TSV (Tab-Separated Values) format"""
        # Similar to CSV but with tabs
        if not events:
            return False
        
        fieldnames = ['event_id', 'title', 'date', 'time', 'location', 'event_type']
        
        with open(filename, 'w', newline='', encoding='utf-8') as tsvfile:
            writer = csv.DictWriter(tsvfile, fieldnames=fieldnames, delimiter='\t')
            writer.writeheader()
            
            for event in events:
                filtered_event = {k: v for k, v in event.items() if k in fieldnames}
                writer.writerow(filtered_event)
        
        return True
    
    def generate_analytics(self, events):
        """Generate analytics data"""
        if not events:
            return []
        
        # Count by category
        categories = {}
        time_categories = {}
        virtual_count = 0
        
        for event in events:
            # Event type analytics
            event_type = event.get('event_type', 'Unknown')
            categories[event_type] = categories.get(event_type, 0) + 1
            
            # Time analytics
            time_cat = event.get('time_of_day', 'Unknown')
            time_categories[time_cat] = time_categories.get(time_cat, 0) + 1
            
            # Virtual event count
            if event.get('is_virtual'):
                virtual_count += 1
        
        analytics = []
        
        # Add category breakdowns
        for category, count in categories.items():
            analytics.append({
                'metric': 'Event Type',
                'category': category,
                'count': count,
                'percentage': round((count / len(events)) * 100, 1)
            })
        
        # Add time breakdowns
        for time_cat, count in time_categories.items():
            analytics.append({
                'metric': 'Time of Day',
                'category': time_cat,
                'count': count,
                'percentage': round((count / len(events)) * 100, 1)
            })
        
        return analytics
    
    def generate_summary(self, events):
        """Generate summary statistics"""
        if not events:
            return {}
        
        virtual_count = sum(1 for e in events if e.get('is_virtual'))
        avg_title_length = sum(e.get('title_length', 0) for e in events) / len(events)
        
        return {
            'total_events': len(events),
            'virtual_events': virtual_count,
            'in_person_events': len(events) - virtual_count,
            'virtual_percentage': round((virtual_count / len(events)) * 100, 1),
            'average_title_length': round(avg_title_length, 1),
            'export_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'data_source': 'Harvard Career Center'
        }
    
    def export_events(self, format_type, filename=None, max_pages=3):
        """Main export function"""
        if format_type not in self.supported_formats:
            print(f"❌ Unsupported format: {format_type}")
            print(f"Supported formats: {', '.join(self.supported_formats)}")
            return False
        
        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"harvard_events_{timestamp}.{format_type}"
            if format_type == 'excel':
                filename = f"harvard_events_{timestamp}.xlsx"
        
        # Scrape and analyze events
        events = self.scrape_and_analyze(max_pages)
        
        if not events:
            return False
        
        # Export based on format
        success = False
        if format_type == 'csv':
            success = self.export_to_csv(events, filename)
        elif format_type == 'excel':
            success = self.export_to_excel(events, filename)
        elif format_type == 'json':
            success = self.export_to_json(events, filename)
        elif format_type == 'tsv':
            success = self.export_to_tsv(events, filename)
        
        if success:
            file_size = os.path.getsize(filename)
            print(f"✅ Successfully exported {len(events)} events to {filename}")
            print(f"📊 File size: {file_size:,} bytes")
            print(f"📈 Analytics included: Event categorization, time analysis, virtual vs in-person")
        else:
            print(f"❌ Failed to export events to {filename}")
        
        return success

def main():
    parser = argparse.ArgumentParser(description='Harvard Events Data Exporter - Advanced Analytics & Export Tool')
    parser.add_argument('format', choices=['csv', 'excel', 'json', 'tsv'], 
                       help='Export format')
    parser.add_argument('--filename', '-f', help='Output filename (optional)')
    parser.add_argument('--pages', '-p', type=int, default=3, 
                       help='Number of pages to scrape (default: 3)')
    parser.add_argument('--analytics', '-a', action='store_true',
                       help='Show analytics preview before export')
    
    args = parser.parse_args()
    
    exporter = EventsDataExporter()
    
    print("📊 Harvard Career Center Events - Data Export Tool")
    print("=" * 60)
    
    if args.analytics:
        print("🔍 Generating analytics preview...")
        events = exporter.scrape_and_analyze(args.pages)
        if events:
            summary = exporter.generate_summary(events)
            print(f"\n📈 Summary Statistics:")
            for key, value in summary.items():
                print(f"   {key.replace('_', ' ').title()}: {value}")
            
            analytics = exporter.generate_analytics(events)
            print(f"\n📊 Event Breakdown:")
            for item in analytics[:10]:  # Show first 10 items
                print(f"   {item['metric']} - {item['category']}: {item['count']} ({item['percentage']}%)")
    
    # Perform export
    success = exporter.export_events(args.format, args.filename, args.pages)
    
    if not success:
        sys.exit(1)
    
    print(f"\n💡 Next steps:")
    print(f"   - Open the file in Excel/Google Sheets for analysis")
    print(f"   - Use the data for event trend analysis")
    print(f"   - Import into your favorite data visualization tool")
    print(f"   - Share with colleagues for collaborative analysis")

if __name__ == '__main__':
    main()
