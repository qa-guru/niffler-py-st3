from time import sleep

import pytest
import requests
from faker import Faker
from fastapi_pagination import response
from pycparser.ply.yacc import token
from requests import HTTPError

from niffler_e_2_e_tests_python.pages.profile_page import profile_page


class TestProfile:

    def test_successful_filling_form_via_ui(self, profile_page_update_name, envs):
        fake = Faker()
        profile_page.check_filling_form(fake.name())




    def test_get_current_user_via_api(self, api_get_current_user):
        """Тест получения данных текущего пользователя"""
        # Получаем данные пользователя
        user_data = api_get_current_user()

        # Проверяем тип данных полей
        assert isinstance(user_data["id"], str)
        assert isinstance(user_data["username"], str)
        assert isinstance(user_data["fullname"], str)
        assert isinstance(user_data["currency"], str)




    def test_update_user_fullname_via_api(self, api_update_user):
        """Тест обновления fullname пользователя."""

        # Данные для обновления
        user_id = "4c91b5a8-7da8-494b-a178-736a74c99fa5"
        new_fullname = "Updated Name"

        updated_user = api_update_user({
            "id": user_id,
            "fullname": new_fullname
        })

        # Проверки
        assert updated_user["id"] == user_id
        assert updated_user["fullname"] == new_fullname
        assert updated_user["username"] == "aslavret"  # Проверка неизменного поля


    def test_successful_sign_out_via_ui(self, authenticated_user):
        username, _ = authenticated_user
        profile_page.check_sign_out()




    def test_add_friend_invitation_send_via_ui(self, register_new_user, authenticated_user):
        username, _ = authenticated_user
        profile_page.check_add_friends_invitation_send()
        sleep(5)





    def test_get_all_users(self, api_get_all_users):
        users_data = api_get_all_users(page=0)

        # Проверяем, что ответ является списком
        assert isinstance(users_data, list)

        # Проверяем, что список не пустой
        assert len(users_data) > 0

        # Проверяем структуру первого пользователя
        first_user = users_data[0]
        assert "id" in first_user
        assert "username" in first_user
        assert "currency" in first_user

        # Проверяем, что у некоторых пользователей есть friendshipStatus
        users_with_friendship = [user for user in users_data if "friendshipStatus" in user]
        assert len(users_with_friendship) > 0



    # def test_search_user_by_username(self, register_new_user, api_client):
    #     # Получаем данные зарегистрированного пользователя
    #     username, _ = register_new_user
    #
    #     # Тестируем поиск по имени пользователя
    #     search_results = api_client.get_all_users(search_query=username)
    #
    #     # Проверяем что получили список
    #     assert isinstance(search_results, list)
    #
    #     # Проверяем что поиск вернул результаты
    #     assert len(search_results) > 0
    #
    #     # Проверяем что в результатах есть искомый пользователь
    #     assert any(username.lower() in user["username"].lower() for user in search_results)
    #     assert any(user["username"] == username for user in search_results)

    # def test_search_user_by_username_1(self, api_client, register_new_user):
    #     username, _ = register_new_user
    #
    #     try:
    #         # Логирование перед запросом
    #         print(f"Searching for user: {username}")
    #         print(f"Auth header: {api_client.session.headers.get('Authorization')[:15]}...")
    #
    #         search_results = api_client.get_all_users(search_query=username)
    #
    #         # Диагностика ответа
    #         print(f"Found {len(search_results)} users")
    #         print(f"First user: {search_results[0]['username'] if search_results else 'None'}")
    #
    #         assert isinstance(search_results, list)
    #         assert len(search_results) > 0
    #         assert any(u["username"].lower() == username.lower() for u in search_results)
    #
    #     except HTTPError as e:
    #         error_msg = f"""
    #         API Request Failed!
    #         URL: {e.response.url}
    #         Status: {e.response.status_code}
    #         Response: {e.response.text}
    #         Request Headers: {dict(e.request.headers)}
    #         """
    #         print(error_msg)
    #         pytest.fail(error_msg)

    def test_api_endpoint(self, authenticated_user_api):
        print(response)

    def test_example(self, envs, authenticated_user_api):
        access_token = authenticated_user_api["access_token"]
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        # Пример API-запроса
        response = requests.get(
            f"{envs.gateway_url}/profile",
            headers=headers
        )
        assert response.status_code == 200

