######################################################################
# Copyright 2016, 2023 John J. Rofrano. All Rights Reserved.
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
"""
Product API Service Test Suite

Test cases can be run with the following:
  nosetests -v --with-spec --spec-color
  coverage report -m
  codecov --token=$CODECOV_TOKEN

  While debugging just these tests it's convenient to use this:
    nosetests --stop tests/test_service.py:TestProductService
"""
######################################################################
# Product Service tests
######################################################################

######################################################################
# Product API Service Test Suite
######################################################################

import os
import logging
from decimal import Decimal
from unittest import TestCase
from urllib.parse import quote_plus

from service import app
from service.common import status
from service.models import db, init_db, Product, Category
from tests.factories import ProductFactory

BASE_URL = "/products"

DATABASE_URI = os.getenv(
    "DATABASE_URI",
    "postgresql://postgres:postgres@localhost:5432/postgres"
)


class TestProductRoutes(TestCase):
    """Product Service tests"""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        init_db(app)

    @classmethod
    def tearDownClass(cls):
        db.session.close()

    def setUp(self):
        self.client = app.test_client()
        db.session.query(Product).delete()
        db.session.commit()

    def tearDown(self):
        db.session.remove()

    # ----------------------------------------------------------
    # Utility
    # ----------------------------------------------------------
    def _create_products(self, count: int = 1):
        products = []
        for _ in range(count):
            test_product = ProductFactory()
            response = self.client.post(BASE_URL, json=test_product.serialize())
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)

            new_product = response.get_json()
            test_product.id = new_product["id"]
            products.append(test_product)

        return products

    def get_product_count(self):
        response = self.client.get(BASE_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return len(response.get_json())

    # ----------------------------------------------------------
    # Basic endpoints
    # ----------------------------------------------------------
    def test_index(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(b"Product Catalog Administration", response.data)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.get_json()["message"], "OK")

    # ----------------------------------------------------------
    # CREATE
    # ----------------------------------------------------------
    def test_create_product(self):
        test_product = ProductFactory()

        response = self.client.post(BASE_URL, json=test_product.serialize())
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        data = response.get_json()
        self.assertEqual(data["name"], test_product.name)
        self.assertEqual(data["description"], test_product.description)
        self.assertEqual(Decimal(data["price"]), test_product.price)
        self.assertEqual(data["available"], test_product.available)
        self.assertEqual(data["category"], test_product.category.name)

    def test_create_no_name(self):
        product = self._create_products(1)[0]
        payload = product.serialize()
        del payload["name"]

        response = self.client.post(BASE_URL, json=payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_no_content_type(self):
        response = self.client.post(BASE_URL, data="bad data")
        self.assertEqual(response.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    def test_create_wrong_content_type(self):
        response = self.client.post(BASE_URL, data={}, content_type="plain/text")
        self.assertEqual(response.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    # ----------------------------------------------------------
    # LIST ALL
    # ----------------------------------------------------------
    def test_list_all(self):
        self._create_products(5)

        response = self.client.get(BASE_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.get_json()), 5)

    # ----------------------------------------------------------
    # LIST BY NAME
    # ----------------------------------------------------------
    def test_list_by_name(self):
        products = self._create_products(5)
        name = products[0].name

        count = len([p for p in products if p.name == name])

        response = self.client.get(BASE_URL, query_string=f"name={quote_plus(name)}")
        data = response.get_json()

        self.assertEqual(len(data), count)
        for item in data:
            self.assertEqual(item["name"], name)

    # ----------------------------------------------------------
    # LIST BY CATEGORY
    # ----------------------------------------------------------
    def test_list_by_category(self):
        products = self._create_products(10)
        category = products[0].category

        count = len([p for p in products if p.category == category])

        response = self.client.get(BASE_URL, query_string=f"category={category.name}")
        data = response.get_json()

        self.assertEqual(len(data), count)
        for item in data:
            self.assertEqual(item["category"], category.name)

    # ----------------------------------------------------------
    # LIST BY AVAILABILITY
    # ----------------------------------------------------------
    def test_list_by_availability(self):
        products = self._create_products(10)
        available = [p for p in products if p.available is True]

        response = self.client.get(BASE_URL, query_string="available=true")
        data = response.get_json()

        self.assertEqual(len(data), len(available))
        for item in data:
            self.assertTrue(item["available"])

    # ----------------------------------------------------------
    # READ
    # ----------------------------------------------------------
    def test_read_product(self):
        product = self._create_products(1)[0]

        response = self.client.get(f"{BASE_URL}/{product.id}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.get_json()
        self.assertEqual(data["id"], product.id)

    def test_read_not_found(self):
        response = self.client.get(f"{BASE_URL}/99999")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ----------------------------------------------------------
    # UPDATE
    # ----------------------------------------------------------
    def test_update_product(self):
        product = self._create_products(1)[0]

        payload = product.serialize()
        payload["description"] = "updated"

        response = self.client.put(f"{BASE_URL}/{product.id}", json=payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.get_json()
        self.assertEqual(data["description"], "updated")

    def test_update_not_found(self):
        response = self.client.put(f"{BASE_URL}/99999", json={})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_invalid_json(self):
        product = self._create_products(1)[0]

        response = self.client.put(
            f"{BASE_URL}/{product.id}",
            data="not-json",
            content_type="application/json",
        )

        self.assertIn(response.status_code, [400, 415])

    # ----------------------------------------------------------
    # DELETE
    # ----------------------------------------------------------
    def test_delete_product(self):
        product = self._create_products(1)[0]

        response = self.client.delete(f"{BASE_URL}/{product.id}")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        response = self.client.get(f"{BASE_URL}/{product.id}")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_not_found(self):
        response = self.client.delete(f"{BASE_URL}/99999")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

