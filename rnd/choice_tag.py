import re
from difflib import SequenceMatcher

variables = {}


def similarity(a, b):
    return round(
        SequenceMatcher(None, a.lower(), b.lower()).ratio() * 100,
        2
    )


def parse_choice_tag(choice_content):

    variable_name = None
    choices = []

    if "=" in choice_content:
        variable_name, remaining = choice_content.split("=", 1)

    else:
        remaining = choice_content

    for item in remaining.split("|"):

        if ":" in item:
            prompt, value = item.split(":", 1)

        else:
            prompt = item
            value = None

        choices.append((prompt.strip(), value))

    return variable_name, choices


def match_choice_prompt(expected_prompt, actual_prompt):

    pattern = r"\{choice\s+(.+?)\}"

    match = re.search(pattern, expected_prompt, re.IGNORECASE)

    if not match:
        return False

    choice_content = match.group(1)

    variable_name, choices = parse_choice_tag(choice_content)

    best_percentage = 0
    best_match = None

    before_text = expected_prompt[:match.start()].strip().lower()
    after_text = expected_prompt[match.end():].strip().lower()

    for prompt, value in choices:

        candidate = (
            before_text + " " +
            prompt.lower() + " " +
            after_text
        ).strip()

        percent = similarity(candidate, actual_prompt)

        print("\nCandidate :", candidate)
        print("Match %   :", percent)

        if percent > best_percentage:
            best_percentage = percent
            best_match = prompt

        # Exact match
        if candidate == actual_prompt.lower().strip():

            print("\nEXACT MATCH :", prompt)

            if variable_name and value:
                variables[variable_name] = value

            return True

    print("\nBest Match :", best_match)
    print("Best Match % :", best_percentage)

    return False


# ---------------- MAIN ----------------

expected_prompt = input("Enter expected prompt: ")
actual_prompt = input("Enter actual spoken prompt: ")

result = match_choice_prompt(expected_prompt, actual_prompt)

print("\nMatched =", result)
print("Variables =", variables)
