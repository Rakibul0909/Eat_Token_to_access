# app.py
import os
import requests
from flask import Flask, request, jsonify
from urllib.parse import urlparse, parse_qs

app = Flask(__name__)

# Target API URL – can be overridden by environment variable
TARGET_API_URL = os.environ.get("TARGET_API_URL", "https://api-otrss.garena.com/support/callback/")

@app.route('/dark', methods=['GET'])
def dark():
    # Get query parameters
    eat_token = request.args.get('eat_token')
    lang = request.args.get('lang', 'en')
    region = request.args.get('region', 'IND')
    account_id = request.args.get('account_id')
    nickname = request.args.get('nickname')

    if not eat_token:
        return jsonify({"error": "Missing eat_token parameter"}), 400

    # Forward relevant headers (skip problematic ones)
    headers_to_forward = {}
    for header, value in request.headers.items():
        if header.lower() in ['host', 'content-length', 'connection', 'transfer-encoding']:
            continue
        headers_to_forward[header] = value

    try:
        session = requests.Session()
        # Disable automatic redirect handling
        response = session.get(TARGET_API_URL, params={'access_token': eat_token},
                               headers=headers_to_forward, allow_redirects=False)
        
        # Follow redirects manually
        while response.status_code in (301, 302, 303, 307, 308):
            location = response.headers.get('Location')
            if not location:
                break
            if not location.startswith(('http://', 'https://')):
                base = urlparse(TARGET_API_URL)
                location = base._replace(path=location).geturl()
            response = session.get(location, headers=headers_to_forward, allow_redirects=False)

        final_url = response.url

        # Extract access_token from final URL
        parsed = urlparse(final_url)
        query_params = parse_qs(parsed.query)
        access_token = query_params.get('access_token', [None])[0]

        if not access_token:
            return jsonify({"error": "Access token not found in final URL"}), 500

        # Build JSON response with player info
        response_data = {
            "OWNER": "DARK OXO",
            "language": lang,
            "region": region,
            "account_id": account_id,
            "nickname": nickname,
            "access_token": access_token,
            "telegram": "@Test",
            "telegram_channel": "@Test",
            "thanks": "Thanks for using!"
        }
        return jsonify(response_data), 200

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
    # MADE BY DARK OXO
