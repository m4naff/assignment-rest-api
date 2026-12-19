from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from fastapi.testclient import TestClient
from main import create_app


class CatalogTests(TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.path = Path(folder) / "test.sqlite3"
        self.client = self.enterContext(TestClient(create_app(self.path)))
        self.book = {"title": "Dəli Kür", "author": "İsmayıl Şıxlı"}

    def test_crud(self):
        c = self.client
        new = c.post("/books", json=self.book)
        self.assertEqual(new.status_code, 201)
        url = new.headers["location"]
        self.assertEqual(c.get(url).json(), {**self.book, "id": 1})
        changed = {"title": "İblis", "author": "Hüseyn Cavid"}
        self.assertEqual(c.put(url, json=changed).json(), {**changed, "id": 1})
        with TestClient(create_app(self.path)) as reopened:
            self.assertEqual(reopened.get(url).json()["title"], "İblis")
        self.assertEqual(c.delete(url).status_code, 204)
        self.assertEqual(c.get("/books").json(), [])

    def test_missing(self):
        for method in ("GET", "PUT", "DELETE"):
            body = self.book if method == "PUT" else None
            self.assertEqual(self.client.request(method, "/books/99", json=body).status_code, 404)

    def test_validation(self):
        for body in ({}, {**self.book, "title": "  "}, {**self.book, "id": 8}):
            self.assertEqual(self.client.post("/books", json=body).status_code, 422)
        self.assertEqual(self.client.get("/books?limit=101").status_code, 422)
        self.assertEqual(self.client.get("/books/0").status_code, 422)

    def test_pages(self):
        for _ in range(3):
            self.client.post("/books", json=self.book)
        page = self.client.get("/books?offset=1&limit=1").json()
        self.assertEqual(page, [{**self.book, "id": 2}])

    def test_docs(self):
        self.assertIn("SwaggerUIBundle", self.client.get("/docs").text)
        self.assertEqual(set(self.client.get("/openapi.json").json()["paths"]),
                         {"/books", "/books/{book_id}"})
