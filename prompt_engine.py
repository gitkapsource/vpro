# =========================================================
# FILE: prompt_engine.py
# =========================================================

import re
import dateparser

from difflib import SequenceMatcher
from datetime import datetime


# =========================================================
# CONTEXT
# =========================================================

class Context:

    def __init__(self):

        self.variables = {}

        self.settings = {
            "language": "en-US",
            "voice": None
        }


# =========================================================
# BASE TAG
# =========================================================

class BaseTag:

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        return {
            "normalized_expected": expected_prompt,
            "success": True
        }


# =========================================================
# DIGITS TAG
# =========================================================

class DigitsTag(BaseTag):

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
    
    def extract_digits(words):

        digits = []
        digit_words = []

        for word in words:

            clean = word.lower()

            print("Word :",  clean)

            if clean in DigitsTag.DIGIT_WORDS:

                digits.append(DigitsTag.DIGIT_WORDS[clean])
                digit_words.append(word)

            elif clean.isdigit():
                print("Append Word :",  clean)
                digits.extend(list(clean))
                digit_words.append(word)

        return "".join(digits)

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{digits(?:\s+length\s*=\s*(\d+)(?:[-,](\d+))?)?\}"

        match = re.search(
            pattern,
            tag_text,
            re.IGNORECASE
        )

        min_len = 1
        max_len = 20

        if match:

            if match.group(1):

                if match.group(2):

                    min_len = int(match.group(1))
                    max_len = int(match.group(2))

                else:

                    min_len = int(match.group(1))
                    max_len = int(match.group(1))


        actual_words = actual_prompt.split()
        digits = DigitsTag.extract_digits(actual_words)

        print("Extracted Digits:", digits)

        valid = min_len <= len(digits) <= max_len

        normalized = re.sub(
            pattern,
            digits,
            expected_prompt,
            flags=re.IGNORECASE
        )

        print("Digits Tag: Normalized Expected:", normalized)

        return {
            "normalized_expected": normalized,
            "success": valid
        }





# =========================================================
# CHOICE TAG
# =========================================================

class ChoiceTag(BaseTag):

    def similarity(self, a, b):

        return SequenceMatcher(
            None,
            a.lower(),
            b.lower()
        ).ratio()

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{choice\s+(.+?)\}"

        match = re.search(
            pattern,
            tag_text,
            re.IGNORECASE
        )

        if not match:

            return {
                "normalized_expected": expected_prompt,
                "success": False
            }

        content = match.group(1)

        variable_name = None

        if "=" in content:
            variable_name, content = content.split("=", 1)

        best_choice = None
        best_score = 0

        for item in content.split("|"):

            value = None

            if ":" in item:
                prompt, value = item.split(":", 1)

            else:
                prompt = item

            candidate = re.sub(
                pattern,
                prompt.strip(),
                expected_prompt,
                flags=re.IGNORECASE
            )

            score = self.similarity(
                candidate,
                actual_prompt
            )

            if score > best_score:

                best_score = score
                best_choice = prompt.strip()

                if variable_name and value:
                    context.variables[
                        variable_name.strip()
                    ] = value.strip()

        normalized = re.sub(
            pattern,
            best_choice,
            expected_prompt,
            flags=re.IGNORECASE
        )

        print("Variable Name Extracted:", variable_name,"=",value)

        return {
            "normalized_expected": normalized,
            "success": True
        }


# =========================================================
# VARIABLE TAG
# =========================================================

class VariableTag(BaseTag):

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{\$(.+?)\}"

        matches = re.findall(
            pattern,
            expected_prompt
        )

        normalized = expected_prompt

        for var in matches:

            value = context.variables.get(var, "")

            normalized = normalized.replace(
                "{$" + var + "}",
                value
            )

        return {
            "normalized_expected": normalized,
            "success": True
        }


# =========================================================
# NUMBER TAG
# =========================================================

