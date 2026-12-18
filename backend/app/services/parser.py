"""Split raw syllabus text into an ordered, de-duplicated list of topics.

Syllabus formatting is wildly inconsistent: numbered lists, bullets, week
headers, and plain paragraphs all appear in the wild. The parser is deliberately
forgiving, but it must never invent topics or silently drop content, because a
missing topic means a missing slide.
"""

from __future__ import annotations

import re

# Words that end an enumerator ("Week 3:", "Chapter 2 - Methods"). One list
# feeds both the plain and dotted-number branches. "Chapter" and "Lecture" were
# missing, so those titles kept their prefix ("Lecture 2: Arrays") while
# "Week 2: Arrays" lost it. "Section" was in the heading rule but not here, so a
# bare "Section 1" line was noise while "Section 1: Intro" kept its prefix.
_HEADER_WORDS = r"week|module|unit|lesson|session|day|class|part|section|chapter|lecture"

# "topic" is an enumerator word but not a heading word: a topic can be named
# "Topic 1", and treating that as a heading dropped it from the deck.
_ENUMERATOR_HEADER_WORDS = rf"{_HEADER_WORDS}|topic"

# Lines that are structural noise rather than teachable topics. This list is
# deliberately narrower than _HEADER_WORDS because it also runs on a topic that
# survived enumerator stripping: a word here drops a topic literally named that,
# and "1. Chapter 1" is a topic ("Vague, terse topic names", TC-03), not a
# heading.
_STRUCTURAL_PATTERNS = [
    # Possessive quantifiers: adjacent whitespace runs separated only by an
    # optional digit group backtrack quadratically, so one crafted syllabus
    # line ("week" + thousands of spaces + a letter) can stall the parser. The
    # possessive form accepts the same headings without backtracking.
    re.compile(r"^(week|module|unit|lesson|session|day|class|part|section)\s*+\d*+\s*+[:.\-–]?\s*+$", re.I),
    re.compile(r"^(syllabus|course|outline|schedule|topics?|contents?|overview)\s*+[:.\-–]?\s*+$", re.I),
    re.compile(r"^[\s\-–—=*_#|]+$"),
]

# A bare section number ("1", "1.1", "1.1.") is a heading, not a topic. This
# only holds for a whole line: on "1. 1984" the "1984" left after the "1."
# enumerator is stripped is the topic, so the rule must not be re-applied to it.
_BARE_NUMBER = re.compile(r"^\d+(?:\.\d+)*[.)]?$")

_NOISE_PATTERNS = [*_STRUCTURAL_PATTERNS, _BARE_NUMBER]

# Ends an enumerator: a closing parenthesis or colon, a dot that is not the
# start of another number, or a whitespace-delimited dash. The dot guard is what
# keeps "1.1" intact: without it the engine matches "1" plus "." and leaves the
# trailing digit in the topic ("1 Mitosis" instead of "Mitosis").
# A run of dot/paren/colon characters is consumed together so the "1.)" style
# (dot then parenthesis) does not leave a stray ")" in the topic ("1.) Mitosis"
# used to yield ") Mitosis").
_ENUM_TAIL = r"(?:\s*[.):]+\s*|\s*\.(?!\d)\s*|\s+[-–—]\s+)"

