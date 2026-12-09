import re

_PARAGRAPH_BREAK = re.compile(r"\n\s*\n")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def chunk_text(text: str, max_chars: int = 800, overlap: int = 100) -> list[str]:
    """Split text into chunks of at most max_chars, preferring paragraph then sentence breaks.

    Consecutive chunks of a long paragraph share `overlap` characters of context.
    """
    if max_chars <= overlap:
        raise ValueError("max_chars must be larger than overlap")
    pieces: list[str] = []
    for para in _PARAGRAPH_BREAK.split(text.strip()):
        para = para.strip()
        if not para:
            continue
        pieces.extend(_split_long(para, max_chars, overlap))

    chunks: list[str] = []
    current = ""
    for piece in pieces:
        if current and len(current) + len(piece) + 2 > max_chars:
            chunks.append(current)
            current = piece
        else:
            current = f"{current}\n\n{piece}" if current else piece
    if current:
        chunks.append(current)
    return chunks


def _split_long(para: str, max_chars: int, overlap: int) -> list[str]:
    if len(para) <= max_chars:
        return [para]
    out: list[str] = []
    current = ""
    for sentence in _SENTENCE_END.split(para):
        while len(sentence) > max_chars:  # no sentence breaks: hard split with overlap
            if current:
                out.append(current)
                current = ""
            out.append(sentence[:max_chars])
            sentence = sentence[max_chars - overlap :]
        if current and len(current) + len(sentence) + 1 > max_chars:
            out.append(current)
            current = current[-overlap:].lstrip() + " " + sentence if overlap else sentence
            if len(current) > max_chars:
                current = sentence
        else:
            current = f"{current} {sentence}" if current else sentence
    if current:
        out.append(current)
    return out
