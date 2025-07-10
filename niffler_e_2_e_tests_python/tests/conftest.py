import os
import uuid
from typing import Dict, Any
from urllib.parse import urljoin, urlparse, parse_qs

import requests
import pytest
from dotenv import load_dotenv
from faker import Faker
from requests import HTTPError
from selene import browser, be, have

from niffler_e_2_e_tests_python.models.config import Envs
from niffler_e_2_e_tests_python.pages.login_page import login_page
from niffler_e_2_e_tests_python.pages.profile_page import profile_page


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

    if envs.registration_url:
        browser.open(envs.registration_url)

        login_page.username.should(be.blank).type(username)
        login_page.password.should(be.blank).type(password)
        login_page.submit_password.should(be.blank).type(password)

        login_page.submit_button.should(be.clickable).click()

        yield username, password


@pytest.fixture()
def register_double_user(envs: Envs, register_new_user):
    username, password = register_new_user

    if envs.registration_url:
        browser.open(envs.registration_url)

        login_page.username.should(be.blank).type(username)
        login_page.password.should(be.blank).type(password)
        login_page.submit_password.should(be.blank).type(password)

        login_page.submit_button.should(be.clickable).click()

        yield username, password
    else:
        pytest.skip("Registration URL not configured")


@pytest.fixture
def setup_mismatch_password_test(envs: Envs, generate_test_user):
    username, password = generate_test_user
    wrong_password = password + "123"

    if envs.registration_url:
        browser.open(envs.registration_url)

    login_page.username.should(be.blank).type(username)
    login_page.password.should(be.blank).type(password)
    login_page.submit_password.should(be.blank).type(wrong_password)

    login_page.submit_button.should(be.clickable).click()

    yield username, password


@pytest.fixture(scope="session")
def authenticated_user(envs: Envs):
    username, password = envs.test_username, envs.test_password

    if not envs.auth_url:
        pytest.skip("Auth URL not configured")

    browser.open(envs.auth_url)
    login_page.sign_in(username, password)

    auth_code = browser.driver.current_url.split("code=")[1].split("&")[0]

    response = requests.post(
        f"{envs.api_auth_url}/oauth2/token",
        data={
            "grant_type": "authorization_code",
            "code": auth_code,
            "redirect_uri": "http://frontend.niffler.dc/authorized",
            "client_id": "client"
        }
    )

    return response.json()["access_token"]




@pytest.fixture
def authenticated_user_with_wrong_data(envs: Envs):
    username = envs.test_username
    password = '1234567890'

    if envs.auth_url:
        browser.open(envs.auth_url)
    else:
        pytest.skip("Auth URL not configured")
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

        try:
            response = requests.post(url, json=data, headers=headers)
            response.raise_for_status()
            spending_data = response.json()

            return spending_data

        except HTTPError as e:
            pytest.fail(f"Failed to create spending: {str(e)}")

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

        try:
            response = requests.delete(url, headers=headers)
            response.raise_for_status()
            return True
        except HTTPError as e:
            pytest.fail(f"Failed to delete spending {spending_id}: {str(e)}")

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

        try:
            response = requests.post(url, json=data, headers=headers)
            response.raise_for_status()
            category_data = response.json()

            return category_data


        except Exception as e:

            pytest.fail(f"Unexpected error when creating category: {str(e)}")

    return _create_category


@pytest.fixture
def api_get_categories(envs):
    """Фикстура для получения списка категорий."""

    def _get_categories():
        API_URL = os.getenv("API_URL")
        TOKEN = os.getenv("TOKEN")

        try:
            response = requests.get(
                f"{API_URL}/categories/all",
                headers={
                    "Authorization": f"Bearer {TOKEN}",
                    "Content-Type": "application/json"
                }
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            pytest.fail(f"Failed to get categories: {str(e)}")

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
        response.raise_for_status()  # Бросит исключение при статусе 4xx/5xx
        return response.json()

    return _update_user


@pytest.fixture(scope="session")
def authenticated_user_1(envs: Envs):
    # 1. Инициируем авторизационный запрос
    auth_url = urljoin(envs.API_AUTH_URL, "/oauth2/authorize")
    params = {
        "response_type": "code",
        "client_id": "client",
        "redirect_uri": "http://frontend.niffler.dc/authorized",
        "scope": "openid",
        "code_challenge": "sM2J3R_YRDfyYvdrdSZbovV6uLtY2K0IJocDtohJlWo",  # Должен соответствовать code_verifier
        "code_challenge_method": "S256"
    }

    # 2. Выполняем вход через UI (если требуется)
    username, password = envs.test_username, envs.test_password

    if not envs.auth_url:
        pytest.skip("Auth URL not configured")

    browser.open(envs.auth_url)
    login_page.sign_in(username, password)

    # 3. Получаем authorization code из URL редиректа
    browser.should(have.url_containing("code="))
    current_url = browser.driver.current_url
    parsed = urlparse(current_url)
    code = parse_qs(parsed.query)['code'][0]

    # 4. Обмениваем code на access token
    token_url = urljoin(envs.auth_url, "/oauth2/token")
    token_data = {
        "grant_type": "authorization_code",
        "client_id": "client",
        "redirect_uri": "http://frontend.niffler.dc/authorized",
        "code": code,
        "code_verifier": "sM2J3R_YRDfyYvdrdSZbovV6uLtY2K0IJocDtohJlWo"
    }

    response = requests.post(
        token_url,
        data=token_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    response.raise_for_status()

    token_response = response.json()
    return token_response["access_token"]


@pytest.fixture(scope="session")
def authenticated_user_api(envs: Envs):
    """Получает токены через OAuth2 password flow"""
    if not envs.api_auth_url:
        pytest.skip("API auth URL not configured")

    # URL для получения токенов (полный путь)
    token_url = f"{envs.api_auth_url}/oauth2/token"

    # Данные для аутентификации
    auth_data = {
        "client_id": "client",
        "client_secret": "secret",  # если требуется
        "username": envs.test_username,
        "password": envs.test_password,
        "grant_type": "password",
        "scope": "openid"
    }

    try:
        # Отправляем запрос с явным указанием accept header
        response = requests.post(
            token_url,
            data=auth_data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json"  # явно запрашиваем JSON
            },
            allow_redirects=False  # предотвращаем перенаправления
        )

        # Дебаг-вывод
        print(f"Request URL: {token_url}")
        print(f"Status code: {response.status_code}")
        print(f"Response headers: {response.headers}")
        print(f"Response content (first 200 chars): {response.text[:200]}")

        response.raise_for_status()

        # Проверяем, что ответ действительно JSON
        if "application/json" not in response.headers.get("Content-Type", ""):
            pytest.fail(f"Expected JSON response, got: {response.headers.get('Content-Type')}")

        token_data = response.json()

        if not token_data.get("access_token"):
            pytest.fail("No access token in response")

        return {
            "access_token": token_data["access_token"],
            "id_token": token_data.get("id_token", "")
        }

    except requests.exceptions.RequestException as e:
        pytest.fail(f"Authentication failed: {str(e)}")

