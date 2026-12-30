from rest_framework.test import APITestCase

from .models import Book


class BookTests(APITestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="Things Fall Apart", author="Chinua Achebe", isbn="9780385474542"
        )
        self.url = f"/api/books/{self.book.id}/"

    def test_add_book(self):
        data = {"title": "The River Between", "author": "Ngugi wa Thiong'o", "isbn": "9780143106678"}
        response = self.client.post("/api/books/", data)
        self.assertEqual(response.status_code, 201)

    def test_update_and_delete(self):
        response = self.client.patch(self.url, {"title": "New title"})
        self.assertEqual(response.data["title"], "New title")
        self.assertEqual(self.client.delete(self.url).status_code, 204)

    def test_borrow_and_return(self):
        data = {"borrower_name": "Amina"}
        self.assertEqual(self.client.post(self.url + "borrow/", data).status_code, 201)
        self.assertEqual(self.client.post(self.url + "borrow/", data).status_code, 400)
        self.assertEqual(self.client.delete(self.url).status_code, 400)
        self.assertEqual(self.client.post(self.url + "return/").status_code, 200)
        self.assertEqual(self.client.post(self.url + "return/").status_code, 400)
