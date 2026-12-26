"""Fixed lexical tokens for the development codec, independent of any dataset."""

from functools import lru_cache
import re

from .algebra import catalog, render
from .worlds import PEOPLE, PROJECTS, SCHEMAS
from ..ascii_school.move_dialogue import WORDS

WIDTH = 128
LABEL = 4096
PATTERN = re.compile(r"[a-zA-Z_]+|[0-9]+|[^\s\w]")
SPECIAL = ("<pad>", "<ask>", "<question_end>", "<call>", "<execute>", "<result>",
           "<result_end>", "<answer>", "<stop>", "<hidden>")
LEXICAL = """
schema show text of event what did say who wrote give actor count events after time
how many later than session or from mia latest in was last said entries belong to
join parent preceding linked largest most messages by one at spoke search mention
find newest message mentioning current port applies now read id then its for follow
else if is empty use otherwise repeat without memory echo directly first when start
ok ready done choice restart reply tool set unknown invalid Delta . ?
"""


def vocabulary():
    keys = set(PATTERN.findall(LEXICAL)) | set(PEOPLE+PROJECTS)
    keys.update(map(str, range(100)))
    keys.update(map(str, range(8000, 8016)))
    for i, schema in enumerate(SCHEMAS):
        keys.update(schema)
        for book in catalog(i)[1].values():
            for command in book:
                keys.update(PATTERN.findall(command))
    # Keep the document separator at the ID used by the original TextModel.
    words = list(WORDS)+["<doc>"]+list(SPECIAL)
    words += sorted(keys-set(words))
    if len(set(words)) != len(words) or len(words) > LABEL:
        raise ValueError("Vocabulary overflow")
    return words


LEX = vocabulary()
IDS = {v: i for i, v in enumerate(LEX)}
PAD = IDS["<pad>"]
ENDS = [IDS[x] for x in ("<question_end>", "<execute>", "<result_end>", "<stop>")]


@lru_cache(maxsize=8192)
def units(text):
    return tuple(IDS[t] for t in PATTERN.findall(text))


@lru_cache(maxsize=16)
def commands(schema, mode):
    choices = catalog(schema)[1][mode]
    table = {units(text): text for text in choices}
    if len(table) != len(choices):
        raise ValueError("Two plans have the same tokenization")
    return table


def prompt(task):
    return [IDS["<ask>"], *units(task.prompt), IDS["<question_end>"]]


def observe(value):
    return [IDS["<result>"], *units(value), IDS["<result_end>"]]


def packed(trace, mode, intervention="clean", wrong=None):
    """Bit 12 marks policy targets. No question or observation contributes to loss."""
    row = prompt(trace.task)
    for i, (action, value) in enumerate(trace.steps):
        text = render(action, mode, trace.schema)
        request = [IDS["<call>"], *units(text), IDS["<execute>"]]
        row.extend(k+LABEL for k in request)
        if intervention == "blind":
            row.extend([IDS["<result>"], IDS["<hidden>"], IDS["<result_end>"]])
        elif intervention == "shift":
            row.extend(observe(wrong[i]))
        elif intervention == "clean":
            row.extend(observe(value))
        else:
            raise ValueError("Unknown intervention")
    row.extend(k+LABEL for k in [IDS["<answer>"], *units(trace.answer), IDS["<stop>"]])
    if not 1 <= len(row) <= WIDTH:
        raise ValueError(f"Cannot truncate a trajectory of length {len(row)}")
    return row