class NumberTag(BaseTag):

    NUMBER_WORDS = {
        "zero", "one", "two", "three", "four", "five",
        "six", "seven", "eight", "nine", "ten",
        "eleven", "twelve", "thirteen", "fourteen",
        "fifteen", "sixteen", "seventeen", "eighteen",
        "nineteen", "twenty", "thirty", "forty",
        "fifty", "sixty", "seventy", "eighty",
        "ninety", "hundred", "thousand",
        "million", "billion",
        "and", "point",
        "minus", "negative"
    }

    def is_number_text(self, text):

        text = text.lower().strip()

        # Numeric forms:
        # 123
        # -123
        # +123
        # 1,234
        # -1,234.56

        if re.fullmatch(
            r"[+-]?[\d,]+(\.\d+)?",
            text
        ):
            return True

        words = text.split()

        if not words:
            return False

        return all(
            word in self.NUMBER_WORDS
            for word in words
        )

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{number\}"

        match = re.search(
            pattern,
            expected_prompt,
            re.IGNORECASE
        )

        if not match:
            return {
                "normalized_expected": expected_prompt,
                "success": False
            }

        before_text = (
            expected_prompt[:match.start()]
            .strip()
        )

        after_text = (
            expected_prompt[match.end():]
            .strip()
        )

        actual_text = actual_prompt.strip()

        number_text = actual_text

        # Remove prefix
        if (
            before_text and
            actual_text.lower().startswith(
                before_text.lower()
            )
        ):
            number_text = actual_text[
                len(before_text):
            ].strip()

        # Remove suffix
        if (
            after_text and
            number_text.lower().endswith(
                after_text.lower()
            )
        ):
            number_text = number_text[
                :-len(after_text)
            ].strip()

        valid = self.is_number_text(
            number_text
        )

        if valid:
            normalized = re.sub(
                pattern,
                number_text,
                expected_prompt,
                flags=re.IGNORECASE
            )

            return {
                "normalized_expected": normalized,
                "success": True
            }

        return {
            "normalized_expected": expected_prompt,
            "success": False
        }

        # normalized = re.sub(
        #     pattern,
        #     number_text,
        #     expected_prompt,
        #     flags=re.IGNORECASE
        # )

        # return {
        #     "normalized_expected": normalized,
        #     "success": valid
        # }

# =========================================================
# DATE TAG
# =========================================================

class DateTag(BaseTag):

    def parse_date(self, text):

        return dateparser.parse(
            text,
            settings={
                "PREFER_DATES_FROM": "future",
                "RETURN_AS_TIMEZONE_AWARE": False
            }
        )

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{date\}"

        match = re.search(
            pattern,
            expected_prompt,
            re.IGNORECASE
        )

        if not match:
            return {
                "normalized_expected": expected_prompt,
                "success": False
            }

        before_text = expected_prompt[:match.start()].strip()
        after_text = expected_prompt[match.end():].strip()

        candidate = actual_prompt.strip()

        # Remove expected prefix
        if (
            before_text and
            candidate.lower().startswith(
                before_text.lower()
            )
        ):
            candidate = candidate[
                len(before_text):
            ].strip()

        # Remove expected suffix
        if (
            after_text and
            candidate.lower().endswith(
                after_text.lower()
            )
        ):
            candidate = candidate[
                :-len(after_text)
            ].strip()

        parsed_date = self.parse_date(candidate)

        if parsed_date is None:
            return {
                "normalized_expected": expected_prompt,
                "success": False
            }

        # Canonical form for matching/reporting
        canonical_date = parsed_date.strftime(
            "%Y-%m-%d"
        )

        normalized = re.sub(
            pattern,
            candidate,
            expected_prompt,
            flags=re.IGNORECASE
        )

        return {
            "normalized_expected": normalized,
            "success": True,
            "parsed_date": canonical_date
        }

# class DateTag(BaseTag):

