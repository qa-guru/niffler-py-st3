import os
import uuid
from typing import Dict, Any, List
import requests
import pytest
from dotenv import load_dotenv
from faker import Faker
from selene import browser, be

from ..clients.category_client import NifflerCategoriesClient
from ..models.config import Envs
from ..pages.login_page import login_page
from ..pages.profile_page import profile_page


@pytest.fixture(scope="session")
def envs() -> Envs:
    load_dotenv()
    return Envs(
        frontend_url=os.getenv("FRONTEND_URL"),
        gateway_url=os.getenv("API_URL"),
        profile_url=os.getenv("PROFILE_URL"),
        test_username=os.getenv("USER_NAME"),
        test_password=os.getenv("PASSWORD"),
        registration_url=os.getenv("REGISTRATION_URL"),
        auth_url=os.getenv("AUTH_URL"),
        api_auth_url=os.getenv("API_AUTH_URL")
    )


@pytest.fixture()
def generate_test_user():
    fake = Faker()
    name = fake.user_name()
    password = fake.password()
    return name, password


@pytest.fixture()
def register_new_user(envs: Envs, generate_test_user):
    username, password = generate_test_user

    browser.open(envs.registration_url)

    login_page.username.should(be.blank).type(username)
    login_page.password.should(be.blank).type(password)
    login_page.submit_password.should(be.blank).type(password)

    login_page.submit_button.should(be.clickable).click()

    yield username, password


@pytest.fixture()
def register_double_user(envs: Envs, register_new_user):
    username, password = register_new_user

    browser.open(envs.registration_url)

    login_page.username.should(be.blank).type(username)
    login_page.password.should(be.blank).type(password)
    login_page.submit_password.should(be.blank).type(password)

    login_page.submit_button.should(be.clickable).click()

    yield username, password


@pytest.fixture
def setup_mismatch_password_test(envs: Envs, generate_test_user):
    username, password = generate_test_user
    wrong_password = password + "123"

    browser.open(envs.registration_url)

    login_page.username.should(be.blank).type(username)
    login_page.password.should(be.blank).type(password)
    login_page.submit_password.should(be.blank).type(wrong_password)

    login_page.submit_button.should(be.clickable).click()

    yield username, password


@pytest.fixture(scope="session")
def authenticated_user(envs: Envs):
    username, password = envs.test_username, envs.test_password

    browser.open(envs.auth_url)
    login_page.sign_in(username, password)

    yield username, password


@pytest.fixture
def authenticated_user_with_wrong_data(envs: Envs):
    username = envs.test_username
    password = '1234567890'

    browser.open(envs.auth_url)
    login_page.sign_in(username, password)

    yield username, password


@pytest.fixture
def profile_page_update_name(authenticated_user, envs):
    profile_page.menu_button.should(be.clickable).click()
    profile_page.profile.should(be.clickable).click()


@pytest.fixture
def generate_category_name():
    fake = Faker()
    return fake.word()


@pytest.fixture
def create_category_via_ui(authenticated_user, envs, generate_category_name):
    profile_page.menu_button.should(be.clickable).click()
    profile_page.profile.should(be.clickable).click()
    profile_page.check_adding_category(generate_category_name)


@pytest.fixture
def api_create_spending(envs):
    def _create_spending(
            category: str,
            amount: float,
            description: str = "Test spending",
            currency: str = "USD",
            spend_date: str = "2023-01-01",
            username: str = "aslavret",
    ) -> Dict[str, Any]:
        API_URL = os.getenv("API_URL")
        TOKEN = os.getenv("TOKEN")

        if not all([API_URL, TOKEN]):
            pytest.fail("API_URL or TOKEN environment variables are not set")

        url = f"{API_URL}/spends/add"
        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }

        spending_id = str(uuid.uuid4())
        category_id = str(uuid.uuid4())

        data = {
            "id": spending_id,
            "spendDate": spend_date,
            "category": {
                "id": category_id,
                "name": category,
                "username": username,
                "archived": False
            },
            "currency": currency,
            "amount": amount,
            "description": description,
            "username": username
        }

        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        spending_data = response.json()

        return spending_data

    return _create_spending


@pytest.fixture
def api_delete_spending(envs):
    def _delete_spending(spending_id: str) -> bool:
        API_URL = os.getenv("API_URL")
        TOKEN = os.getenv("TOKEN")

        if not all([API_URL, TOKEN]):
            pytest.fail("API_URL or TOKEN environment variables not set")

        url = f"{API_URL}/spends/remove?ids={spending_id}"
        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/json"
        }

        response = requests.delete(url, headers=headers)
        response.raise_for_status()
        return True

    return _delete_spending


