import re

def clean_text(text):
    """Lowercases and strips whitespace from input."""
    return text.strip().lower()

def extract_numbers(text):
    """Returns a list of all integers found in a string."""
    return [int(n) for n in re.findall(r'\d+', text)]

def is_yes(text):
    """Checks if the user input implies 'yes'."""
    return text.lower() in ["yes", "y", "yeah", "yep", "sure"]

def is_no(text):
    """Checks if the user input implies 'no'."""
    return text.lower() in ["no", "n", "nope", "not now"]