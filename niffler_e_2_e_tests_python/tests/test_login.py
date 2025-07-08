from niffler_e_2_e_tests_python.pages.login_page import login_page
from niffler_e_2_e_tests_python.pages.profile_page import profile_page
from niffler_e_2_e_tests_python.pages.spending_page import spending_page


class TestLogin:

    def test_successful_login(self, authenticated_user):
        username, _ = authenticated_user
        spending_page.check_spending_page_titles()



    def test_failed_login(self, authenticated_user_with_wrong_data):
        username, _ = authenticated_user_with_wrong_data
        login_page.check_error_message()



    def test_successful_sign_out(self, authenticated_user):
        username, _ = authenticated_user
        profile_page.check_sign_out()






