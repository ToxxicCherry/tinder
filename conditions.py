from selenium.common import StaleElementReferenceException
from selenium.webdriver import Chrome
from sqlalchemy.sql.base import elements
from selenium.webdriver.common.keys import Keys
from config import Settings


class AttributeNotEqualTo:
    def __init__(self, locator: tuple[str, str], attribute, value):
        self.locator = locator
        self.attribute = attribute
        self.value = value

    def __call__(self, driver: Chrome):
        element = driver.find_element(*self.locator)
        attr = element.get_attribute(self.attribute)
        return attr != self.value


class ElementTextNotEqualTo:
    def __init__(self, locator: tuple[str, str], value):
        self.locator = locator
        self.value = value

    def __call__(self, driver: Chrome):
        return driver.find_element(*self.locator).text != self.value


class WaitForUserActionButton:
    def __init__(self, settings: Settings):
        self.settings = settings


    def __call__(self, driver: Chrome):
        locators = [
            self.settings.locators.improve_like.as_tuple,
            self.settings.locators.boost.as_tuple,
            self.settings.locators.photo.as_tuple,
            self.settings.locators.no_ladies.as_tuple
        ]

        try:
            for locator in locators:
                element = driver.find_elements(*locator)
                if element and element[0].is_displayed():
                    return element[0], locator
        except StaleElementReferenceException:
            return False


class WaitForPreference:
    def __init__(self, settings: Settings):
        self.settings = settings

    def __call__(self, driver: Chrome):
        preferences = [
            self.settings.locators.ltp.as_tuple,
            self.settings.locators.ltp_alter.as_tuple,
            self.settings.locators.lsp.as_tuple,
            self.settings.locators.for_fun.as_tuple,
            self.settings.locators.friends.as_tuple,
            self.settings.locators.nothing_serious.as_tuple
        ]


        try:
            for locator in preferences:
                element = driver.find_elements(*locator)
                if element and element[0].is_displayed():
                    return element[0], locator
        except StaleElementReferenceException:
            return False

class WaitingForExpandedBio:
    def __init__(self, settings: Settings):
        self.settings = settings

    def __call__(self, driver: Chrome):
        body = driver.find_element(*self.settings.locators.body.as_tuple)
        body.send_keys(Keys.ARROW_UP)
        return driver.find_element(*self.settings.locators.photo.as_tuple)


