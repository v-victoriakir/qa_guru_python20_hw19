import os

import allure_commons
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from dotenv import load_dotenv
from selene import browser, support

from utils import attach


@pytest.fixture(scope='function', autouse=True)
def load_env():
    load_dotenv()
    if not os.getenv("BROWSERSTACK_USERNAME") or not os.getenv("BROWSERSTACK_ACCESS_KEY"):
        raise ValueError("BrowserStack credentials not found in .env file")


@pytest.fixture(scope='function', autouse=True)
def mobile_management():
    options = UiAutomator2Options().load_capabilities({
        "platformName": "android",
        "platformVersion": os.getenv("ANDROID_PLATFORM_VERSION"),
        "deviceName": os.getenv("ANDROID_DEVICE_NAME"),
        "app": os.getenv("APP_ANDROID"),
        'bstack:options': {
            "projectName": "Browserstack Android Tests",
            "buildName": "Browserstack-build-1",
            "sessionName": "Search Test",
            "userName": os.getenv("BROWSERSTACK_USERNAME"),
            "accessKey": os.getenv("BROWSERSTACK_ACCESS_KEY")
        }
    })

    browser.config.driver = webdriver.Remote(
        os.getenv("BROWSERSTACK_URL"),
        options=options
    )

    browser.config.timeout = float(os.getenv('timeout', '10.0'))
    browser.config._wait_decorator = support._logging.wait_with(
        context=allure_commons._allure.StepContext
    )

    yield

    session_id = browser.driver.session_id  # Получаем ID сессии

    attach.add_screenshot(browser)
    attach.add_xml(browser)
    attach.add_video(session_id, login=os.getenv("BROWSERSTACK_USERNAME"),
                     access_key=os.getenv("BROWSERSTACK_ACCESS_KEY"))

    browser.quit()