# Leading enumerators: "1.", "1)", "1.1", "Week 3:", "a)".
# A dash separates the enumerator only when it is whitespace-delimited
# ("A - Introduction", "1 - Foundations"). Without that rule a single leading
# letter or digit followed by a hyphen is eaten from real topics such as
# "X-ray crystallography", "e-learning", "B-tree indexes", or "3-D printing".
# A plain number only terminates on punctuation, so "1 Introduction" and
# "C programming" keep their leading token; a dotted number may also terminate
# on whitespace, because "1.1 Mitosis" is unambiguously an enumerator.
# A header word followed by a dotted number takes the same whitespace
# terminator, so "Unit 1.1 Foundations" strips whole. Without it the header
# branch backtracked to the plain-number form, matched only "Unit 1.", and left
# the trailing digit as the topic ("1 Foundations").
# A single letter is only an enumerator when its dot is not followed by another
# letter. "A. Introduction" is an enumerator, but the dot in "U.S. history" or
# "e.g. how TCP works" is part of the word, so eating the leading letter would
# corrupt the topic into "S. history".
# A capitalised single letter followed by a dot and a lowercase word is also
# part of the word, not an enumerator: "E. coli", "C. elegans", "H. pylori" are
# genus abbreviations, and "X.509" is a standard name. Treating them as
# enumerators dropped the first letter and produced "coli", "elegans",
# "509 certificates". A real single-letter enumerator is followed by a
# capitalised word ("A. Introduction"), so the lowercase continuation is the
# signal that distinguishes the two.
#
# A Roman-numeral list ("I.", "II.", "III.") is a numbered list, but only the
# one-character form matched the single-letter rule above: "I. Introduction"
# stripped while "II. Methods" did not, so one deck carried topics "Methods" and
# "II. Methods". The numeral is matched in canonical form and must be at least
# two characters, because the single-letter branch already covers "I", "V", and
# "X". It inherits the same lowercase guard as a single letter, so an
# abbreviation such as "CIV. law" or "MIX. audio" is not eaten as an
# enumerator.
_ROMAN_NUMERAL = (
    r"(?=[IVXLCDM]{2,})M{0,4}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})"
)
_ENUMERATOR = re.compile(
    rf"^\s*(?:"
    rf"(?:{_ENUMERATOR_HEADER_WORDS})\s*\d+(?:\.\d+)+(?:" + _ENUM_TAIL + rf"|\s+)"
    rf"|(?:{_ENUMERATOR_HEADER_WORDS})\s*\d+" + _ENUM_TAIL +
    r"|\d+(?:\.\d+)+(?:" + _ENUM_TAIL + r"|\s+)"
    r"|\d+(?!\.\d)" + _ENUM_TAIL +
    r"|(?!(?-i:[IVXLCDM]{2,}\.\s*[a-z0-9]))" + _ROMAN_NUMERAL + _ENUM_TAIL +
    r"|(?!(?-i:[A-Z]\.\s*[a-z0-9]))[a-zA-Z](?![.][A-Za-z])" + _ENUM_TAIL +
    r")",
    re.I,
)

_BULLET = re.compile(r"^\s*[-•*·‣▪]\s+")

# Invisible formatting characters that are not whitespace. U+FEFF is the BOM,
# U+200B the zero-width space, U+2060 the word joiner.
_ZERO_WIDTH = {ord(char): None for char in ("\ufeff", "\u200b", "\u2060")}

# A syllabus pasted from Markdown keeps its decoration: "## Week 1: Foundations"
# reached the deck as a slide title with the hashes in it, and "**Week 1**"
# kept its asterisks. Only ATX heading markers followed by a space are dropped,
# so a topic that legitimately contains "#" ("C# basics") is untouched, and only
# balanced "**...**" spans are unwrapped, so "**kwargs" survives.
_ATX_HEADING = re.compile(r"^\s*#{1,6}\s+")

# Every balanced bold span, not just a span around the whole line: a line with
# two spans ("**Intro** and **Body**") kept both pairs of asterisks, and a span
# that started mid-line ("C++ **templates**") was never unwrapped at all. A
# delimiter glued to a word character is not a delimiter, which is what keeps
# the unpaired "**kwargs" intact. The content may not contain "**", so an
# unpaired opener cannot reach past a later span to close itself.
_BOLD = re.compile(r"(?<!\w)\*\*((?:(?!\*\*).)+?)\*\*(?!\w)")


def _strip_bold(line: str) -> str:
    """Unwrap every balanced bold span, leaving "**kwargs" and "C#" alone."""
    return _BOLD.sub(r"\1", line)


def _is_noise(line: str) -> bool:
    return any(pattern.match(line) for pattern in _NOISE_PATTERNS)


def _is_topic_noise(topic: str) -> bool:
    """Structural noise that still applies after an enumerator is removed.

    The bare-number heading rule is deliberately excluded. On a numbered line
    like "1. 1984" the remaining number is the topic, and applying the heading
    rule again silently dropped it (and a list of year topics parsed to nothing).
    """
    return any(pattern.match(topic) for pattern in _STRUCTURAL_PATTERNS)


