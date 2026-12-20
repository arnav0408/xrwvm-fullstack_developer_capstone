import requests
import os
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()

backend_url = os.getenv(
    'backend_url', 'http://localhost:3030'
)

sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url', 'http://localhost:5050/'
)


def get_request(endpoint, **kwargs):
    url = backend_url.rstrip('/') + '/' + endpoint.lstrip('/')
    response = requests.get(url, params=kwargs, timeout=30)
    response.raise_for_status()
    return response.json()


def analyze_review_sentiments(text):
    url = sentiment_analyzer_url.rstrip(
        '/') + '/analyze/' + quote(text, safe='')
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def post_review(data_dict):
    url = backend_url.rstrip('/') + '/insert_review'
    response = requests.post(url, json=data_dict, timeout=30)
    response.raise_for_status()
    return response.json()
