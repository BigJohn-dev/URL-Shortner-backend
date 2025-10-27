from flask import Blueprint, request, jsonify, redirect, Response
from . import mongo
import string, random

url_shortener_bp = Blueprint('url_shortener', __name__)

def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

@url_shortener_bp.route('/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    long_url = data.get('url')

    if not long_url:
        return jsonify({'error': 'URL is required'}), 400

    if not long_url.startswith(('http://', 'https://')):
        long_url = 'http://' + long_url

    urls_collection = mongo.db.urls

    existing = urls_collection.find_one({'long_url': long_url})
    if existing:
        short_code = existing['short_code']
    else:
        short_code = generate_short_code()
        urls_collection.insert_one({
            'long_url': long_url,
            'short_code': short_code
        })

    short_url = f'http://localhost:5000/{short_code}'
    return jsonify({'short_url': short_url})


@url_shortener_bp.route('/<short_code>')
def redirect_to_url(short_code):
    urls_collection = mongo.db.urls
    url_data = urls_collection.find_one({'short_code': short_code})

    if url_data:
        long_url = url_data['long_url']
        long_url = str(long_url).strip()

        response = Response(status=302)
        response.headers["Location"] = long_url
        return response

    return jsonify({'error': 'URL not found'}), 404
