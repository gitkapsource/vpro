import re
from difflib import SequenceMatcher

DIGIT_WORDS = {
    "zero": "0",
    "oh": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9"
}


def similarity(a, b):

    return round(
        SequenceMatcher(
            None,
            a.lower(),
            b.lower()
        ).ratio() * 100,
        2
    )


def extract_digits(words):

    digits = []
    digit_words = []

    for word in words:

        clean = word.lower()

        print("Word:", clean)

        if clean in DIGIT_WORDS:

            print("Append Word:", clean)
            digits.append(DIGIT_WORDS[clean])
            digit_words.append(word)

        elif clean.isdigit():

            print("Append Word:", clean)
            digits.extend(list(clean))
            digit_words.append(word)

    return "".join(digits), digit_words


def match_digits_prompt(expected_prompt, actual_prompt):

    pattern = r"\{digits(?:\s+length\s*=\s*(\d+)(?:[-,](\d+))?)?\}"

    match = re.search(
        pattern,
        expected_prompt,
        re.IGNORECASE
    )

    if not match:
        return False

    # Length parsing
    min_len = match.group(1)
    max_len = match.group(2)

    if min_len is None:
        min_len = 1
        max_len = 20

    elif max_len is None:
        min_len = int(min_len)
        max_len = int(min_len)

    else:
        min_len = int(min_len)
        max_len = int(max_len)

    # Extract digits from ACTUAL sentence
    actual_words = actual_prompt.split()

    print("Actual prompt:", actual_prompt, "Actual words", actual_words)

    digits, digit_words = extract_digits(actual_words)

    # Validate digit length
    digits_valid = (
        min_len <= len(digits) <= max_len
    )

    # Replace tag with actual digits
    reconstructed_expected = re.sub(
        pattern,
        digits,
        expected_prompt,
        flags=re.IGNORECASE
    )

    # Reconstruct actual sentence
    reconstructed_actual = actual_prompt

    # Entire sentence similarity
    match_percent = similarity(
        reconstructed_expected,
        reconstructed_actual
    )

    print("\n----- MATCH DETAILS -----")
    print("Expected :", reconstructed_expected)
    print("Actual   :", reconstructed_actual)
    print("Digits   :", digits)
    print("Digits OK:", digits_valid)
    print("Match %  :", match_percent)

    # Threshold logic
    if digits_valid and match_percent >= 80:
        return True

    return False


# ---------------- MAIN ----------------

expected_prompt = input("Enter expected prompt: ")
actual_prompt = input("Enter actual spoken prompt: ")

result = match_digits_prompt(
    expected_prompt,
    actual_prompt
)

print("\nMatched =", result)
