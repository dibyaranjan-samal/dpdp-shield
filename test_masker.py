import pytest

from masker import mask_phones, mask_text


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
    text = "Orders 9876543210123, 1239876543210, 98765-43210-12, ABC9876543210. Codes 5123456789, 987654321."
    assert mask_phones(text) == text


def test_numbering_restarts_for_each_message():
    assert mask_phones("9876543210, 9876543210") == "[PHONE_1], [PHONE_2]"
    assert mask_phones("8765432109") == "[PHONE_1]"


def test_upi_and_phone_counters_are_independent():
    text = "Pay rahul@okbank, call +91 87654-32109, ya 9876500000@upi pe bhejo. Call 7654300000."
    assert mask_text(text) == "Pay [UPI_1], call [PHONE_1], ya [UPI_2] pe bhejo. Call [PHONE_2]."


def test_mask_emails():
    text = "Email rahul@gmail.com, demo+test@example.co.in or 9876500000@example.org."
    assert mask_text(text) == "Email [EMAIL_1], [EMAIL_2] or [EMAIL_3]."


def test_upi_punctuation_and_counter_reset():
    assert mask_text("(demo.user-1@okbank).") == "([UPI_1])."
    assert mask_text("9876500000@upi") == "[UPI_1]"


def test_spaced_pan_and_ordinary_words():
    text = "April 2024 figures. PAN: ABCDE 1234 F"
    assert mask_text(text) == "April 2024 figures. PAN: [PAN_1]"


def test_pan_case_and_numbering():
    assert mask_text("ABCDE1234F, (xyzab0001c), QwErT9876y.") == "[PAN_1], ([PAN_2]), [PAN_3]."
    assert mask_text("abcde1234f") == "[PAN_1]"


def test_skip_longer_ids_and_invalid_pans():
    text = "XABCDE1234F ABCDE1234F9 REF-ABCDE1234F ABCDE1234F_2 ABCD1234F ABCDE12345F"
    assert mask_text(text) == text


def test_pan_with_other_identifiers():
    text = "ABCDE1234F@example.org ABCDE1234F@upi 9876500000 ABCDE1234F"
    assert mask_text(text) == "[EMAIL_1] [UPI_1] [PHONE_1] [PAN_1]"


def test_small_letter_pan_in_hinglish():
    text = "mera pan abcde1234f hai"
    assert mask_text(text) == "mera pan [PAN_1] hai"


@pytest.mark.parametrize("word", ["hai", "Hain", "se"])
def test_aadhaar_before_attached_hinglish_word(word):
    assert mask_text(f"mera 200000000000{word}.") == f"mera [AADHAAR_1]{word}."


@pytest.mark.parametrize("value", ["200000000000AB12", "200000000000hai2", "2000000000000", "ID200000000000hai"])
def test_aadhaar_inside_id_or_longer_number(value):
    assert mask_text(value) == value


def test_aadhaar_formats_and_numbering():
    text = "Aadhaar 222222222222, 3333 3333 3333, 9999-9999-9999."
    assert mask_text(text) == "Aadhaar [AADHAAR_1], [AADHAAR_2], [AADHAAR_3]."


def test_mask_even_if_check_digit_is_wrong():
    # At most one final digit can be correct for the same first 11 digits.
    for number in ("222222222220", "222222222221"):
        assert mask_text(number) == "[AADHAAR_1]"


def test_skip_invalid_starts_and_longer_numbers():
    text = "000000000000, 1111-1111-1111, 2222222222222, 9999-9999-9999-9999"
    assert mask_text(text) == text


@pytest.mark.parametrize("phone", ["+919999999999", "919999999999", "91 99999 99999", "+91-99999-99999"])
def test_phone_before_aadhaar(phone):
    assert mask_text(f"{phone}, 912222222222") == "[PHONE_1], [AADHAAR_1]"


@pytest.mark.parametrize("label", ["Account number is ", "A/C: ", "acc no. ", "mera khata hai "])
def test_account_labels(label):
    assert mask_text(label + "000000001") == label + "[ACCOUNT_1]"


def test_account_label_after_number():
    assert mask_text("000000001 mera khata hai") == "[ACCOUNT_1] mera khata hai"
    assert mask_text("000000002 is my account number") == "[ACCOUNT_1] is my account number"


@pytest.mark.parametrize("phrase", ["ye mera khata hai", "is my bank account", "account number"])
def test_nearby_account_words_after_number(phrase):
    assert mask_text(f"000033334444 {phrase}") == f"[ACCOUNT_1] {phrase}"


@pytest.mark.parametrize("label", ["Order ID", "Tracking ID"])
def test_account_elsewhere_does_not_mask_ids(label):
    text = f"{label}: 555566667777 is my account reference. Check account settings."
    assert mask_text(text) == text


def test_account_lengths_and_numbering():
    text = "Account 00000000, account 000000000000000001, a/c 0000000000000000001, khata 000000002"
    assert mask_text(text) == "Account 00000000, account [ACCOUNT_1], a/c 0000000000000000001, khata [ACCOUNT_2]"


def test_labels_override_phone_and_aadhaar_shapes():
    text = "Account 9999999999, order ID: 9999999999, khata 222222222222, Order #222222222222"
    assert mask_text(text) == "Account [ACCOUNT_1], order ID: 9999999999, khata [ACCOUNT_2], Order #222222222222"


def test_account_context_stays_local():
    text = "Account updated. Order no. 0000000000001, ref 0000000000002, account 9999999999@upi"
    assert mask_text(text) == "Account updated. Order no. 0000000000001, ref 0000000000002, account [UPI_1]"
