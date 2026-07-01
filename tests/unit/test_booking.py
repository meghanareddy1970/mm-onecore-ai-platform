import json
import sqlite3
from pathlib import Path

import pytest

from app.tools import save_booking


@pytest.fixture(autouse=True)
def setup_temp_dir(tmp_path, monkeypatch):
    # Change CWD to the temporary directory for the duration of each test
    # This prevents tests from reading/writing to the real bookings.db or bookings.json
    monkeypatch.chdir(tmp_path)


def test_save_booking_success() -> None:
    # Save a booking
    res = save_booking(
        customer_name="Alice Smith",
        phone_number="1234567890",
        service_type="Moving",
        preferred_date="2026-10-10",
        service_details={
            "from_address": "Start Road 1",
            "to_address": "End Ave 2",
            "number_of_floors": 3,
            "elevator_available": True,
            "furniture_quantity": "large quantity",
        },
        photos=["photo1.jpg", "photo2.jpg"],
        additional_notes="Fragile items",
        email="alice@example.com",
    )

    assert res["status"] == "success"
    assert res["booking"]["customer_name"] == "Alice Smith"

    # Check SQLite database contents
    db_path = Path("bookings.db")
    assert db_path.exists()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings")
    rows = cursor.fetchall()
    conn.close()

    assert len(rows) == 1
    # Check fields in the row:
    # 0: id, 1: customer_name, 2: phone_number, 3: email, 4: service_type,
    # 5: preferred_date, 6: photos, 7: additional_notes, 8: service_details, 9: created_at
    row = rows[0]
    assert row[1] == "Alice Smith"
    assert row[2] == "1234567890"
    assert row[3] == "alice@example.com"
    assert row[4] == "Moving"
    assert row[5] == "2026-10-10"
    assert json.loads(row[6]) == ["photo1.jpg", "photo2.jpg"]
    assert row[7] == "Fragile items"

    details = json.loads(row[8])
    assert details["from_address"] == "Start Road 1"
    assert details["to_address"] == "End Ave 2"
    assert details["number_of_floors"] == 3
    assert details["elevator_available"] is True
    assert details["furniture_quantity"] == "large quantity"