#     def is_valid_date(self, text):

#         text = text.strip()

#         parsed = dateparser.parse(
#             text,
#             settings={
#                 "PREFER_DAY_OF_MONTH": "current"
#             }
#         )

#         return parsed is not None

#     def process(
#         self,
#         tag_text,
#         expected_prompt,
#         actual_prompt,
#         context
#     ):

#         pattern = r"\{date\}"

#         match = re.search(
#             pattern,
#             expected_prompt,
#             re.IGNORECASE
#         )

#         if not match:
#             return {
#                 "normalized_expected": expected_prompt,
#                 "success": False
#             }

#         before = expected_prompt[:match.start()].strip()
#         after = expected_prompt[match.end():].strip()

#         candidate = actual_prompt.strip()

#         if (
#             before and
#             candidate.lower().startswith(before.lower())
#         ):
#             candidate = candidate[len(before):].strip()

#         if (
#             after and
#             candidate.lower().endswith(after.lower())
#         ):
#             candidate = candidate[:-len(after)].strip()

#         valid = self.is_valid_date(candidate)

#         if not valid:
#             return {
#                 "normalized_expected": expected_prompt,
#                 "success": False
#             }

#         normalized = re.sub(
#             pattern,
#             candidate,
#             expected_prompt,
#             flags=re.IGNORECASE
#         )

#         return {
#             "normalized_expected": normalized,
#             "success": True
#         }

# =========================================================
# TIME TAG
# =========================================================

class TimeTag(BaseTag):

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        current_time = datetime.now().strftime("%H:%M")

        normalized = re.sub(
            r"\{time\}",
            current_time,
            expected_prompt,
            flags=re.IGNORECASE
        )

        return {
            "normalized_expected": normalized,
            "success": True
        }


# =========================================================
# LANGUAGE TAG
# =========================================================

class LanguageTag(BaseTag):

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{language\s+(.+?)\}"

        match = re.search(
            pattern,
            tag_text,
            re.IGNORECASE
        )

        if match:

            context.settings[
                "language"
            ] = match.group(1).strip()

        normalized = re.sub(
            pattern,
            "",
            expected_prompt,
            flags=re.IGNORECASE
        )

        return {
            "normalized_expected": normalized.strip(),
            "success": True
        }


# =========================================================
# VOICE TAG
# =========================================================

class VoiceTag(BaseTag):

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{voice\s+(.+?)\}"

        match = re.search(
            pattern,
            tag_text,
            re.IGNORECASE
        )

        if match:

            context.settings[
                "voice"
            ] = match.group(1).strip()

        normalized = re.sub(
            pattern,
            "",
            expected_prompt,
            flags=re.IGNORECASE
        )

        return {
            "normalized_expected": normalized.strip(),
            "success": True
        }


# =========================================================
# IGNORE TAG
# =========================================================
    
class IgnoreTag(BaseTag):

    def similarity(self, a, b):

        return SequenceMatcher(
            None,
            a.lower(),
            b.lower()
        ).ratio() * 100

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{ignore\}"

        match = re.search(
            pattern,
            expected_prompt,
            re.IGNORECASE
        )

        if not match:

            return {
                "normalized_expected": expected_prompt,
                "success": False
            }

        # Text BEFORE {Ignore}
        expected_before = (
            expected_prompt[:match.start()]
            .strip()
        )

        actual_prefix = (
            actual_prompt[:len(expected_before)]
            .strip()
        )

        percent = self.similarity(
            expected_before,
            actual_prefix
        )

        success = percent >= 80

        return {
            "normalized_expected": expected_before,
            "success": success,
            "force_match": success,
            "match_percent": 100 if success else percent
        }
    
# =========================================================
# WILDCARD TAG
# =========================================================
    
