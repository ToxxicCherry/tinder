import time
from selenium.common import StaleElementReferenceException
from selenium.webdriver import Chrome
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from config import Settings
from db import  SessionLocal, add_lady
from conditions import WaitForUserActionButton, WaitForPreference, ElementTextNotEqualTo, AttributeNotEqualTo
from typing import Optional


class UserActionHandler:
    def __init__(self, driver: Chrome, settings: Settings, session: SessionLocal):
        self.driver = driver
        self.settings = settings
        self.session = session
        self.current_lady = None

    def _send_key(self, key):
        body = self.driver.find_element(*self.settings.locators.body.as_tuple)
        body.send_keys(key)

    def like(self):
        self._send_key(Keys.ARROW_RIGHT)

    def skip(self):
        self._send_key(Keys.ARROW_LEFT)

    def expand_bio(self):
        self._send_key(Keys.ARROW_UP)

    @staticmethod
    def extract_url(style_str: str) -> str:
        return style_str[style_str.index('("') + 2: style_str.index('")')]

    def process_photo(self) -> bool:
        photo_locator = self.settings.locators.photo.as_tuple

        try:
            WebDriverWait(self.driver, 10).until(
                AttributeNotEqualTo(photo_locator, 'style', self.current_lady)
            )

            photo_element = self.driver.find_element(*photo_locator)
            self.current_lady = photo_element.get_attribute('style')
            photo_url = self.extract_url(self.current_lady)

            return True if add_lady(self.session, photo_url) else False

        except TimeoutException:
            return False


class LocationManager:
    def __init__(self, driver: Chrome, wait: WebDriverWait, settings: Settings, cities: list[str]):
        self.driver = driver
        self.wait = wait
        self.settings = settings
        self.city_gen = self._city_generator(cities)
        self.current_city = None

    @staticmethod
    def _city_generator(cities: list[str]):
        for city in cities:
            yield city

    def change_location(self):
        while True:
            city = next(self.city_gen)
            if self._try_city(city):
                break

    def set_default_location(self):
        self._next_city('Wrocław')

    def _try_city(self, city: str) -> bool:
        try:
            self._next_city(city)
            self._go_to_ltp_tab()
            return True
        except TimeoutException:
            return False

    def _go_to_ltp_tab(self):
        self.driver.get(self.settings.urls.explore.url)
        self.wait.until(
            EC.element_to_be_clickable(
                self.settings.locators.ltp_tab.as_tuple
            )
        ).click()

    def _next_city(self, city: str) -> None:
        self.driver.get(url=self.settings.urls.map.url)

        map_city_confirm_locator = self.settings.locators.map_city_confirm.as_tuple
        input_element_locator = self.settings.locators.map_input.as_tuple
        city_element_locator = self.settings.locators.map_city.map_city_locator(city)

        self.current_city = self.wait.until(EC.visibility_of_element_located(map_city_confirm_locator)).text

        input_element = self.wait.until(EC.element_to_be_clickable(input_element_locator))
        input_element.clear()
        input_element.send_keys(city)

        city_element = self.wait.until(EC.element_to_be_clickable(city_element_locator))
        city_element.click()

        self.wait.until(ElementTextNotEqualTo(map_city_confirm_locator, self.current_city))
        map_city_confirm_element = self.wait.until(EC.element_to_be_clickable(map_city_confirm_locator))
        self.current_city = map_city_confirm_element.text
        map_city_confirm_element.click()


class Tinder:
    def __init__(self, driver: Chrome, wait: WebDriverWait, settings: Settings, db_session: SessionLocal):
        self.driver = driver
        self.wait = wait
        self.settings = settings
        self.db_session = db_session
        self.location_manager = LocationManager(driver, wait, settings, settings.cities)
        self.user = UserActionHandler(driver, settings, db_session)

    def handle_ui_element(self, element: WebElement, locator: tuple[str, str]) -> Optional[str]:
        good_preferences = (
            self.settings.locators.ltp.as_tuple,
            self.settings.locators.ltp_alter.as_tuple,
            self.settings.locators.lsp.as_tuple
        )

        bad_preferences = (
            self.settings.locators.for_fun.as_tuple,
            self.settings.locators.friends.as_tuple,
            self.settings.locators.nothing_serious.as_tuple,
            self.settings.locators.boost.as_tuple
        )

        if locator in bad_preferences:
            self.user.skip()
            return 'skip'

        if locator in good_preferences:
            return  'continue'

        if locator == self.settings.locators.improve_like.as_tuple:
            element.click()
            return 'skip'

        if locator == self.settings.locators.no_ladies.as_tuple:
            self.location_manager.change_location()
            return 'changed'

        return 'poo poo poo'

    def run(self, new_city=True):
        bad_count = 0
        try:
            if new_city:
                self.location_manager.change_location()

            while True:
                if bad_count >= 5:
                    self.location_manager.change_location()
                    bad_count = 0

                try:
                    result: tuple[WebElement, tuple[str, str]] = self.wait.until(WaitForUserActionButton(self.settings))
                except TimeoutException:
                    self.location_manager.change_location()
                    continue
                else:
                    action = self.handle_ui_element(*result)
                    if action in ('skip', 'changed'):
                        continue


                    try:
                        self.user.expand_bio()
                        self.wait.until(EC.visibility_of_element_located(self.settings.locators.photo.as_tuple))
                        preference: tuple[WebElement, tuple[str, str]] = self.wait.until(WaitForPreference(self.settings))
                    except TimeoutException:
                        self.user.skip()
                    else:
                        action = self.handle_ui_element(*preference)
                        if action == 'skip':
                            bad_count += 1
                            continue
                        elif action == 'continue':
                            if self.user.process_photo():
                                bad_count = 0
                                self.user.like()
                            else:
                                print('Уже была')
                                self.user.skip()
                        else:
                            print(action)
                            time.sleep(10000)

        except StopIteration:
            self.location_manager.set_default_location()
            print('Успешно завершен')
        except StaleElementReferenceException:
            self.run(new_city=False)
        finally:
            self.db_session.close()

