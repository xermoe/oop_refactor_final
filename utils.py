"""
Shared utility functions for user input and console flow control.
These are module-level helpers with no state; used across the entire application.
"""


def read_int(prompt: str, min_value: int = None, max_value: int = None) -> int:
    """Prompt the user until a valid integer within the optional range is entered."""
    while True:
        try:
            value = int(input(prompt))
            if min_value is not None and value < min_value:
                print(f"Please enter a value >= {min_value}")
                continue
            if max_value is not None and value > max_value:
                print(f"Please enter a value <= {max_value}")
                continue
            return value
        except ValueError:
            print("Please enter a valid integer.")


def read_nonempty(prompt: str) -> str:
    """Prompt the user until a non-empty string is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty.")


def pause() -> None:
    """Wait for the user to press Enter before continuing."""
    input("\nPress Enter to continue...")