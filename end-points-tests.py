import requests

BASE_URL = "http://127.0.0.1:5000"
headers = {"Authorization": "Artur Brogowicz"}

def test_teacher_list_get():
    response = requests.get(f"{BASE_URL}/teacher-list", headers=headers)
    print("\n=== test_teacher_list_get ===")
    print(response.json())
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_teacher_list_with_wrong_auth_should_fail():
    headers = {"Authorization": "NieznanyUzytkownik"}
    response = requests.get(f"{BASE_URL}/teacher-list", headers=headers)
    assert response.status_code in [401, 403]


def test_teacher_details_valid_id():
    params = {"id_nauczyciela": 1}
    response = requests.get(f"{BASE_URL}/teacher-details", params=params, headers=headers)
    print("\n=== test_teacher_details_valid_id ===")
    print(response.json())
    assert response.status_code == 200
    data = response.json()
    assert data.get("id_nauczyciela") == 1
    assert data.get("imie") == "Jan"

def test_teacher_details_invalid_id():
    params = {"id_nauczyciela": 999}
    response = requests.get(f"{BASE_URL}/teacher-details", params=params, headers=headers)
    assert response.status_code == 404


def test_book_lesson_valid():
    payload = {
        "id_studenta": 1,
        "id_nauczyciela": 1,
        "termin": "2025-04-09T10:00",
        "nazwa_przedmiotu": "matematyka"
    }
    response = requests.post(f"{BASE_URL}/book-lesson", json=payload, headers=headers)
    print("\n=== test_book_lesson_valid ===")
    print(response.json())
    assert response.status_code == 200
    data = response.json()
    assert data.get("message") == "Lekcja została pomyślnie zarezerwowana."


def test_book_lesson_invalid_time():
    payload = {
        "id_studenta": 1,
        "id_nauczyciela": 1,
        "termin": "2025-04-09T08:00",
        "nazwa_przedmiotu": "matematyka"
    }
    response = requests.post(f"{BASE_URL}/book-lesson", json=payload, headers=headers)
    assert response.status_code == 400


def test_add_teacher_valid():
    payload = {
        "imie": "Zofia",
        "nazwisko": "Kowalczyk",
        "przedmioty": ["biologia"],
        "opis": "Młoda nauczycielka biologii",
        "ocena_nauczyciela": 4.4,
        "numer_telefonu": "666777888",
        "stawka": 50,
        "waluta": "PLN",
        "email": "zofia.kowalczyk@example.com",
        "kalendarz": {
            "dostepny_od": "08:00",
            "dostepny_do": "14:00"
        }
    }
    response = requests.post(f"{BASE_URL}/add-teacher", json=payload, headers=headers)
    print("\n=== test_add_teacher_valid ===")
    print(response.json())
    assert response.status_code == 200
    assert "id_nauczyciela" in response.json()
    data = response.json()
    assert data.get("message") == "Nauczyciel został dodany."


def test_add_teacher_missing_subjects():
    payload = {
        "imie": "Tomasz",
        "nazwisko": "Nowak",
        # pole 'przedmioty' pominięte
        "opis": "Nauczyciel WF",
        "ocena_nauczyciela": 4.0,
        "numer_telefonu": "777888999",
        "stawka": 45,
        "waluta": "PLN",
        "email": "tomasz.nowak@example.com",
        "kalendarz": {
            "dostepny_od": "10:00",
            "dostepny_do": "16:00"
        }
    }
    response = requests.post(f"{BASE_URL}/add-teacher", json=payload, headers=headers)
    assert response.status_code == 400


def test_get_lessons_valid_date_range():
    params = {
        "id_studenta": 1,
        "data_poczatkowa": "2025-04-08",
        "data_koncowa": "2025-04-10"
    }
    response = requests.get(f"{BASE_URL}/get-lessons", params=params, headers=headers)
    print("\n=== test_get_lessons_valid_date_range ===")
    print(response.json())
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_lessons_invalid_date_format():
    params = {
        "id_studenta": 1,
        "data_poczatkowa": "2025-04-09T08:00",  # niepoprawny format
        "data_koncowa": "2025/04/10"
    }
    response = requests.get(f"{BASE_URL}/get-lessons", params=params, headers=headers)
    assert response.status_code == 400
