import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import json
import time

class HarvardEventsScraper:
    def __init__(self):
        self.base_url = "https://careerservices.fas.harvard.edu/events/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'identity',  # Don't use compression
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def scrape_events(self, max_pages=3):
        """Scrape events from Harvard Career Services website"""
        all_events = []
        
        for page in range(1, max_pages + 1):
            if page == 1:
                url = self.base_url
            else:
                url = f"{self.base_url}page/{page}/"
            
            print(f"Scraping page {page}: {url}")
            
            try:
                # Add delay to be respectful
                if page > 1:
                    time.sleep(2)
                
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                
                # Handle encoding properly
                response.encoding = response.apparent_encoding or 'utf-8'
                html_content = response.text
                
                # Optional: Log content length for debugging
                if page == 1:
                    print(f"Retrieved {len(html_content)} characters from page")
                
                soup = BeautifulSoup(html_content, 'html.parser')
                events = self.parse_events_from_page(soup)
                all_events.extend(events)
                
                # Check if there are more pages
                if not self.has_next_page(soup):
                    break
                    
            except Exception as e:
                print(f"Error scraping page {page}: {e}")
                # If we get blocked, log the error and continue
                if "403" in str(e) or "Forbidden" in str(e):
                    print("Website is blocking requests. Unable to scrape events.")
                    print("The scraper may need to be updated to handle anti-bot measures.")
                break
        
        return all_events
    
    def parse_events_from_page(self, soup):
        """Parse events from a single page"""
        events = []
        
        # Look for WordPress post entries (common structure for Harvard sites)
        event_containers = soup.find_all(['article', 'div'], class_=re.compile(r'post|entry|event'))
        
        # Also try looking for specific event structures
        if not event_containers:
            # Look for divs with event-related classes
            event_containers = soup.find_all('div', class_=re.compile(r'event|calendar|listing'))
        
        # Try finding by common event patterns
        if not event_containers:
            # Look for any container with event-like content
            potential_containers = soup.find_all(['div', 'section', 'article'])
            for container in potential_containers:
                text = container.get_text().lower()
                if any(keyword in text for keyword in ['event:', 'workshop', 'session', 'seminar', 'panel']):
                    event_containers.append(container)
        
        print(f"Found {len(event_containers)} potential event containers")
        
        for i, container in enumerate(event_containers[:20]):  # Limit to first 20 to avoid spam
            event = self.extract_event_details(container)
            if event:
                events.append(event)
                print(f"✓ Extracted: {event['title'][:60]}...")
        
        # If we still didn't find events, try the alternative method
        if not events:
            print("No events found in containers, trying alternative extraction...")
            events = self.extract_events_alternative(soup)
        
        return events
    
    def extract_event_details(self, container):
        """Extract event details from a container element"""
        try:
            # Get all text from container for analysis
            container_text = container.get_text()
            
            # Look for event title - try multiple approaches
            title = None
            
            # Method 1: Look for headings with "Event:" prefix
            title_elem = container.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            if title_elem:
                title_text = title_elem.get_text().strip()
                if 'event:' in title_text.lower() or any(keyword in title_text.lower() for keyword in ['workshop', 'session', 'seminar', 'panel', 'info session']):
                    title = title_text
                    if title.lower().startswith('event: '):
                        title = title[7:]  # Remove "Event: " prefix
            
            # Method 2: Look for links that might be event titles
            if not title:
                link_elem = container.find('a', href=True)
                if link_elem:
                    link_text = link_elem.get_text().strip()
                    if len(link_text) > 10 and any(keyword in link_text.lower() for keyword in ['workshop', 'session', 'seminar', 'panel', 'info', 'career', 'job']):
                        title = link_text
            
            # Method 3: Look for any text that looks like an event title
            if not title:
                lines = container_text.split('\n')
                for line in lines[:5]:  # Check first 5 lines
                    line = line.strip()
                    if len(line) > 15 and any(keyword in line.lower() for keyword in ['workshop', 'session', 'seminar', 'panel', 'info session', 'career', 'gsas', 'hes']):
                        title = line
                        break
            
            if not title:
                return None
            
            # Clean up title
            title = re.sub(r'\s+', ' ', title).strip()
            if len(title) > 200:  # Truncate very long titles
                title = title[:200] + "..."
            
            # Look for date and time information with better patterns
            date = "Date TBD"
            time_str = "Time TBD"
            
            # Date patterns
            date_patterns = [
                r'(\w+day,\s+\w+\s+\d+,\s+\d{4})',  # Tuesday, October 14, 2025
                r'(\w+\s+\d+,\s+\d{4})',            # October 14, 2025
                r'(\d{1,2}/\d{1,2}/\d{4})',         # 10/14/2025
                r'(\w+\s+\d+)',                     # October 14
            ]
            
            for pattern in date_patterns:
                date_match = re.search(pattern, container_text)
                if date_match:
                    date = date_match.group(1)
                    break
            
            # Time patterns
            time_patterns = [
                r'(\d+(?::\d+)?\s*(?:am|pm)\s*-\s*\d+(?::\d+)?\s*(?:am|pm))',  # 12pm - 1pm
                r'(\d+(?::\d+)?\s*(?:am|pm))',                                  # 12pm
                r'from\s+(\d+(?::\d+)?\s*(?:am|pm)\s*-\s*\d+(?::\d+)?\s*(?:am|pm))',  # from 12pm - 1pm
            ]
            
            for pattern in time_patterns:
                time_match = re.search(pattern, container_text, re.IGNORECASE)
                if time_match:
                    time_str = time_match.group(1)
                    break
            
            # Look for location with improved patterns
            location = "Location TBD"
            location_patterns = [
                r'(Virtual)',
                r'(MCS[^,\n]*)',
                r'(Emerson\s+\d+)',
                r'(Bok Center[^,\n]*)',
                r'(\d+\s+Dunster Street[^,\n]*)',
                r'(Harvard[^,\n]*)',
                r'(Science Center[^,\n]*)',
            ]
            
            for pattern in location_patterns:
                location_match = re.search(pattern, container_text, re.IGNORECASE)
                if location_match:
                    location = location_match.group(1).strip()
                    break
            
            # Look for event URL
            url = None
            link_elem = container.find('a', href=True)
            if link_elem:
                href = link_elem['href']
                if href.startswith('/'):
                    url = f"https://careerservices.fas.harvard.edu{href}"
                elif href.startswith('http'):
                    url = href
            
            return {
                'title': title,
                'date': date,
                'time': time_str,
                'location': location,
                'url': url,
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error extracting event details: {e}")
            return None
    
    def extract_events_alternative(self, soup):
        """Alternative method to extract events using text patterns and DOM structure"""
        events = []
        
        # Method 1: Look for structured event data in the page
        # Try to find event listings by looking for common patterns
        all_text = soup.get_text()
        
        # Look for event-like patterns in the text
        event_patterns = [
            r'Event:\s*([^\n]+)',  # Event: Title
            r'([^:\n]*(?:Workshop|Session|Seminar|Panel|Info Session)[^:\n]*)',  # Workshop/Session titles
            r'([^:\n]*(?:GSAS|HES|Career|Job|Internship)[^:\n]*(?:Workshop|Session|Seminar|Panel)[^:\n]*)',  # GSAS/HES events
        ]
        
        potential_titles = []
        for pattern in event_patterns:
            matches = re.findall(pattern, all_text, re.IGNORECASE)
            potential_titles.extend(matches)
        
        # Remove duplicates and filter
        seen_titles = set()
        unique_titles = []
        for title in potential_titles:
            title = title.strip()
            if title and len(title) > 10 and title.lower() not in seen_titles:
                seen_titles.add(title.lower())
                unique_titles.append(title)
        
        print(f"Found {len(unique_titles)} potential event titles using alternative method")
        
        # For each potential title, try to find associated date/time/location
        for title in unique_titles[:15]:  # Limit to 15 events
            # Find the context around this title in the original text
            title_index = all_text.lower().find(title.lower())
            if title_index == -1:
                continue
                
            # Get surrounding text (500 chars before and after)
            start = max(0, title_index - 500)
            end = min(len(all_text), title_index + len(title) + 500)
            context = all_text[start:end]
            
            # Extract date, time, location from context
            date = "Date TBD"
            time_str = "Time TBD"
            location = "Location TBD"
            
            # Date extraction
            date_match = re.search(r'(\w+day,\s+\w+\s+\d+,\s+\d{4})', context)
            if not date_match:
                date_match = re.search(r'(\w+\s+\d+,\s+\d{4})', context)
            if date_match:
                date = date_match.group(1)
            
            # Time extraction
            time_match = re.search(r'(\d+(?::\d+)?\s*(?:am|pm)\s*-\s*\d+(?::\d+)?\s*(?:am|pm))', context, re.IGNORECASE)
            if not time_match:
                time_match = re.search(r'(\d+(?::\d+)?\s*(?:am|pm))', context, re.IGNORECASE)
            if time_match:
                time_str = time_match.group(1)
            
            # Location extraction
            location_keywords = ['Virtual', 'MCS', 'Emerson', 'Bok Center', 'Dunster Street', 'Science Center', 'Harvard']
            for keyword in location_keywords:
                if keyword.lower() in context.lower():
                    # Try to extract more context around the keyword
                    location_match = re.search(rf'({keyword}[^,\n.]*)', context, re.IGNORECASE)
                    if location_match:
                        location = location_match.group(1).strip()
                        break
            
            # Try to find URL in the surrounding HTML
            url = None
            # Look for links near the title in the original soup
            for link in soup.find_all('a', href=True):
                if title.lower()[:20] in link.get_text().lower() or link.get_text().lower() in title.lower():
                    href = link['href']
                    if href.startswith('/'):
                        url = f"https://careerservices.fas.harvard.edu{href}"
                    elif href.startswith('http'):
                        url = href
                    break
            
            events.append({
                'title': title,
                'date': date,
                'time': time_str,
                'location': location,
                'url': url,
                'scraped_at': datetime.now().isoformat()
            })
        
        return events
    
    def has_next_page(self, soup):
        """Check if there are more pages to scrape"""
        next_link = soup.find('a', string=re.compile(r'next|page\s+\d+', re.IGNORECASE))
        return next_link is not None
    
    def save_events_to_json(self, events, filename='events.json'):
        """Save events to a JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(events, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(events)} events to {filename}")

def main():
    scraper = HarvardEventsScraper()
    
    print("Scraping real events from Harvard Career Center...")
    events = scraper.scrape_events(max_pages=3)  # Try 3 pages for more events
    
    if len(events) == 0:
        print("\n❌ No events were successfully scraped from the website.")
        print("This could be due to:")
        print("- Website structure changes")
        print("- Anti-scraping measures") 
        print("- Network connectivity issues")
        print("- Website maintenance")
        print("\nPlease try again later or check the website manually.")
        return []
    
    print(f"\n✅ Successfully scraped {len(events)} real events from the website!")
    
    print(f"\nDisplaying {len(events)} events:")
    for i, event in enumerate(events[:5], 1):  # Show first 5 events
        print(f"\n{i}. {event['title']}")
        print(f"   Date: {event['date']}")
        print(f"   Time: {event['time']}")
        print(f"   Location: {event['location']}")
        if event['url']:
            print(f"   URL: {event['url']}")
    
    if len(events) > 5:
        print(f"\n... and {len(events) - 5} more events")
    
    scraper.save_events_to_json(events)
    return events

if __name__ == "__main__":
    main()
