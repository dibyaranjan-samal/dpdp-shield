import pytest

from masker import mask_phones


@pytest.mark.parametrize(
    "number",
    ["9876543210", "+919876543210", "+91 87654 32109", "+91-76543-21098", "654-321-0987"],
)
def test_phone_formats(number):
    assert mask_phones(f"Call me at {number}.") == "Call me at [PHONE_1]."


def test_hinglish_multiple_numbers():
    text = "Mujhe 98765 43210 pe call karo, ya +91-87654-32109 pe message bhejo."
    assert mask_phones(text) == "Mujhe [PHONE_1] pe call karo, ya [PHONE_2] pe message bhejo."


def test_leave_ids_and_invalid_numbers_alone():
    text = "Orders 987654321012, 1239876543210, 98765-43210-12, ABC9876543210. Codes 5123456789, 987654321."
    assert mask_phones(text) == text


def test_numbering_restarts_for_each_message():
    assert mask_phones("9876543210, 9876543210") == "[PHONE_1], [PHONE_2]"
    assert mask_phones("8765432109") == "[PHONE_1]"
