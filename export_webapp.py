from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
from events_exporter import EventsDataExporter
import os
import tempfile
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = 'harvard_events_exporter_secret_key'

# Global exporter instance
exporter = EventsDataExporter()

@app.route('/')
def index():
    """Main page with export form"""
    return render_template('export_form.html')

@app.route('/preview')
def preview_events():
    """Preview events with current filters"""
    try:
        # Get filter parameters
        pages = int(request.args.get('pages', 2))
        event_types = request.args.getlist('event_types')
        time_categories = request.args.getlist('time_categories')
        virtual_only = request.args.get('virtual_only') == 'true'
        
        # Scrape events
        events = exporter.scrape_and_analyze(max_pages=pages)
        
        # Apply filters
        filtered_events = apply_filters(events, event_types, time_categories, virtual_only)
        
        # Generate summary
        summary = exporter.generate_summary(filtered_events) if filtered_events else {}
        analytics = exporter.generate_analytics(filtered_events) if filtered_events else []
        
        return jsonify({
            'success': True,
            'events': filtered_events[:10],  # Show first 10 for preview
            'total_events': len(filtered_events),
            'summary': summary,
            'analytics': analytics[:8]  # Show top 8 analytics
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/export', methods=['POST'])
def export_events():
    """Export filtered events to CSV"""
    try:
        # Get form data
        data = request.get_json()
        pages = int(data.get('pages', 2))
        event_types = data.get('event_types', [])
        time_categories = data.get('time_categories', [])
        virtual_only = data.get('virtual_only', False)
        export_format = data.get('format', 'csv')
        include_analytics = data.get('include_analytics', True)
        
        # Scrape events
        events = exporter.scrape_and_analyze(max_pages=pages)
        
        # Apply filters
        filtered_events = apply_filters(events, event_types, time_categories, virtual_only)
        
        if not filtered_events:
            return jsonify({
                'success': False,
                'error': 'No events match your filters'
            }), 400
        
        # Create temporary file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"harvard_events_filtered_{timestamp}.{export_format}"
        
        if export_format == 'excel':
            filename = f"harvard_events_filtered_{timestamp}.xlsx"
        
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        
        # Export based on format
        success = False
        if export_format == 'csv':
            success = exporter.export_to_csv(filtered_events, temp_path)
        elif export_format == 'excel':
            success = exporter.export_to_excel(filtered_events, temp_path)
        elif export_format == 'json':
            success = exporter.export_to_json(filtered_events, temp_path)
        elif export_format == 'tsv':
            success = exporter.export_to_tsv(filtered_events, temp_path)
        
        if success:
            return jsonify({
                'success': True,
                'download_url': f'/download/{filename}',
                'total_events': len(filtered_events),
                'filename': filename
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Export failed'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Download exported file"""
    try:
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        
        if not os.path.exists(temp_path):
            flash('File not found or expired', 'error')
            return redirect(url_for('index'))
        
        return send_file(temp_path, as_attachment=True, download_name=filename)
        
    except Exception as e:
        flash(f'Download error: {str(e)}', 'error')
        return redirect(url_for('index'))

def apply_filters(events, event_types, time_categories, virtual_only):
    """Apply user-selected filters to events"""
    filtered = events
    
    # Filter by event types
    if event_types:
        filtered = [e for e in filtered if e.get('event_type') in event_types]
    
    # Filter by time categories
    if time_categories:
        filtered = [e for e in filtered if e.get('time_of_day') in time_categories]
    
    # Filter by virtual only
    if virtual_only:
        filtered = [e for e in filtered if e.get('is_virtual')]
    
    return filtered

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
