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
Product Steps

Steps file for products.feature (background data loader)
"""
import requests
from behave import given

# HTTP Return Codes
HTTP_200_OK = 200
HTTP_201_CREATED = 201
HTTP_204_NO_CONTENT = 204


@given("the following products")
def step_impl(context):
    """Delete all Products and load new ones from the background table"""
    rest_endpoint = f"{context.base_url}/products"

    # --- clear existing products ---
    context.resp = requests.get(rest_endpoint)
    assert context.resp.status_code == HTTP_200_OK, (
        f"GET /products failed: {context.resp.status_code} {context.resp.text}"
    )
    for product in context.resp.json():
        resp = requests.delete(f"{rest_endpoint}/{product['id']}")
        assert resp.status_code == HTTP_204_NO_CONTENT, (
            f"DELETE /products/{product['id']} failed: {resp.status_code} {resp.text}"
        )

    # --- load fresh products from context.table ---
    for row in context.table:
        payload = {
            "name": row["name"],
            "description": row["description"],
            # keep as string so service can Decimal() safely
            "price": str(row["price"]),
            # accept common truthy strings
            "available": row["available"] in ["True", "true", "1", "yes", "YES"],
            "category": row["category"],  # service maps to enum (case-insensitive)
        }
        headers = {"Content-Type": "application/json"}
        context.resp = requests.post(rest_endpoint, json=payload, headers=headers)
        assert context.resp.status_code == HTTP_201_CREATED, (
            f"POST /products failed: {context.resp.status_code} {context.resp.text}"
        )
