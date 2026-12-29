"""Small, strict primitives shared by the private story readers. No model access."""
import re

LABEL = re.compile(r"Q[0-9]{2}")


def parse_one(label, reply):
    """Match one exact ID. Keep signs, punctuation and substantive answer text.

    The caller must keep the original reply and report malformed rows. An empty
    answer, second line, second ID or wrong ID must not replace another answer.
    """
    if not LABEL.fullmatch(label):
        raise ValueError("invalid requested ID")
    if not isinstance(reply, str) or not reply.strip():
        raise ValueError("empty response")
    line = reply.strip()
    if len(line.splitlines()) != 1:
        raise ValueError("more than one line")
    match = re.fullmatch(r"(?:\*\*)?" + label + r"(?:\*\*)?[ \t]*:(?:\*\*)?[ \t]*(.+)", line)
    if not match:
        raise ValueError("missing or unexpected ID")
    answer = match[1].strip()
    if not answer or re.search(r"\bQ\d+\b\s*[:：]", answer):
        raise ValueError("empty or multiple answers")
    return answer


def check_view(text, size, limit=2000):
    """Count the complete displayed evidence, with headers and separators."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("empty display requires investigation")
    tokens = size(text)
    if not 0 < tokens <= limit:
        raise ValueError("evidence outside the token budget")
    return tokens
