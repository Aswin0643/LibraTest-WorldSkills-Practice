import os,pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from ui_tests.pages.library_page import LibraryPage
BASE=os.getenv('LIBRATEST_URL','http://127.0.0.1:8000')
@pytest.fixture
def page():
    options=Options(); options.add_argument('--headless=new'); options.add_argument('--no-sandbox'); options.add_argument('--disable-dev-shm-usage')
    driver=webdriver.Chrome(options=options); p=LibraryPage(driver).open(BASE); yield p; driver.quit()
def test_dashboard_displays_books(page): assert len(page.book_cards())>=1
def test_admin_login(page):
    page.login('admin@libratest.local','Admin@123'); assert 'Signed in' in page.status()
def test_invalid_login(page):
    page.login('wrong@example.com','badpassword'); assert 'Invalid email or password' in page.status()
def test_search_books(page):
    page.search('Clean Code'); assert 'Clean Code' in page.book_cards()[0].text
