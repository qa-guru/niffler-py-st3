from urllib.parse import urljoin
import requests
import uuid
from typing import Dict, List, Any


class NifflerSpendingClient:
    def __init__(self, base_url: str, auth_token: str):
        """
        Клиент для работы с расходами через API

        :param base_url: Базовый URL API (например, "http://gateway.niffler.dc:8090")
        :param auth_token: Токен авторизации с префиксом "Bearer "
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Authorization': auth_token,
            'Content-Type': 'application/json'
        })

    def create_spending(
            self,
            category: str,
            amount: float,
            description: str = "Test spending",
            currency: str = "USD",
            spend_date: str = "2023-01-01",
            username: str = "aslavret"
    ) -> Dict[str, Any]:
        """
        Создает новую запись о расходе

        :param category: Название категории расхода
        :param amount: Сумма расхода
        :param description: Описание расхода
        :param currency: Валюта (по умолчанию USD)
        :param spend_date: Дата расхода в формате YYYY-MM-DD
        :param username: Имя пользователя
        :return: Созданная запись о расходе
        """
        url = urljoin(self.base_url, "/spends/add")

        data = {
            "id": str(uuid.uuid4()),
            "spendDate": spend_date,
            "category": {
                "id": str(uuid.uuid4()),
                "name": category,
                "username": username,
                "archived": False
            },
            "currency": currency,
            "amount": amount,
            "description": description,
            "username": username
        }

        response = self.session.post(url, json=data)
        response.raise_for_status()
        return response.json()

    def delete_spending(self, spending_id: str) -> bool:
        """
        Удаляет запись о расходе

        :param spending_id: ID расхода для удаления
        :return: True если удаление прошло успешно
        """
        url = urljoin(self.base_url, f"/spends/remove?ids={spending_id}")
        response = self.session.delete(url)
        response.raise_for_status()
        return True

    def get_all_spendings(self) -> List[Dict[str, Any]]:
        """
        Получает все записи о расходах

        :return: Список расходов
        """
        url = urljoin(self.base_url, "/spends/all")
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()