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

"""
Test cases for Product Model
"""

import os
import logging
import unittest
from decimal import Decimal
from service.models import Product, Category, db
from service import app
from tests.factories import ProductFactory

DATABASE_URI = os.getenv(
    "DATABASE_URI", "postgresql://postgres:postgres@localhost:5432/postgres"
)


class TestProductModel(unittest.TestCase):
    """Test Cases for Product Model"""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        Product.init_db(app)

    @classmethod
    def tearDownClass(cls):
        db.session.close()

    def setUp(self):
        db.session.query(Product).delete()
        db.session.commit()

    def tearDown(self):
        db.session.remove()

    ######################################################################
    # TESTS
    ######################################################################

    def test_read_a_product(self):
        """It should Read a Product"""
        product = ProductFactory()
        product.id = None
        product.create()

        self.assertIsNotNone(product.id)

        found_product = Product.find(product.id)

        self.assertEqual(found_product.id, product.id)
        self.assertEqual(found_product.name, product.name)
        self.assertEqual(found_product.description, product.description)
        self.assertEqual(found_product.price, product.price)
        self.assertEqual(found_product.available, product.available)
        self.assertEqual(found_product.category, product.category)

    def test_update_a_product(self):
        """It should Update a Product"""
        product = ProductFactory()
        product.id = None
        product.create()

        self.assertIsNotNone(product.id)

        product.description = "updated description"
        original_id = product.id

        product.update()

        self.assertEqual(product.id, original_id)
        self.assertEqual(product.description, "updated description")

        products = Product.all()
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0].id, original_id)
        self.assertEqual(products[0].description, "updated description")

    def test_delete_a_product(self):
        """It should Delete a Product"""
        product = ProductFactory()
        product.id = None
        product.create()

        self.assertEqual(len(Product.all()), 1)

        product.delete()

        self.assertEqual(len(Product.all()), 0)

    def test_list_all_products(self):
        """It should List all Products"""

        self.assertEqual(len(Product.all()), 0)

        # FIX: persist products correctly
        products = ProductFactory.create_batch(5)
        for product in products:
            product.id = None
            product.create()

        results = Product.all()
        self.assertEqual(len(results), 5)

    def test_find_by_name(self):
        """It should Find a Product by Name"""

        products = ProductFactory.create_batch(5)

        for product in products:
            product.id = None
            product.create()

        name = products[0].name

        count = len([p for p in products if p.name == name])

        found = Product.find_by_name(name)

        self.assertEqual(found.count(), count)

        for product in found:
            self.assertEqual(product.name, name)

    def test_find_by_availability(self):
        """It should Find Products by Availability"""

        products = ProductFactory.create_batch(10)

        for product in products:
            product.id = None
            product.create()

        available = products[0].available

        count = len([p for p in products if p.available == available])

        found = Product.find_by_availability(available)

        self.assertEqual(found.count(), count)

        for product in found:
            self.assertEqual(product.available, available)

    def test_find_by_category(self):
        """It should Find Products by Category"""

        products = ProductFactory.create_batch(10)

        for product in products:
            product.id = None
            product.create()

        category = products[0].category

        count = len([p for p in products if p.category == category])

        found = Product.find_by_category(category)

        self.assertEqual(found.count(), count)

        for product in found:
            self.assertEqual(product.category, category)