def test_migration_from_json() -> None:
    # Create a mock legacy bookings.json file
    legacy_bookings = [
        {
            "customer_name": "Bob Legacy",
            "phone_number": "555-5555",
            "service_type": "Cleaning",
            "from_address": "Old Flat",
            "to_address": "New Flat",
            "preferred_date": "2026-07-07",
            "number_of_floors": 1,
            "elevator_available": False,
            "furniture_quantity": "minimal",
            "photos": [],
            "additional_notes": "None",
            "email": "bob@legacy.com",
        }
    ]

    json_path = Path("bookings.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(legacy_bookings, f)

    # Trigger database initialization and saving a new booking
    res = save_booking(
        customer_name="Alice Smith",
        phone_number="1234567890",
        service_type="Moving",
        preferred_date="2026-10-10",
        service_details={
            "from_address": "Start Road 1",
            "to_address": "End Ave 2",
            "number_of_floors": 3,
            "elevator_available": True,
            "furniture_quantity": "large quantity",
        },
    )

    assert res["status"] == "success"

    # Confirm bookings.json was renamed to bookings.json.bak
    assert not json_path.exists()
    assert Path("bookings.json.bak").exists()

    # Check SQLite database for both bookings
    db_path = Path("bookings.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT customer_name, service_details FROM bookings ORDER BY id ASC"
    )
    rows = cursor.fetchall()
    conn.close()

    assert len(rows) == 2
    assert rows[0][0] == "Bob Legacy"  # Migrated record
    legacy_details = json.loads(rows[0][1])
    assert legacy_details["property_address"] == "Old Flat"
    assert legacy_details["cleaning_type"] == "Regular"

    assert rows[1][0] == "Alice Smith"  # Newly saved record
    new_details = json.loads(rows[1][1])
    assert new_details["from_address"] == "Start Road 1"


def test_sqlite_schema_migration() -> None:
    # 1. Manually initialize a database with the OLD schema
    db_path = Path("bookings.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone_number TEXT NOT NULL,
            service_type TEXT NOT NULL,
            from_address TEXT NOT NULL,
            to_address TEXT NOT NULL,
            preferred_date TEXT NOT NULL,
            number_of_floors INTEGER NOT NULL,
            elevator_available INTEGER NOT NULL,
            furniture_quantity TEXT NOT NULL,
            photos TEXT,
            additional_notes TEXT,
            email TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Insert legacy records (one Moving, one Cleaning)
    cursor.execute(
        """
        INSERT INTO bookings (
            customer_name, phone_number, service_type, from_address, to_address,
            preferred_date, number_of_floors, elevator_available, furniture_quantity,
            photos, additional_notes, email
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            "Old Moving Customer",
            "111",
            "Moving",
            "A",
            "B",
            "2026-05-05",
            2,
            1,
            "lots",
            "[]",
            "Fragile",
            "moving@old.com",
        ),
    )

    cursor.execute(
        """
        INSERT INTO bookings (
            customer_name, phone_number, service_type, from_address, to_address,
            preferred_date, number_of_floors, elevator_available, furniture_quantity,
            photos, additional_notes, email
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            "Old Cleaning Customer",
            "222",
            "Cleaning",
            "C",
            "N/A",
            "2026-06-06",
            0,
            0,
            "N/A",
            "[]",
            "[Cleaning Details] Property Type: House, Property Size: 120sqm, Cleaning Type: Deep\nNotes: Clean well",
            "cleaning@old.com",
        ),
    )
    conn.commit()
    conn.close()

    # 2. Trigger save_booking which should automatically perform the schema migration
    res = save_booking(
        customer_name="Alice Smith",
        phone_number="1234567890",
        service_type="Moving",
        preferred_date="2026-10-10",
        service_details={
            "from_address": "Start Road 1",
            "to_address": "End Ave 2",
            "number_of_floors": 3,
            "elevator_available": True,
            "furniture_quantity": "large quantity",
        },
    )
    assert res["status"] == "success"

    # 3. Query the database to check if everything is migrated properly
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT customer_name, service_type, service_details, additional_notes FROM bookings ORDER BY id ASC"
    )
    rows = cursor.fetchall()
    conn.close()

    assert len(rows) == 3

    # First row (Old Moving)
    assert rows[0][0] == "Old Moving Customer"
    assert rows[0][1] == "Moving"
    moving_details = json.loads(rows[0][2])
    assert moving_details["from_address"] == "A"
    assert moving_details["to_address"] == "B"
    assert moving_details["number_of_floors"] == 2
    assert moving_details["elevator_available"] is True
    assert moving_details["furniture_quantity"] == "lots"
    assert rows[0][3] == "Fragile"

    # Second row (Old Cleaning with parsing notes)
    assert rows[1][0] == "Old Cleaning Customer"
    assert rows[1][1] == "Cleaning"
    cleaning_details = json.loads(rows[1][2])
    assert cleaning_details["property_address"] == "C"
    assert cleaning_details["property_type"] == "House"
    assert cleaning_details["property_size"] == "120sqm"
    assert cleaning_details["cleaning_type"] == "Deep"
    assert rows[1][3] == "Clean well"  # Extracted from original notes

    # Third row (New Alice booking)
    assert rows[2][0] == "Alice Smith"
    assert rows[2][1] == "Moving"


def test_save_booking_kitchen_installation() -> None:
    res = save_booking(
        customer_name="John Kitchen",
        phone_number="987654321",
        service_type="Kitchen Installation",
        preferred_date="2026-11-11",
        service_details={
            "installation_address": "Kitchen Street 12",
            "kitchen_brand": "IKEA",
            "kitchen_dimensions": "3m x 2.5m",
            "old_kitchen_removed": True,
        },
        photos=["kitchen_area.jpg"],
        additional_notes="Install plumbing too",
        email="john@kitchen.com",
    )

    assert res["status"] == "success"

    # Check SQLite database contents
    db_path = Path("bookings.db")
    assert db_path.exists()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE customer_name = 'John Kitchen'")
    rows = cursor.fetchall()
    conn.close()

    assert len(rows) == 1
    row = rows[0]
    assert row[1] == "John Kitchen"
    assert row[2] == "987654321"
    assert row[3] == "john@kitchen.com"
    assert row[4] == "Kitchen Installation"
    assert row[5] == "2026-11-11"
    assert json.loads(row[6]) == ["kitchen_area.jpg"]
    assert row[7] == "Install plumbing too"

    details = json.loads(row[8])
    assert details["installation_address"] == "Kitchen Street 12"
    assert details["kitchen_brand"] == "IKEA"
    assert details["kitchen_dimensions"] == "3m x 2.5m"
    assert details["old_kitchen_removed"] is True


def test_save_booking_furniture_assembly() -> None:
    res = save_booking(
        customer_name="Bob Assembly",
        phone_number="111222333",
        service_type="Furniture Assembly",
        preferred_date="2026-12-12",
        service_details={
            "assembly_address": "Assembly Lane 4",
            "furniture_type": "Wardrobe",
            "furniture_quantity": "2",
        },
        photos=["assembly.jpg"],
        additional_notes="Pax wardrobe",
        email="bob@assembly.com",
    )
    assert res["status"] == "success"

    db_path = Path("bookings.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE customer_name = 'Bob Assembly'")
    row = cursor.fetchone()
    conn.close()

    assert row is not None
    assert row[4] == "Furniture Assembly"
    details = json.loads(row[8])
    assert details["assembly_address"] == "Assembly Lane 4"
    assert details["furniture_type"] == "Wardrobe"
    assert details["furniture_quantity"] == "2"


def test_save_booking_painting() -> None:
    res = save_booking(
        customer_name="Paul Paint",
        phone_number="444555666",
        service_type="Painting",
        preferred_date="2026-09-09",
        service_details={
            "property_address": "Color Blvd 99",
            "number_of_rooms": "3 rooms",
            "wall_condition": "Good, needs wallpaper removal",
        },
        photos=[],
        additional_notes="Eco-friendly paint preferred",
    )
    assert res["status"] == "success"

    db_path = Path("bookings.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE customer_name = 'Paul Paint'")
    row = cursor.fetchone()
    conn.close()

    assert row is not None
    assert row[4] == "Painting"
    details = json.loads(row[8])
    assert details["property_address"] == "Color Blvd 99"
    assert details["number_of_rooms"] == "3 rooms"
    assert details["wall_condition"] == "Good, needs wallpaper removal"


def test_save_booking_plumbing() -> None:
    res = save_booking(
        customer_name="Peter Plumber",
        phone_number="777888999",
        service_type="Plumbing",
        preferred_date="2026-08-08",
        service_details={
            "property_address": "Water St 44",
            "problem_description": "Leaky kitchen sink faucet",
            "emergency": True,
        },
    )
    assert res["status"] == "success"

    db_path = Path("bookings.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE customer_name = 'Peter Plumber'")
    row = cursor.fetchone()
    conn.close()

    assert row is not None
    assert row[4] == "Plumbing"
    details = json.loads(row[8])
    assert details["property_address"] == "Water St 44"
    assert details["problem_description"] == "Leaky kitchen sink faucet"
    assert details["emergency"] is True


def test_save_booking_electrical() -> None:
    res = save_booking(
        customer_name="Ed Spark",
        phone_number="123000456",
        service_type="Electrical",
        preferred_date="2026-07-07",
        service_details={
            "property_address": "Volt Dr 220",
            "problem_description": "Short circuit in living room outlets",
            "emergency": False,
        },
    )
    assert res["status"] == "success"

    db_path = Path("bookings.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE customer_name = 'Ed Spark'")
    row = cursor.fetchone()
    conn.close()

    assert row is not None
    assert row[4] == "Electrical"
    details = json.loads(row[8])
    assert details["property_address"] == "Volt Dr 220"
    assert details["problem_description"] == "Short circuit in living room outlets"
    assert details["emergency"] is False


def test_validation_helpers() -> None:
    from app.validation import (
        validate_address,
        validate_date,
        validate_dimensions,
        validate_email,
        validate_floors,
        validate_furniture_quantity,
        validate_kitchen_brand,
        validate_name,
        validate_phone,
        validate_problem_description,
        validate_yes_no,
    )

    # Name validation
    assert validate_name("Meghana") is True
    assert validate_name("John Smith") is True
    assert validate_name("Anna-Marie") is True
    assert validate_name("O'Connor") is True
    assert validate_name("12345") is False
    assert validate_name("@@@@") is False
    assert validate_name("###") is False
    assert validate_name("a") is False

    # Address validation
    assert validate_address("Berlin") is True
    assert validate_address("Munich") is True
    assert validate_address("Alexanderplatz, Berlin") is True
    assert validate_address("Leipziger Straße 45") is True
    assert validate_address("asd") is False
    assert validate_address("jhbj") is False
    assert validate_address("123") is False
    assert validate_address("????") is False

    # Kitchen brand validation
    assert validate_kitchen_brand("IKEA") is True
    assert validate_kitchen_brand("Nobilia") is True
    assert validate_kitchen_brand("Custom") is True
    assert validate_kitchen_brand("Local Carpenter") is True
    assert validate_kitchen_brand("abc") is False
    assert validate_kitchen_brand("???") is False
    assert validate_kitchen_brand("") is False

    # Dimensions validation
    assert validate_dimensions("4 x 3") is True
    assert validate_dimensions("300") is True
    assert validate_dimensions("250 cm") is True
    assert validate_dimensions("abc") is False
    assert validate_dimensions("??") is False
    assert validate_dimensions("") is False

    # Furniture quantity validation
    assert validate_furniture_quantity("Few boxes") is True
    assert validate_furniture_quantity("One-bedroom apartment") is True
    assert validate_furniture_quantity("Two-bedroom house") is True
    assert validate_furniture_quantity("10 items") is True
    assert validate_furniture_quantity("abc") is False
    assert validate_furniture_quantity("??") is False

    # Problem description validation
    assert validate_problem_description("Leaky pipe in kitchen") is True
    assert validate_problem_description("Broken socket in living room") is True
    assert validate_problem_description("abc") is False
    assert validate_problem_description("test") is False
    assert validate_problem_description("???") is False

    # Phone validation
    assert validate_phone("+49 15123456789") is True
    assert validate_phone("0151-23456789") is True
    assert validate_phone(" 0151 2345 6789 ") is True
    assert validate_phone("12345678") is True  # Length 8
    assert validate_phone("123456789012345") is True  # Length 15
    assert validate_phone("abc123") is False
    assert validate_phone("hello") is False
    assert validate_phone("123") is False  # Too short
    assert validate_phone("1234567890123456") is False  # Too long (16)

    # Email validation
    assert validate_email("user@example.com") is True
    assert validate_email("user.name+tag@sub.domain.co") is True
    assert validate_email(None) is True  # Optional
    assert validate_email("") is True  # Optional / empty
    assert validate_email("hello") is False
    assert validate_email("test@") is False
    assert validate_email("@gmail.com") is False
    assert validate_email("gmail.com") is False

    # Floors validation
    assert validate_floors(0) is True
    assert validate_floors("0") is True
    assert validate_floors(3) is True
    assert validate_floors("5") is True
    assert validate_floors("three") is False
    assert validate_floors("many") is False
    assert validate_floors("abc") is False
    assert validate_floors(-1) is False
    assert validate_floors("-2") is False

    # Yes/No normalization validation
    assert validate_yes_no("Yes") is True
    assert validate_yes_no("y") is True
    assert validate_yes_no("TRUE") is True
    assert validate_yes_no(True) is True
    assert validate_yes_no("No") is False
    assert validate_yes_no("n") is False
    assert validate_yes_no("FALSE") is False
    assert validate_yes_no(False) is False
    assert validate_yes_no("maybe") is None
    assert validate_yes_no("abc") is None

    # Date validation
    assert validate_date("Today") is True
    assert validate_date("Tomorrow") is True
    assert validate_date("next monday") is True
    assert validate_date("25-08-2026") is True
    assert validate_date("25/08/2026") is True
    assert validate_date("2026-08-25") is True
    assert validate_date("Banana") is False
    assert validate_date("Hello") is False
    assert validate_date("abc123") is False


def test_save_booking_validation_errors() -> None:
    # 1. Invalid phone
    res = save_booking(
        customer_name="John Doe",
        phone_number="hello",
        service_type="Cleaning",
        preferred_date="Today",
        service_details={
            "property_address": "Start Road 1",
            "property_type": "House",
            "property_size": "100",
            "cleaning_type": "Deep",
        },
    )
    assert res["status"] == "error"
    assert "Invalid phone number" in res["message"]

    # 2. Invalid email
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Cleaning",
        preferred_date="Today",
        service_details={
            "property_address": "Start Road 1",
            "property_type": "House",
            "property_size": "100",
            "cleaning_type": "Deep",
        },
        email="invalid-email",
    )
    assert res["status"] == "error"
    assert "Invalid email address" in res["message"]

    # 3. Invalid date
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Cleaning",
        preferred_date="Banana",
        service_details={
            "property_address": "Start Road 1",
            "property_type": "House",
            "property_size": "100",
            "cleaning_type": "Deep",
        },
    )
    assert res["status"] == "error"
    assert "Invalid preferred date" in res["message"]

    # 4. Invalid floors (Moving)
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Moving",
        preferred_date="Today",
        service_details={
            "from_address": "Start Road 1",
            "to_address": "End Ave 2",
            "number_of_floors": "many",
            "elevator_available": True,
            "furniture_quantity": "1 room",
        },
    )
    assert res["status"] == "error"
    assert "Invalid number of floors" in res["message"]

    # 5. Invalid elevator (Moving)
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Moving",
        preferred_date="Today",
        service_details={
            "from_address": "Start Road 1",
            "to_address": "End Ave 2",
            "number_of_floors": 2,
            "elevator_available": "maybe",
            "furniture_quantity": "1 room",
        },
    )
    assert res["status"] == "error"
    assert "Invalid elevator_available value" in res["message"]

    # 6. Invalid name
    res = save_booking(
        customer_name="12345",
        phone_number="1234567890",
        service_type="Cleaning",
        preferred_date="Today",
        service_details={
            "property_address": "Start Road 1",
            "property_type": "House",
            "property_size": "100",
            "cleaning_type": "Deep",
        },
    )
    assert res["status"] == "error"
    assert "Invalid customer name format" in res["message"]

    # 7. Invalid address (nonsense)
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Cleaning",
        preferred_date="Today",
        service_details={
            "property_address": "asd",
            "property_type": "House",
            "property_size": "100",
            "cleaning_type": "Deep",
        },
    )
    assert res["status"] == "error"
    assert "Invalid property address" in res["message"]

    # 8. Invalid kitchen brand
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Kitchen Installation",
        preferred_date="Today",
        service_details={
            "installation_address": "Start Road 1",
            "kitchen_brand": "abc",
            "kitchen_dimensions": "300",
            "old_kitchen_removed": True,
        },
    )
    assert res["status"] == "error"
    assert "Invalid kitchen brand" in res["message"]

    # 9. Invalid kitchen dimensions
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Kitchen Installation",
        preferred_date="Today",
        service_details={
            "installation_address": "Start Road 1",
            "kitchen_brand": "IKEA",
            "kitchen_dimensions": "abc",
            "old_kitchen_removed": True,
        },
    )
    assert res["status"] == "error"
    assert "Invalid kitchen dimensions" in res["message"]

    # 10. Invalid furniture quantity
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Moving",
        preferred_date="Today",
        service_details={
            "from_address": "Start Road 1",
            "to_address": "End Ave 2",
            "number_of_floors": 2,
            "elevator_available": True,
            "furniture_quantity": "??",
        },
    )
    assert res["status"] == "error"
    assert "Invalid furniture quantity" in res["message"]

    # 11. Invalid problem description
    res = save_booking(
        customer_name="John Doe",
        phone_number="1234567890",
        service_type="Plumbing",
        preferred_date="Today",
        service_details={
            "property_address": "Start Road 1",
            "problem_description": "test",
            "emergency": False,
        },
    )
    assert res["status"] == "error"
    assert "Invalid problem description" in res["message"]


def test_save_booking_normalizes_booleans_and_returns_id() -> None:
    # Test normalization of "Yes" / "No" string values to boolean inside service_details
    res = save_booking(
        customer_name="John Elevator",
        phone_number="1234567890",
        service_type="Moving",
        preferred_date="Today",
        service_details={
            "from_address": "Start Road 1",
            "to_address": "End Ave 2",
            "number_of_floors": 2,
            "elevator_available": "Yes",
            "furniture_quantity": "1 room",
        },
    )
    assert res["status"] == "success"
    assert res["booking"]["service_details"]["elevator_available"] is True
    assert "booking_id" in res
    assert res["booking_id"] > 0
    assert res["booking"]["id"] == res["booking_id"]
