
from urllib.parse import urljoin
import requests
from typing import Dict, List


class NifflerCategoriesClient:
    def __init__(self, base_url: str, auth_token: str):  # Изменили параметр на auth_token
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Authorization': auth_token,  # Уже содержит 'Bearer '
            'Content-Type': 'application/json'
        })

    def get_categories(self) -> List[Dict]:
        response = self.session.get(urljoin(self.base_url, "/api/categories/all"))
        response.raise_for_status()
        return response.json()