from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
class LibraryPage:
    EMAIL=(By.ID,'email'); PASSWORD=(By.ID,'password'); LOGIN=(By.XPATH,"//button[normalize-space()='Sign in']"); STATUS=(By.ID,'status'); BOOKS=(By.ID,'books'); SEARCH=(By.ID,'q')
    def __init__(self,driver): self.driver=driver; self.wait=WebDriverWait(driver,10)
    def open(self,base_url): self.driver.get(base_url); return self
    def login(self,email,password):
        self.wait.until(EC.visibility_of_element_located(self.EMAIL)).clear(); self.driver.find_element(*self.EMAIL).send_keys(email)
        self.driver.find_element(*self.PASSWORD).clear(); self.driver.find_element(*self.PASSWORD).send_keys(password); self.driver.find_element(*self.LOGIN).click()
    def status(self): return self.wait.until(EC.visibility_of_element_located(self.STATUS)).text
    def book_cards(self): return self.wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR,'.book')))
    def search(self,value): e=self.driver.find_element(*self.SEARCH); e.clear(); e.send_keys(value)
