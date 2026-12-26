# dpdp-shield

## The problem

People can accidentally share personal details when they paste a message into an AI tool.
The **DPDP-aligned goal** is to reduce how much personal data people share.
This Python tool runs locally and replaces details it recognizes with numbered labels.
You decide what to share. The tool does not intercept or forward API requests.

## Example with fake data

**Input**

```text
My PAN-ABCDE1234F and email demo@example.com
```

**Masked output**

```text
My PAN-[PAN_1] and email [EMAIL_1]
```

## What it detects

- Indian mobile numbers, including some formats with 91 or +91
- Email addresses
- UPI IDs
- Permanent Account Numbers (PANs), including those right after `PAN-`
- Aadhaar numbers
- Bank account numbers with 9 to 18 digits near a label like `account`, `a/c`, or `khata`

Each type has its own counter. The counters start over for each message.

## How to run it

Open a terminal in the project folder. The masker uses only the Python 3 standard library.
Run this command to try the example above.

```sh
python -c "from masker import mask_text; print(mask_text('My PAN-ABCDE1234F and email demo@example.com'))"
```

## How to run the tests

Install pytest once, then run the unit tests.

```sh
python -m pip install pytest
python -m pytest -q
```

To check sample messages, run either command. The first uses `messages.csv` by default.

```sh
python evaluate.py
python evaluate.py new_messages.csv
```

The CSV needs three columns named `message`, `secret`, and `type`.
For a message that should stay unchanged, leave `secret` empty and set `type` to `NONE`.
Use fake data because the evaluator prints the original message and secret when a check fails.

## Results

The first check on 15 new messages hid **11 of 12 secrets** with **0 false alarms in 3 messages** that contained no secrets.
The one miss was a PAN joined to the word `PAN` by a hyphen. We fixed that afterwards.
Running the same check again hid all 12 secrets and left all 3 other messages unchanged.

This was a small, self-made test. It does not give a real-world accuracy figure.

## Known limitations

- The tool uses text patterns. It can miss unusual formats or mask unrelated text that matches a pattern.
- It skips the Aadhaar checksum, so it can mask an invalid number.
- Without a nearby account label, a bank account number may stay visible or be mistaken for a phone or Aadhaar number.
- It does not look for names or street addresses. Review the output before sharing it.
