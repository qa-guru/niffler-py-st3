import os
import uuid
from typing import Dict, Any, List
import requests
import pytest
from dotenv import load_dotenv
from faker import Faker
from selene import browser, be

from ..clients.categories_client import NifflerCategoriesClient
from ..clients.spending_client import NifflerSpendingClient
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


@pytest.fixture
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




@pytest.fixture
def api_get_all_users(envs: Envs, get_token_for_api_tests: str):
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
def categories_client(get_token_for_api_tests):
    """Фикстура для клиента категорий с готовым токеном"""
    return NifflerCategoriesClient(
        base_url="http://gateway.niffler.dc:8090/api",
        auth_token=get_token_for_api_tests  # Уже содержит "Bearer "
    )



@pytest.fixture
def spendings_client(get_token_for_api_tests):
    """Фикстура для клиента расходов с готовым токеном"""
    return NifflerSpendingClient(
        base_url="http://gateway.niffler.dc:8090/api",
        auth_token=get_token_for_api_tests  # Уже содержит "Bearer "
    )


@pytest.fixture
def api_get_current_user(envs: Envs, get_token_for_api_tests: str):
    """Фикстура для получения данных текущего пользователя с использованием токена из браузера"""

    def _get_current_user() -> Dict[str, Any]:
        """
        Получает данные текущего авторизованного пользователя
        :return: Словарь с данными пользователя
        """
        # Получаем токен из фикстуры
        token = get_token_for_api_tests

        # Формируем URL
        url = f"{envs.gateway_url}/users/current"

        try:
            # Отправляем запрос с CSRF-защитой (если требуется)
            response = requests.get(
                url,
                headers={
                    "Authorization": token,
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                timeout=10
            )

            # Обработка ошибок авторизации
            if response.status_code == 401:
                error_msg = f"""
                Authentication failed with token: {token[:50]}...
                URL: {url}
                Response: {response.text[:200]}
                """
                pytest.fail(error_msg)

            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            pytest.fail(f"Failed to get current user: {str(e)}\nURL: {url}")

    return _get_current_user


@pytest.fixture
def api_update_user(envs: Envs, get_token_for_api_tests: str):
    """Фикстура для обновления данных пользователя через API с использованием токена из браузера"""

    def _update_user(user_data: dict) -> dict:
        """
        Обновляет данные пользователя через API
        :param user_data: Словарь с данными для обновления (должен содержать как минимум id пользователя)
        :return: Обновленные данные пользователя
        """
        # Получаем токен из фикстуры
        auth_token = get_token_for_api_tests

        # Формируем URL
        url = f"{envs.gateway_url}/users/update"

        try:
            # Отправляем PATCH запрос (или POST, в зависимости от API)
            response = requests.post(  # Или requests.post, если API требует POST
                url,
                json=user_data,
                headers={
                    "Authorization": auth_token,
                    "Content-Type": "application/json"
                },
                timeout=10
            )

            # Обработка ошибок авторизации
            if response.status_code == 401:
                error_msg = f"""
                Authentication failed with token: {auth_token[:50]}...
                Request data: {user_data}
                Response: {response.text[:200]}
                """
                pytest.fail(error_msg)

            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            pytest.fail(f"Failed to update user: {str(e)}\nURL: {url}\nData: {user_data}")

    return _update_user


