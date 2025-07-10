import os
from urllib.parse import urljoin
import requests


from urllib.parse import urljoin

import requests

# from niffler_e_2_e_tests_python.tests.conftest import authenticated_user


class SpendsHttpClient:
    session: requests.Session
    base_url: str

    def __init__(self, base_url: str, authenticated_user):
        self.base_url = base_url
        self.session = requests.session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Authorization': f'Bearer {authenticated_user}',
            'Content-Type': 'application/json'
        })

    def set_token(self, token: str):
        if not token:
            raise ValueError("Token cannot be empty")

        # Полная очистка предыдущих заголовков авторизации
        self.session.headers.pop('Authorization', None)
        self.session.headers.update({
            'Authorization': f'Bearer {token.strip()}'
        })

        # Проверка что заголовок установился
        if 'Authorization' not in self.session.headers:
            raise RuntimeError("Failed to set auth header")



    def get_all_users(self, page: int = 0, search_query: str = "", sort: str = "username,ASC"):
        """
        Получение списка всех пользователей

        :param page: номер страницы (по умолчанию 0)
        :param search_query: строка поиска (по умолчанию пустая)
        :param sort: параметры сортировки (по умолчанию "username,ASC")
        :return: список пользователей (content из ответа)
        """
        response = self.session.get(
            f"{self.base_url}/v2/users/all",
            params={
                "page": page,
                "searchQuery": search_query,
                "sort": sort
            }
        )
        response.raise_for_status()  # Бросит исключение при статусе 4xx/5xx

        return response.json()["content"]






