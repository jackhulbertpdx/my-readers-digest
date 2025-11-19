"""
Feedback API Server
Flask API to handle thumbs up/down feedback from the digest emails.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from database import DigestDatabase

load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize database
db = DigestDatabase()
db.connect()
db.initialize_schema()

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'ok', 'message': 'Feedback API is running'}), 200


@app.route('/feedback', methods=['POST', 'GET'])
def record_feedback():
    """
    Record feedback from a digest.

    POST: Expected JSON payload
    GET: Expected query parameters for email compatibility

    Parameters:
        newsletter_id: ID of the newsletter
        snippet_id: ID of the snippet
        event_type: "thumbs_up" or "thumbs_down"
        source_name: Name of the content source
        topic: Topic/category of the snippet
    """
    try:
        # Handle both POST (JSON) and GET (query params) for email compatibility
        if request.method == 'POST':
            data = request.get_json()
        else:  # GET
            data = {
                'newsletter_id': request.args.get('newsletter_id'),
                'snippet_id': request.args.get('snippet_id'),
                'event_type': request.args.get('event_type'),
                'source_name': request.args.get('source_name'),
                'source_url': request.args.get('source_url'),
                'snippet_title': request.args.get('snippet_title'),
                'topic': request.args.get('topic'),
                'user_email': request.args.get('user_email')
            }

        # Validate required fields
        required_fields = ['newsletter_id', 'snippet_id', 'event_type', 'source_name', 'source_url']
        missing_fields = [field for field in required_fields if field not in data or not data[field]]

        if missing_fields:
            if request.method == 'GET':
                return f"""
                <html>
                    <head><title>Error</title></head>
                    <body style="font-family: Arial; text-align: center; padding: 50px;">
                        <h2>❌ Error Recording Feedback</h2>
                        <p>Missing required information: {', '.join(missing_fields)}</p>
                    </body>
                </html>
                """, 400
            return jsonify({
                'error': 'Missing required fields',
                'missing': missing_fields
            }), 400

        # Validate event_type
        if data['event_type'] not in ['thumbs_up', 'thumbs_down']:
            if request.method == 'GET':
                return """
                <html>
                    <head><title>Error</title></head>
                    <body style="font-family: Arial; text-align: center; padding: 50px;">
                        <h2>❌ Invalid Feedback Type</h2>
                        <p>Feedback must be thumbs_up or thumbs_down</p>
                    </body>
                </html>
                """, 400
            return jsonify({
                'error': 'Invalid event_type',
                'message': 'event_type must be "thumbs_up" or "thumbs_down"'
            }), 400

        # Record the feedback
        success = db.record_feedback_event(
            newsletter_id=data['newsletter_id'],
            snippet_id=data['snippet_id'],
            event_type=data['event_type'],
            source_name=data['source_name'],
            source_url=data['source_url'],
            snippet_title=data.get('snippet_title'),
            topic=data.get('topic'),
            user_email=data.get('user_email')
        )

        if success:
            # Return HTML page for GET (email clicks)
            if request.method == 'GET':
                emoji = '👍' if data['event_type'] == 'thumbs_up' else '👎'
                return f"""
                <html>
                    <head>
                        <title>Feedback Recorded</title>
                        <style>
                            body {{
                                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
                                text-align: center;
                                padding: 50px;
                                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                color: white;
                                margin: 0;
                                min-height: 100vh;
                                display: flex;
                                flex-direction: column;
                                justify-content: center;
                                align-items: center;
                            }}
                            .card {{
                                background: white;
                                color: #2c3e50;
                                padding: 40px;
                                border-radius: 12px;
                                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                                max-width: 500px;
                            }}
                            .emoji {{
                                font-size: 64px;
                                margin-bottom: 20px;
                            }}
                            h1 {{
                                margin: 0 0 15px 0;
                                font-size: 32px;
                            }}
                            p {{
                                font-size: 18px;
                                color: #718096;
                                line-height: 1.6;
                            }}
                            .source {{
                                margin-top: 20px;
                                padding: 15px;
                                background: #f8f9fa;
                                border-radius: 6px;
                                font-size: 14px;
                            }}
                        </style>
                    </head>
                    <body>
                        <div class="card">
                            <div class="emoji">{emoji}</div>
                            <h1>Thank You!</h1>
                            <p>Your feedback has been recorded and will help us curate better content for you.</p>
                            <div class="source">
                                <strong>Source:</strong> {data['source_name']}<br>
                                <strong>Category:</strong> {data['topic']}
                            </div>
                            <p style="margin-top: 30px; font-size: 14px;">
                                You can close this window now.
                            </p>
                        </div>
                    </body>
                </html>
                """

            # Return JSON for POST (API calls)
            return jsonify({
                'success': True,
                'message': 'Feedback recorded successfully'
            }), 200
        else:
            if request.method == 'GET':
                return """
                <html>
                    <head><title>Error</title></head>
                    <body style="font-family: Arial; text-align: center; padding: 50px;">
                        <h2>❌ Error</h2>
                        <p>Failed to record feedback. Please try again later.</p>
                    </body>
                </html>
                """, 500
            return jsonify({
                'error': 'Failed to record feedback'
            }), 500

    except Exception as e:
        print(f"Error in /feedback endpoint: {str(e)}")
        if request.method == 'GET':
            return f"""
            <html>
                <head><title>Error</title></head>
                <body style="font-family: Arial; text-align: center; padding: 50px;">
                    <h2>❌ Server Error</h2>
                    <p>An error occurred: {str(e)}</p>
                </body>
            </html>
            """, 500
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500


@app.route('/scores/sources', methods=['GET'])
def get_source_scores():
    """Get source scores."""
    try:
        scores = db.get_source_scores()
        return jsonify(scores), 200
    except Exception as e:
        return jsonify({
            'error': 'Failed to get source scores',
            'message': str(e)
        }), 500


@app.route('/scores/topics', methods=['GET'])
def get_topic_scores():
    """Get topic scores."""
    try:
        scores = db.get_topic_scores()
        return jsonify(scores), 200
    except Exception as e:
        return jsonify({
            'error': 'Failed to get topic scores',
            'message': str(e)
        }), 500


@app.route('/stats', methods=['GET'])
def get_stats():
    """Get overall statistics."""
    try:
        source_scores = db.get_source_scores()
        topic_scores = db.get_topic_scores()

        total_feedback = sum(s['thumbs_up'] + s['thumbs_down'] for s in source_scores)

        stats = {
            'total_feedback_events': total_feedback,
            'sources_tracked': len(source_scores),
            'topics_tracked': len(topic_scores),
            'top_sources': source_scores[:5] if source_scores else [],
            'top_topics': topic_scores[:3] if topic_scores else []
        }

        return jsonify(stats), 200
    except Exception as e:
        return jsonify({
            'error': 'Failed to get stats',
            'message': str(e)
        }), 500


@app.route('/debug/db', methods=['GET'])
def debug_database():
    """Debug endpoint to check database connection."""
    try:
        import os

        has_token = bool(os.getenv('MOTHERDUCK_TOKEN'))
        connection_string = db.connection_string if hasattr(db, 'connection_string') else 'unknown'
        is_connected = db.conn is not None

        debug_info = {
            'has_motherduck_token': has_token,
            'token_length': len(os.getenv('MOTHERDUCK_TOKEN', '')) if has_token else 0,
            'connection_string_type': 'motherduck' if 'md:' in connection_string else 'local',
            'is_connected': is_connected,
            'database_name': db.db_name if hasattr(db, 'db_name') else 'unknown'
        }

        # Try a test query
        if is_connected:
            try:
                result = db.conn.execute("SELECT 1 as test").fetchone()
                debug_info['test_query'] = 'success' if result else 'failed'
            except Exception as e:
                debug_info['test_query'] = f'error: {str(e)}'

        return jsonify(debug_info), 200
    except Exception as e:
        return jsonify({
            'error': 'Debug endpoint failed',
            'message': str(e)
        }), 500


if __name__ == '__main__':
    # Get port from environment or use 5001 as default
    port = int(os.getenv('API_PORT', 5001))

    print("\n🚀 Starting Feedback API Server")
    print("=" * 60)
    print(f"API running at: http://localhost:{port}")
    print(f"Health check: http://localhost:{port}/health")
    print(f"Source scores: http://localhost:{port}/scores/sources")
    print(f"Topic scores: http://localhost:{port}/scores/topics")
    print(f"Stats: http://localhost:{port}/stats")
    print("=" * 60)
    print("\n💡 Press Ctrl+C to stop the server\n")

    # Run the server
    app.run(
        host='0.0.0.0',
        port=port,
        debug=True
    )
