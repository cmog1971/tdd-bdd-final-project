######################################################################
# Copyright 2016, 2021 John J. Rofrano. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
######################################################################

# pylint: disable=function-redefined, missing-function-docstring
# flake8: noqa
"""
Web Steps

Steps file for web interactions with Selenium

For information on Waiting until elements are present in the HTML see:
    https://selenium-python.readthedocs.io/waits.html
"""
######################################################################
# Web UI Steps
######################################################################

from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions


######################################################################
# VISIT HOME PAGE
######################################################################
@when('I visit the "Home Page"')
def step_impl(context):
    context.driver.get(context.base_url)


######################################################################
# SET FIELD VALUE
######################################################################
@when('I set the "{field}" to "{value}"')
def step_impl(context, field, value):
    field_id = field.lower()
    element = context.driver.find_element(By.ID, field_id)
    element.clear()
    element.send_keys(value)


######################################################################
# CHANGE FIELD VALUE (UPDATE)
######################################################################
@when('I change "{field}" to "{value}"')
def step_impl(context, field, value):
    field_id = field.lower()
    element = context.driver.find_element(By.ID, field_id)
    element.clear()
    element.send_keys(value)


######################################################################
# SELECT DROPDOWN
######################################################################
@when('I select "{value}" in the "{field}" dropdown')
def step_impl(context, value, field):
    field_id = field.lower()
    dropdown = Select(context.driver.find_element(By.ID, field_id))
    dropdown.select_by_visible_text(value)


######################################################################
# CLICK BUTTON
######################################################################
@when('I press the "{button}" button')
def step_impl(context, button):
    button_id = button.lower() + '-btn'
    context.driver.find_element(By.ID, button_id).click()


######################################################################
# COPY FIELD
######################################################################
@when('I copy the "{field}" field')
def step_impl(context, field):
    field_id = field.lower()
    context.clipboard = context.driver.find_element(By.ID, field_id).get_attribute("value")


######################################################################
# PASTE FIELD
######################################################################
@when('I paste the "{field}" field')
def step_impl(context, field):
    field_id = field.lower()
    element = context.driver.find_element(By.ID, field_id)
    element.clear()
    element.send_keys(context.clipboard)


######################################################################
# VERIFY TITLE
######################################################################
@then('I should see "{text}" in the title')
def step_impl(context, text):
    assert text in context.driver.title


######################################################################
# VERIFY TEXT NOT PRESENT
######################################################################
@then('I should not see "{text}"')
def step_impl(context, text):
    assert text not in context.driver.page_source


######################################################################
# VERIFY FIELD VALUE
######################################################################
@then('I should see "{value}" in the "{field}" field')
def step_impl(context, value, field):
    field_id = field.lower()
    element = context.driver.find_element(By.ID, field_id)
    assert element.get_attribute("value") == value


######################################################################
# VERIFY DROPDOWN VALUE
######################################################################
@then('I should see "{value}" in the "{field}" dropdown')
def step_impl(context, value, field):
    field_id = field.lower()
    dropdown = Select(context.driver.find_element(By.ID, field_id))
    selected = dropdown.first_selected_option.text
    assert selected == value


######################################################################
# VERIFY RESULTS CONTAIN TEXT
######################################################################
@then('I should see "{name}" in the results')
def step_impl(context, name):
    found = WebDriverWait(context.driver, context.wait_seconds).until(
        expected_conditions.text_to_be_present_in_element(
            (By.ID, "search_results"),
            name
        )
    )
    assert found


######################################################################
# VERIFY RESULTS NOT CONTAIN TEXT
######################################################################
@then('I should not see "{name}" in the results')
def step_impl(context, name):
    element = context.driver.find_element(By.ID, "search_results")
    assert name not in element.text


######################################################################
# VERIFY FLASH MESSAGE
######################################################################
@then('I should see the message "{message}"')
def step_impl(context, message):
    found = WebDriverWait(context.driver, context.wait_seconds).until(
        expected_conditions.text_to_be_present_in_element(
            (By.ID, "flash_message"),
            message
        )
    )
    assert found