class WildcardTag(BaseTag):

    def similarity(self, a, b):

        return SequenceMatcher(
            None,
            a.lower(),
            b.lower()
        ).ratio() * 100

    def process(
        self,
        tag_text,
        expected_prompt,
        actual_prompt,
        context
    ):

        pattern = r"\{ignore\}"

        match = re.search(
            pattern,
            expected_prompt,
            re.IGNORECASE
        )

        if not match:

            return {
                "normalized_expected": expected_prompt,
                "success": False
            }

        # Text BEFORE {Ignore}
        expected_before = (
            expected_prompt[:match.start()]
            .strip()
        )

        actual_prefix = (
            actual_prompt[:len(expected_before)]
            .strip()
        )

        percent = self.similarity(
            expected_before,
            actual_prefix
        )

        success = percent >= 80

        return {
            "normalized_expected": expected_before,
            "success": success,
            "force_match": success,
            "match_percent": 100 if success else percent
        }
# =========================================================
# PROMPT ENGINE
# =========================================================

class PromptEngine:

    def __init__(self):

        self.context = Context()

        self.handlers = {
            "digits": DigitsTag(),
            "choice": ChoiceTag(),
            "variable": VariableTag(),
            "number": NumberTag(),
            "date": DateTag(),
            "time": TimeTag(),
            "language": LanguageTag(),
            "voice": VoiceTag(),
            "ignore": IgnoreTag(),
            "wildcard": WildcardTag()
        }

    def similarity(self, a, b):

        return round(
            SequenceMatcher(
                None,
                a.lower(),
                b.lower()
            ).ratio() * 100,
            2
        )

    def extract_tags(self, text):

        return re.findall(
            r"\{.*?\}",
            text
        )

    def get_handler(self, tag):

        clean = tag.lower()

        print("Tag Detected: ", clean)

        if clean.startswith("{digits"):
            return self.handlers["digits"]

        if clean.startswith("{choice"):
            return self.handlers["choice"]

        if clean.startswith("{$"):
            return self.handlers["variable"]

        if clean.startswith("{number"):
            return self.handlers["number"]

        if clean.startswith("{date"):
            return self.handlers["date"]

        if clean.startswith("{time"):
            return self.handlers["time"]

        if clean.startswith("{language"):
            return self.handlers["language"]

        if clean.startswith("{voice"):
            return self.handlers["voice"]

        if clean.startswith("{ignore"):
            return self.handlers["ignore"]
        
        if clean.startswith("{wildcard") or clean.startswith("{*"):
            return self.handlers["wildcard"]
        

        return None

    def process(
        self,
        expected_prompt,
        actual_prompt,
        threshold=80
    ):

        force_match = False
        normalized = expected_prompt

        tags = self.extract_tags(
            expected_prompt
        )

        all_success = True

        for tag in tags:

            handler = self.get_handler(tag)

            if not handler:
                continue

            result = handler.process(
                tag,
                normalized,
                actual_prompt,
                self.context
            )

            if result.get("force_match"):
                force_match = True

            normalized = result[
                "normalized_expected"
            ]

            if not result["success"]:
                all_success = False

        match_percent = self.similarity(
            normalized,
            actual_prompt
        )

        if force_match:
            matched = True
            match_percent = 100
        else:
            matched = (
                all_success and
                match_percent >= threshold
            )

        return {
            "matched": matched,
            "match_percent": match_percent,
            "normalized_expected": normalized,
            "actual_prompt": actual_prompt,
            "variables": self.context.variables,
            "settings": self.context.settings
        }


# =========================================================
# MAIN TEST
# =========================================================

if __name__ == "__main__":

    engine = PromptEngine()

    expected_prompt = input(
        "Enter expected prompt:\n"
    )

    actual_prompt = input(
        "\nEnter actual spoken prompt:\n"
    )

    result = engine.process(
        expected_prompt,
        actual_prompt
    )

    print("\n==========================")
    print("MATCH RESULT")
    print("==========================")

    for key, value in result.items():

        print(f"{key}: {value}")
