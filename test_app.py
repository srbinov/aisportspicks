#!/usr/bin/env python3
"""
Test the Flask app locally
"""

from app import app

if __name__ == '__main__':
    print("Starting NBA Betting System Web App...")
    print("Login credentials: bobsburger / bobsburger")
    print("Open your browser to: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
