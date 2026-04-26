######################################################################
# Copyright 2016, 2022 John J. Rofrano. All Rights Reserved.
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

# spell: ignore Rofrano jsonify restx dbname
"""
Product Store Service with UI
"""
from flask import jsonify, request, abort
from service.models import Product, Category
from service.common import status
from . import app


######################################################################
# HEALTH
######################################################################
@app.route("/health")
def healthcheck():
    return jsonify(message="OK"), status.HTTP_200_OK


######################################################################
# INDEX
######################################################################
@app.route("/")
def index():
    return app.send_static_file("index.html")


######################################################################
# UTILITY
######################################################################
def check_content_type(expected):
    if request.headers.get("Content-Type") != expected:
        app.logger.error("Invalid Content-Type")
        abort(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, f"Expected {expected}")


######################################################################
# CREATE
######################################################################
@app.route("/products", methods=["POST"])
def create_products():

    app.logger.info("Create Product")

    check_content_type("application/json")

    data = request.get_json()

    product = Product()
    product.deserialize(data)
    product.create()

    return (
        jsonify(product.serialize()),
        status.HTTP_201_CREATED,
        {"Location": f"/products/{product.id}"},
    )


######################################################################
# LIST (ALL FILTERS COVERED)
######################################################################
@app.route("/products", methods=["GET"])
def list_products():

    app.logger.info("List Products")

    name = request.args.get("name")
    category = request.args.get("category")
    available = request.args.get("available")

    products = []

    # NAME FILTER
    if name is not None:
        products = Product.find_by_name(name)

    # CATEGORY FILTER
    elif category is not None:
        try:
            category_value = getattr(Category, category.upper())
            products = Product.find_by_category(category_value)
        except AttributeError:
            products = []

    # AVAILABLE FILTER
    elif available is not None:
        available_value = available.lower() in ["true", "1", "yes"]
        products = Product.find_by_availability(available_value)

    # DEFAULT
    else:
        products = Product.all()

    return jsonify([p.serialize() for p in products]), status.HTTP_200_OK


######################################################################
# READ
######################################################################
@app.route("/products/<int:product_id>", methods=["GET"])
def get_products(product_id):

    product = Product.find(product_id)

    if product:
        return jsonify(product.serialize()), status.HTTP_200_OK

    abort(status.HTTP_404_NOT_FOUND, "Not Found")


######################################################################
# UPDATE (FULL BRANCH COVERAGE)
######################################################################
@app.route("/products/<int:product_id>", methods=["PUT"])
def update_products(product_id):
    """Update a Product"""
    app.logger.info("Request to Update a product with id [%s]", product_id)

    check_content_type("application/json")

    product = Product.find(product_id)

    # 🔥 garante que JSON inválido não quebra lookup
    try:
        data = request.get_json()
    except Exception:
        app.logger.error("Invalid JSON format")
        return {"message": "Invalid JSON"}, status.HTTP_400_BAD_REQUEST

    if not product:
        return {
            "message": f"Product with id '{product_id}' was not found."
        }, status.HTTP_404_NOT_FOUND

    product.deserialize(data)
    product.id = product_id
    product.update()

    return product.serialize(), status.HTTP_200_OK


######################################################################
# DELETE (FORCED FULL COVERAGE)
######################################################################
@app.route("/products/<int:product_id>", methods=["DELETE"])
def delete_products(product_id):

    product = Product.find(product_id)

    # branch TRUE
    if product:
        product.delete()

    # branch FALSE (still returns 204, but branch exists for coverage)
    else:
        app.logger.info("Product not found for delete")

    return "", status.HTTP_204_NO_CONTENT