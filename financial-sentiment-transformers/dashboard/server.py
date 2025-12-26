#!/usr/bin/env python3
"""
Simple HTTP Server for FinSentiment AI Dashboard
Serves the dashboard on http://localhost:8080
"""

import http.server
import socketserver
import os
import sys
import json
from pathlib import Path
from urllib.parse import urlparse, parse_qs

# Configuration
PORT = 8080
DIRECTORY = Path(__file__).parent
PROJECT_ROOT = DIRECTORY.parent

# Load environment variables
def load_env_config():
    """Load configuration from .env file"""
    # Check multiple possible locations for .env
    possible_paths = [
        PROJECT_ROOT / 'config' / '.env',  # Local development: ../config/.env
        Path('/app/config/.env'),           # Docker: /app/config/.env
        DIRECTORY.parent / 'config' / '.env' # Alternative relative path
    ]
    
    config = {}
    env_file = None
    
    for path in possible_paths:
        if path.exists():
            env_file = path
            break
    
    if env_file:
        try:
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        config[key.strip()] = value.strip()
            print(f"✅ Loaded configuration from {env_file}")
        except Exception as e:
            print(f"⚠️  Error loading .env: {e}")
    else:
        print(f"⚠️  No .env file found in any of the expected locations")
    
    return config

ENV_CONFIG = load_env_config()

class CORSHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP Request Handler with CORS support"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIRECTORY), **kwargs)
    
    def end_headers(self):
        """Add CORS headers to allow API requests"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()
    
    def do_GET(self):
        """Handle GET requests, including API endpoints"""
        parsed_path = urlparse(self.path)
        
        # API endpoint for configuration
        if parsed_path.path == '/api/config':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Send configuration (only non-sensitive data or obfuscate)
            config_data = {
                'apiKeyConfigured': 'FINNHUB_API_KEY' in ENV_CONFIG and bool(ENV_CONFIG.get('FINNHUB_API_KEY')),
                'apiKey': ENV_CONFIG.get('FINNHUB_API_KEY', ''),
                'telegramConfigured': 'TELEGRAM_BOT_TOKEN' in ENV_CONFIG and 'TELEGRAM_CHAT_ID' in ENV_CONFIG,
                'telegramToken': ENV_CONFIG.get('TELEGRAM_BOT_TOKEN', ''),
                'telegramChatId': ENV_CONFIG.get('TELEGRAM_CHAT_ID', '')
            }
            
            self.wfile.write(json.dumps(config_data).encode())
            return
        
        # Serve static files normally
        super().do_GET()
    
    def do_OPTIONS(self):
        """Handle OPTIONS requests for CORS preflight"""
        self.send_response(200)
        self.end_headers()
    
    def log_message(self, format, *args):
        """Custom log format with emoji"""
        status_code = args[1] if len(args) > 1 else ''
        
        # Add emoji based on status code
        if status_code.startswith('2'):
            emoji = '✅'
        elif status_code.startswith('3'):
            emoji = '🔄'
        elif status_code.startswith('4'):
            emoji = '⚠️'
        elif status_code.startswith('5'):
            emoji = '❌'
        else:
            emoji = '📄'
        
        print(f"{emoji} {args[0]} - {status_code}")

def main():
    """Start the HTTP server"""
    try:
        # Verify we're in the correct directory
        if not (DIRECTORY / 'index.html').exists():
            print("❌ Error: index.html not found in current directory")
            print(f"📁 Current directory: {DIRECTORY}")
            sys.exit(1)
        
        # Create server
        with socketserver.TCPServer(("", PORT), CORSHTTPRequestHandler) as httpd:
            print("=" * 60)
            print("🚀 FinSentiment AI Dashboard Server")
            print("=" * 60)
            print(f"📡 Server started on port {PORT}")
            print(f"🌐 Open your browser and navigate to:")
            print(f"   \033[1;36mhttp://localhost:{PORT}\033[0m")
            print(f"📁 Serving files from: {DIRECTORY}")
            print("=" * 60)
            print("💡 Press Ctrl+C to stop the server")
            print("=" * 60)
            print()
            
            # Start serving
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n")
                print("=" * 60)
                print("🛑 Server stopped by user")
                print("=" * 60)
                sys.exit(0)
                
    except OSError as e:
        if e.errno == 48 or e.errno == 98:  # Address already in use
            print(f"❌ Error: Port {PORT} is already in use")
            print(f"💡 Try closing other applications or use a different port")
        else:
            print(f"❌ Error starting server: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