@pytest.fixture
def api_create_category(envs):
    """Фикстура для создания категории через API."""

    def _create_category(
            name: str,
            username: str = "aslavret",
            archived: bool = False,
    ) -> Dict[str, Any]:
        """
        Создает новую категорию через API

        :param name: Название категории
        :param username: Имя пользователя (по умолчанию "aslavret")
        :param archived: Архивировать ли категорию (по умолчанию False)
        :return: Ответ API в виде словаря
        """

        API_URL = os.getenv("API_URL")
        TOKEN = os.getenv("TOKEN")

        if not all([API_URL, TOKEN]):
            pytest.fail("API_URL or TOKEN environment variables are not set")

        url = f"{API_URL}/categories/add"
        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }

        category_id = str(uuid.uuid4())

        data = {
            "id": category_id,
            "name": name,
            "username": username,
            "archived": archived
        }

        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        category_data = response.json()

        return category_data

    return _create_category


@pytest.fixture
def api_get_categories(envs):
    def _get_categories():
        API_URL = os.getenv("API_URL")
        TOKEN = os.getenv("TOKEN")

        response = requests.get(
            f"{API_URL}/categories/all",
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json"
            }
        )
        response.raise_for_status()
        return response.json()

    return _get_categories


@pytest.fixture
def api_update_category(envs):
    def _update_category(category_data: dict):
        API_URL = os.getenv("API_URL")
        TOKEN = os.getenv("TOKEN")

        response = requests.patch(
            f"{API_URL}/categories/update",
            json=category_data,
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json"
            }
        )
        response.raise_for_status()
        return response.json()

    return _update_category


@pytest.fixture
def api_update_user(envs):
    """Фикстура для обновления данных пользователя через API с авторизацией."""

    def _update_user(user_data: dict):
        API_URL = os.getenv("API_URL")  # Например, "https://api.example.com"
        TOKEN = os.getenv("TOKEN")  # Токен авторизации

        response = requests.post(
            f"{API_URL}/users/update",
            json=user_data,
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json"
            }
        )
        response.raise_for_status()
        return response.json()

    return _update_user


@pytest.fixture
def api_get_all_users(envs):
    def _get_all_users(page: int = 0, search_query: str = "", sort: str = "username,ASC") -> List[Dict]:
        # Получаем настройки из переменных окружения
        API_URL = os.getenv("API_URL", "http://gateway.niffler.dc:8090")  # Значение по умолчанию
        TOKEN = os.getenv("TOKEN")  # Токен авторизации (обязательный)

        # Формируем URL и параметры
        url = f"{API_URL}/v2/users/all"
        params = {
            "page": page,
            "searchQuery": search_query,
            "sort": sort
        }

        # Отправляем GET-запрос с авторизацией
        response = requests.get(
            url,
            params=params,
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json"
            }
        )

        # Проверяем статус код
        if response.status_code != 200:
            raise ValueError(f"Ожидался статус код 200, получен {response.status_code}")

        # Парсим JSON ответ и возвращаем только content (список пользователей)
        response_data = response.json()
        return response_data.get("content", []) or response_data

    return _get_all_users


@pytest.fixture
def api_get_current_user(envs):
    def _get_current_user() -> Dict:
        """
        Получает данные текущего авторизованного пользователя
        :return: Словарь с данными пользователя
        """
        # Получаем настройки из переменных окружения
        API_URL = os.getenv("API_URL", "http://gateway.niffler.dc:8090")  # Значение по умолчанию
        TOKEN = os.getenv("TOKEN")  # Токен авторизации (обязательный)

        # Формируем URL
        url = f"{API_URL}/users/current"

        # Отправляем GET-запрос с авторизацией
        response = requests.get(
            url,
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json"
            }
        )

        # Проверяем статус код
        response.raise_for_status()  # Вызовет исключение для 4xx/5xx статусов

        # Возвращаем данные пользователя
        return response.json()

    return _get_current_user


@pytest.fixture
def get_token_for_api_tests(envs: Envs, authenticated_user):
    # 2. Добавляем задержку для завершения авторизации
    import time
    time.sleep(2)  # Можно заменить на явное ожидание элемента

    # 3. Диагностика - выводим все куки и localStorage
    print("\n=== Cookies ===")
    for cookie in browser.driver.get_cookies():
        print(f"{cookie['name']}: {cookie['value'][:50]}...")

    print("\n=== LocalStorage ===")
    items = browser.driver.execute_script(
        "return Object.keys(window.localStorage).map(key => "
        "`${key}: ${window.localStorage.getItem(key)}`);"
    )
    for item in items:
        print(item[:100] + "..." if len(item) > 100 else item)

    # 4. Поиск токена в разных местах
    token = None

    # Пробуем получить из кук
    for cookie in browser.driver.get_cookies():
        if any(name in cookie['name'].lower() for name in ['jwt', 'token', 'auth', 'access']):
            token = cookie['value']
            break

    # Если не нашли в куках, пробуем localStorage
    if not token:
        token = browser.driver.execute_script(
            "return window.localStorage.getItem('id_token') || "
            "window.localStorage.getItem('authToken') || "
            "window.localStorage.getItem('accessToken');"
        )

    if not token:
        # Делаем скриншот для диагностики
        browser.driver.save_screenshot("auth_failed.png")
        pytest.fail("Token not found after authentication. Check auth_failed.png and console output")

    return f"Bearer {token}"


