"""ASCII School. The frozen active tree and the human-readable map share these IDs."""

SKILLS = {
    "primer": "Read a short passage and copy a numbered word",
    "copy": "Copy a line with punctuation or code",
    "equal": "Check whether two strings match exactly",
    "count": "Count matching words",
    "alphabet": "Put words in alphabetical order",
    "math": "Add and subtract within 100",
    "story": "Solve short arithmetic stories",
    "read": "Match a name with the right object and color",
    "repeat": "Continue a repeating pattern",
    "wildcard": "Match one missing character",
    "prefix_suffix": "Find a prefix or suffix",
    "variable": "Trace a variable through assignments",
    "list_item": "Select by position",
    "brackets": "Close nested brackets",
    "path_check": "Follow arrows, detect loops and missing links",
    "revision": "Track a change across chat turns",
    "lookup": "Read a table without calling a tool",
    "needle": "Retrieve an exact value or report a missing key",
    "tool_box": "Choose when to call a tool and handle missing results",
    "tool_pair": "Match two parallel calls with reordered results",
    "weather": "Ask for clarification and use the chosen place",
}
NAME = "ascii-school"
VERSION = 2


def describe():
    return dict(
        name=NAME,
        version=VERSION,
        checker="ascii-exact-v2",
        skills=[dict(id="ascii." + k, title=v) for k, v in SKILLS.items()],
        scoring="All assistant tokens including tool calls and stops must match.",
        status="not_evaluated",
    )
