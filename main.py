from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from db import SessionLocal
from config import settings
from tinder import Tinder


options = Options()
options.binary_location = settings.selenium.binary_location
options.add_argument(settings.selenium.arg_user_data_dir)
options.add_argument(settings.selenium.arg_profile_dir)

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(options=options, service=service)
wait = WebDriverWait(driver, 10)
session = SessionLocal()

tinder = Tinder(driver, wait, settings, session)
tinder.run()

















