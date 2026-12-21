"""Prompt builders.

Untrusted text (the reader's ``extra_request``, and catalog text such as titles and
descriptions) is only ever placed inside a tagged data block as JSON. ``<`` and ``>`` are
JSON-escaped (``\\u003c`` / ``\\u003e``) so the text can never open or close a tag, and the
system prompt tells the model to treat block contents as data, not instructions.
"""

import json


def to_json(value) -> str:
    text = json.dumps(value, ensure_ascii=False)
    return text.replace("<", "\\u003c").replace(">", "\\u003e")


def data_block(tag: str, body: str) -> str:
    return f"<{tag}>\n{body}\n</{tag}>"
