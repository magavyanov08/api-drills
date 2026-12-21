import pytest


def test_01_create_returns_201_and_location(client):
    response = client.post("/books", json={"title": "Солярис", "author": "Станислав Лем", "year": 1961})
    assert response.status_code == 201
    assert response.headers["location"] == "/books/1"
    assert response.json() == {"id": 1, "title": "Солярис", "author": "Станислав Лем", "year": 1961, "copies": 1}


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"title": "", "author": "А", "year": 2000}, "title"),
        ({"title": "Книга", "author": "А", "year": 3000}, "year"),
        ({"title": "Книга", "author": "А", "year": 2000, "copies": -1}, "copies"),
        ({"title": "Книга", "author": "А", "year": 2000, "id": 99}, "id"),
    ],
)
def test_02_validation_returns_422_with_fields(client, body, field):
    response = client.post("/books", json=body)
    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"
    assert field in response.json()["fields"]


def test_03_get_unknown_returns_404_in_common_format(client):
    response = client.get("/books/42")
    assert response.status_code == 404
    assert response.json() == {"code": "book_not_found", "message": "Книга 42 не найдена"}


def test_04_patch_changes_only_sent_fields(client, make_book):
    book = make_book()
    response = client.patch(f"/books/{book['id']}", json={"copies": 0})
    assert response.status_code == 200
    assert response.json() == book | {"copies": 0}
    assert client.patch("/books/99", json={"copies": 1}).status_code == 404


def test_05_delete_returns_204_then_404(client, make_book):
    book = make_book()
    assert client.delete(f"/books/{book['id']}").status_code == 204
    assert client.get(f"/books/{book['id']}").status_code == 404
    assert client.delete(f"/books/{book['id']}").status_code == 404


def test_06_pagination_dependency(client, make_book):
    for number in range(1, 13):
        make_book(title=f"Том {number}")
    page = client.get("/books", params={"page": 2, "size": 5}).json()
    assert page["total"] == 12
    assert [item["title"] for item in page["items"]] == [f"Том {n}" for n in range(6, 11)]
    assert client.get("/books", params={"size": 51}).status_code == 422
    assert client.get("/books", params={"page": 0}).status_code == 422


def test_07_filters_by_query_and_author(client, make_book):
    make_book(title="Дюна")
    make_book(title="Дети Дюны")
    make_book(title="Солярис", author="Станислав Лем")
    titles = [item["title"] for item in client.get("/books", params={"q": "дюн"}).json()["items"]]
    assert titles == ["Дюна", "Дети Дюны"]
    by_author = client.get("/books", params={"author": "станислав лем"}).json()
    assert by_author["total"] == 1
    assert client.get("/books", params={"q": "д"}).status_code == 422


def test_08_openapi_documents_routes_and_errors(client):
    schema = client.get("/openapi.json").json()
    assert {"/books", "/books/{book_id}", "/auth/token", "/me", "/search"} <= set(schema["paths"])
    assert "404" in schema["paths"]["/books/{book_id}"]["get"]["responses"]
    assert schema["paths"]["/books"]["post"]["responses"].keys() >= {"201", "422"}