def _strip_enumerator(line: str) -> str:
    cleaned = _BULLET.sub("", line)
    # The heading marker goes before the enumerator so "## 1. Topic" strips
    # whole; bold is unwrapped after it so "1. **Topic**" does too.
    cleaned = _ATX_HEADING.sub("", cleaned)
    cleaned = _ENUMERATOR.sub("", cleaned).strip()
    cleaned = _strip_bold(cleaned)
    # Trailing punctuation is enumerator residue ("Algebra." -> "Algebra").
    cleaned = cleaned.rstrip(" \t-–—:.")
    # Leading whitespace, dashes, and colons are residue too, but a dot is only
    # residue when it is not glued to a word: ".NET" and ".env" are part of the
    # topic, while ". Introduction" and "..." are not.
    cleaned = re.sub(r"^[\s\-–—:]+", "", cleaned)
    if cleaned.startswith(".") and not cleaned[1:2].isalnum():
        cleaned = re.sub(r"^\.+[\s\-–—:]*", "", cleaned)
    return cleaned.strip()


# Past this length a line is prose, not a list: splitting it on ';' or '|'
# would invent topics, so the split is skipped.
_MAX_CHUNKED_LINE = 400


def _split_chunks(line: str) -> list[str]:
    """Split on ';' or '|', absorbing whitespace adjacent to the separators.

    Replaces ``re.split(r"\\s*[;|]\\s*", line)``, which backtracks quadratically
    on a line full of separators (S8786). Whitespace at the ends of the line is
    kept, exactly as the pattern kept it: ``_ENUMERATOR`` needs a trailing space
    to recognise "1 - " as an enumerator, so stripping every chunk changes
    which lines are topics.
    """
    pieces = line.replace("|", ";").split(";")
    last = len(pieces) - 1
    chunks: list[str] = []
    for index, piece in enumerate(pieces):
        if index > 0:
            piece = piece.lstrip()
        if index < last:
            piece = piece.rstrip()
        chunks.append(piece)
    return chunks


def _line_topics(line: str) -> list[str]:
    """Return the topics on one non-noise line."""
    chunks = _split_chunks(line) if len(line) < _MAX_CHUNKED_LINE else [line]
    topics: list[str] = []
    for chunk in chunks:
        topic = _strip_enumerator(chunk)
        topic = re.sub(r"\s{2,}", " ", topic).strip()
        # A chunk that strips to pure punctuation (")", ".", ":") is enumerator
        # residue. It is not a topic. A single alphanumeric character is: "1. C",
        # "2. R", and "a" are real course topics, and dropping them silently
        # removes a slide.
        if not any(char.isalnum() for char in topic) or _is_topic_noise(topic):
            continue
        topics.append(topic)
    return topics


def _dedupe(topics: list[str], max_topics: int) -> list[str]:
    """Drop case-insensitive duplicates, keeping first-seen order, then cap."""
    seen: set[str] = set()
    unique: list[str] = []
    for topic in topics:
        key = topic.casefold()
        if key in seen:
            continue
        seen.add(key)
        unique.append(topic)
        if len(unique) >= max_topics:
            break
    return unique


def parse_topics(raw_text: str, *, max_topics: int = 40) -> list[str]:
    """Return the ordered list of unique topics found in ``raw_text``.

    Empty input yields an empty list so the caller can return a clear 422.
    Lines that are only structural noise are dropped. Topics are de-duplicated
    case-insensitively while preserving first-seen order. The ``max_topics`` cap
    is applied last so the caller controls truncation explicitly.
    """

    # Zero-width characters are invisible but are not whitespace, so they stop
    # the leading enumerator from matching ("1.\u200b Mitosis" parsed as
    # "\u200b Mitosis") and let two visually identical topics survive
    # de-duplication ("Mitosis" and "Mit\u200bosis"). A syllabus pasted from a
    # web page or document often carries them. Strip them before anything else,
    # including the empty-input check, so an invisible-only paste is rejected
    # instead of becoming a topic of its own. U+200C and U+200D are left alone:
    # they are meaningful in some scripts and in emoji sequences.
    raw_text = raw_text.translate(_ZERO_WIDTH)

    if not raw_text.strip():
        return []

    candidates: list[str] = []
    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line or _is_noise(line):
            continue
        candidates.extend(_line_topics(line))

    return _dedupe(candidates, max_topics)
