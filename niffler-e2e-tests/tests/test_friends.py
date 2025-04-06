import pytest

from tests.base_test import BaseTest


@pytest.mark.ui
@pytest.mark.ui_friends
class TestFriends(BaseTest):

    def test_empty_friends_page_by_default(self, login_user):
        """ По дефолту открывается страница без друзей для нового юзера"""
        self.friends_page.open()
        self.friends_page.check_no_friends_on_page()
