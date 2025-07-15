import pytest
import requests
from selene import be
from ..pages.profile_page import profile_page


class TestCategories:

    def test_ui_add_category(self, create_category_via_ui):
        profile_page.successful_adding()

    def test_ui_empty_name_category(self, authenticated_user):
        profile_page.menu_button.should(be.clickable).click()
        profile_page.profile.should(be.clickable).click()
        profile_page.check_error_message_adding_empty_name_category()

    def test_get_categories_success(self, categories_client):
        """Тест успешного получения списка категорий"""
        # Вызываем тестируемый метод
        categories = categories_client.get_categories()

        # Проверяем результаты
        assert isinstance(categories, list), "Должен вернуться список"

        if categories:  # если есть данные
            assert "id" in categories[0], "Категория должна содержать id"
            assert "name" in categories[0], "Категория должна содержать name"
            assert "username" in categories[0], "Категория должна содержать username"

    def test_api_add_category(self, categories_client, generate_category_name):
        """Тест создания категории через API с использованием готового клиента"""
        # Создаем новую категорию
        category_name = generate_category_name

        try:
            category = categories_client.add_category(
                name=category_name,
                username="aslavret",
                archived=False
            )

            # Проверяем результаты
            assert category["id"] is not None, "Должен вернуться ID созданной категории"
            assert category["name"] == category_name, "Название категории должно соответствовать"
            assert category["username"] == "aslavret", "Имя пользователя должно соответствовать"
            assert category["archived"] is False, "Категория не должна быть архивирована"

        except requests.exceptions.HTTPError as e:
            pytest.fail(f"API request failed: {str(e)}")

    def test_api_category_name_update_after_creation(
            self,
            categories_client,  # Используем единый клиент вместо нескольких фикстур
            generate_category_name
    ):
        # 1. Создаем новую категорию
        original_name = f"ORIG_{generate_category_name[:15]}"
        category = categories_client.add_category(
            name=original_name,
            username="aslavret",
            archived=False
        )

        # Проверяем исходные данные
        assert category["name"] == original_name, "Исходное название должно соответствовать"
        assert not category["archived"], "Категория не должна быть архивирована изначально"

        # 2. Подготавливаем данные для обновления
        new_name = f"UPDATED_{generate_category_name[:10]}"
        update_payload = {
            "id": category["id"],
            "name": new_name,
            "username": "aslavret",
            "archived": False
        }

        # 3. Обновляем категорию
        updated_category = categories_client.update_category(update_payload)

        # Проверяем результат обновления
        assert updated_category["name"] == new_name, "Название должно обновиться"
        assert updated_category["id"] == category["id"], "ID категории не должен изменяться"
        assert not updated_category["archived"], "Статус архивации не должен измениться"

        # 4. Проверяем через получение всех категорий
        all_categories = categories_client.get_categories()
        found_category = next(
            (cat for cat in all_categories
             if cat["id"] == category["id"]),
            None
        )

        # Проверяем, что изменения сохранились
        assert found_category is not None, "Категория должна присутствовать в списке"
        assert found_category["name"] == new_name, "Новое название должно сохраняться"
        assert found_category["username"] == "aslavret", "Имя пользователя должно соответствовать"

    def test_api_get_categories_after_add_category(self, categories_client, generate_category_name):
        # 1. Создаем новую категорию
        category = categories_client.add_category(
            name=generate_category_name,
            username="aslavret",
            archived=False
        )

        # 2. Получаем список всех категорий
        categories = categories_client.get_categories()

        # 3. Проверяем, что созданная категория есть в списке
        assert any(
            c["id"] == category["id"] and
            c["name"] == generate_category_name
            for c in categories
        ), "Созданная категория должна присутствовать в списке"

    def test_api_archiving_after_add_category(self, categories_client, generate_category_name):
        # 1. Создаем тестовую категорию
        category_name = f"TEST_{generate_category_name}"
        category = categories_client.add_category(
            name=category_name,
            username="aslavret",
            archived=False
        )

        # 2. Проверяем начальные условия
        assert not category["archived"], "Категория должна создаваться неархивированной"
        assert category["name"] == category_name, "Название категории должно соответствовать"

        # 3. Подготавливаем данные для архивации
        update_data = {
            "id": category["id"],
            "name": category["name"],
            "username": category["username"],
            "archived": True  # Основное изменение
        }

        # 4. Выполняем архивацию
        updated = categories_client.update_category(update_data)

        # 5. Проверяем результат архивации
        assert updated["archived"], "Категория должна быть помечена как архивированная"
        assert updated["id"] == category["id"], "ID категории не должен изменяться"
        assert updated["name"] == category["name"], "Название категории не должно измениться"

        # 6. Проверяем через общий список
        all_categories = categories_client.get_categories()
        found = next(
            (c for c in all_categories
             if c["id"] == category["id"] and
             c["name"] == category_name),
            None
        )

        # 7. Финальные проверки
        assert found is not None, "Категория должна присутствовать в списке"
        assert found["archived"], "Статус архивации должен сохраняться в списке"
        assert found["username"] == "aslavret", "Имя пользователя должно соответствовать"
