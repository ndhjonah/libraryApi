# Library API

This is my backend project: a small library API built with Django REST Framework and PostgreSQL. It lets you add, view, update and delete books, and borrow and return them.

I kept borrowing history in its own `Loan` table, so returning a book doesn't erase who had it. When a book is borrowed or returned, I lock its row and save both changes in one transaction.

## Running it

You need Python 3.10 or newer and PostgreSQL. I used Ubuntu and PostgreSQL 18.

Create a database and user:

```bash
sudo -u postgres psql -c "CREATE USER library_user WITH PASSWORD 'your-password' CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE library_db OWNER library_user;"
```

Set up the project:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put your own secret key and database password in `.env`, then start the server:

```bash
python manage.py migrate
python manage.py runserver
```

The Swagger documentation is at http://127.0.0.1:8000/api/docs/

## Endpoints

| Method     | URL                       | What it does  |
|------------|---------------------------|---------------|
| GET        | `/api/books/`             | List books    |
| POST       | `/api/books/`             | Add a book    |
| GET        | `/api/books/{id}/`        | View a book   |
| PUT, PATCH | `/api/books/{id}/`        | Update a book |
| DELETE     | `/api/books/{id}/`        | Delete a book |
| POST       | `/api/books/{id}/borrow/` | Borrow a book |
| POST       | `/api/books/{id}/return/` | Return a book |

## Trying it in Postman

For requests with a body, choose **Body > raw > JSON**. Keep the slash at the end of each URL.

1. `POST http://127.0.0.1:8000/api/books/`

```json
{"title": "Things Fall Apart", "author": "Chinua Achebe", "isbn": "9780385474542"}
```

2. `GET http://127.0.0.1:8000/api/books/` to see the book and its `id`. The examples below use `1`.

3. `PATCH http://127.0.0.1:8000/api/books/1/`

```json
{"title": "Things Fall Apart (Reprint)"}
```

4. `POST http://127.0.0.1:8000/api/books/1/borrow/`

```json
{"borrower_name": "Amina"}
```

5. Send the same request again. It fails with `400` because the book is already borrowed.

6. `POST http://127.0.0.1:8000/api/books/1/return/` with no body.

7. `DELETE http://127.0.0.1:8000/api/books/1/`

## Rules

- A borrowed book can't be borrowed again or deleted until it is returned.
- Deleting a book also deletes its borrowing history.
- There is no login, so it isn't ready to be put online as it is.

## Tests

```bash
python manage.py test
```
