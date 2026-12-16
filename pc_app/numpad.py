"""Numpad overlay: maps the 3x4 key grid to PC numpad keys.

The physical grid characters (protocol.KEY_MATRIX) never change.  While
Numpad mode is active the UI and key handler translate each grid character to
one of these entries; user profiles/bindings stay untouched.

Layout (3 rows x 4 columns, operators in the right column):
    7  8  9  -
    4  5  6  +
    1  2  3  Enter
Num0 is on E2 switch and on long-press of the Num1 key (grid char "9").
"""

# grid char -> (display label, action code, secondary badge)
LAYOUT = {
    "1": ("7", "Num7", ""),
    "2": ("8", "Num8", ""),
    "3": ("9", "Num9", ""),
    "4": ("-", "NumSub", ""),
    "5": ("4", "Num4", ""),
    "6": ("5", "Num5", ""),
    "7": ("6", "Num6", ""),
    "8": ("+", "NumAdd", ""),
    "9": ("1", "Num1", "0"),
    "*": ("2", "Num2", ""),
    "0": ("3", "Num3", ""),
    "#": ("Enter", "NumEnter", ""),
}

# Secondary Num0 sources: E2 switch, long press of the Num1 key.
ZERO_CODE = "Num0"
E2_BADGE = "0"
LONG_PRESS_CHAR = "9"


def entry(char):
    """Return (label, code, badge) for a grid character or None."""
    return LAYOUT.get(char)


def code_for(char):
    item = LAYOUT.get(char)
    return item[1] if item else None


def label_for(code):
    for _char, (label, item_code, _badge) in LAYOUT.items():
        if item_code == code:
            return label
    if code == ZERO_CODE:
        return "0"
    return code or "?"