def test_get_token_fixture(get_token_for_api_tests):
    """
    Тест проверяет, что фикстура authenticated_user_1:
    1. Успешно проходит авторизацию
    2. Возвращает валидный токен в формате 'Bearer <token>'
    3. Токен не пустой и соответствует ожидаемому формату
    """
    # Проверяем, что получили токен
    assert get_token_for_api_tests is not None, "Фикстура не вернула токен"

    # Проверяем формат токена
    assert get_token_for_api_tests.startswith("Bearer "), (
        f"Токен должен начинаться с 'Bearer ', получено: {get_token_for_api_tests[:20]}..."
    )

    token_value = get_token_for_api_tests.split()[1]

    # Проверяем длину токена
    assert len(token_value) > 30, f"Токен слишком короткий: {len(token_value)} символов"

    # Проверяем структуру JWT (если используется JWT)
    parts = token_value.split('.')
    assert len(parts) == 3, (
        f"JWT токен должен содержать 3 части, разделенные точками. Получено: {len(parts)} parts"
    )

    print(f"\nУспешно получен токен: {get_token_for_api_tests[:50]}...")


@pytest.fixture
def api_get_all_users_with_token(envs: Envs, get_token_for_api_tests: str):
    """
    Фикстура для получения списка пользователей через API
    с автоматической подстановкой токена авторизации
    """

    def _get_all_users_with_token(
            page: int = 0,
            search_query: str = "",
            sort: str = "username,ASC"
    ) -> List[Dict]:
        API_URL = envs.gateway_url  # Используем URL из настроек

        params = {
            "page": page,
            "searchQuery": search_query,
            "sort": sort
        }

        headers = {
            "Authorization": get_token_for_api_tests,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        try:
            response = requests.get(
                f"{API_URL}/v2/users/all",
                params=params,
                headers=headers,
                timeout=10
            )

            # Детальная обработка ошибок
            if response.status_code == 401:
                error_msg = f"Auth failed with token: {get_token_for_api_tests[:50]}...\n"
                error_msg += f"Response: {response.text[:200]}"
                pytest.fail(error_msg)

            response.raise_for_status()

            # Обработка разных форматов ответа
            response_data = response.json()
            if isinstance(response_data, list):
                return response_data
            return response_data.get("content", [])

        except requests.exceptions.RequestException as e:
            pytest.fail(f"API request failed: {str(e)}")

    return _get_all_users_with_token


@pytest.fixture
def api_create_category_with_fixture_get_token(envs: Envs, get_token_for_api_tests: str):
    """
    Фикстура для создания категории через API
    с автоматической подстановкой токена авторизации
    """

    def _create_category(
            name: str,
            username: str = "aslavret",
            archived: bool = False,
    ) -> Dict[str, Any]:
        """
        Создает новую категорию через API

        :param name: Название категории
        :param username: Имя пользователя (по умолчанию "aslavret")
        :param archived: Архивировать ли категорию (по умолчанию False)
        :return: Ответ API в виде словаря
        """
        API_URL = envs.gateway_url  # Используем URL из настроек
        url = f"{API_URL}/categories/add"

        headers = {
            "Authorization": get_token_for_api_tests,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        category_id = str(uuid.uuid4())
        data = {
            "id": category_id,
            "name": name,
            "username": username,
            "archived": archived
        }

        response = requests.post(
            url,
            json=data,
            headers=headers,
            timeout=10
        )

        response.raise_for_status()
        # Проверка формата ответа

        category_data = response.json()
        if not isinstance(category_data, dict):
            pytest.fail(f"Unexpected response format: {category_data}")

        return category_data

    return _create_category


@pytest.fixture
def categories_client(get_token_for_api_tests):
    """Фикстура для клиента категорий с готовым токеном"""
    return NifflerCategoriesClient(
        base_url="http://gateway.niffler.dc:8090/api",
        auth_token=get_token_for_api_tests  # Уже содержит "Bearer "
    )