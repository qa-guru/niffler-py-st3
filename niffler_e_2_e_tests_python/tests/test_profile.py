from time import sleep

from faker import Faker
from niffler_e_2_e_tests_python.pages.profile_page import profile_page
from niffler_e_2_e_tests_python.pages.register_page import registration_page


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















