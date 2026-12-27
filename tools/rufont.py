"""Encoding used by the Russian fan translation of Judgment.

The translation does not store Cyrillic. Instead, uppercase Latin letters and
Latin-1 accented capitals are drawn as Cyrillic (small-caps) glyphs in the
modified font data/font.judge/en/meta_ot_cond_book.dds. Lowercase Latin stays
real Latin (English names such as "kamurogo", "paradise vr").

Table verified against the font texture and against the text itself.
Case is not distinguished in-game, so we decode to lowercase Cyrillic.
"""

ENCODED_TO_CYR = {
    "A": "а", "D": "б", "B": "в", "F": "г", "G": "д", "E": "е", "É": "ё",
    "W": "ж", "Z": "з", "N": "и", "À": "й", "K": "к", "Ä": "л", "M": "м",
    "H": "н", "O": "о", "Q": "п", "P": "р", "C": "с", "T": "т", "Y": "у",
    "Á": "ф", "X": "х", "U": "ц", "S": "ч", "Â": "ш", "Ã": "щ", "Ç": "ъ",
    "Ô": "ы", "È": "ь", "Ñ": "э", "Ò": "ю", "Ó": "я",
    # Glyphs present in the font but unused by talk.bin (duplicates of я / э)
    "R": "я", "V": "э",
}
# Font glyphs for I, J and L stay Latin-looking; keep them as-is.

CYR_TO_ENCODED = {v: k for k, v in ENCODED_TO_CYR.items() if k not in ("R", "V")}

_DEC = str.maketrans(ENCODED_TO_CYR)
_ENC = str.maketrans({**CYR_TO_ENCODED, **{k.upper(): v for k, v in CYR_TO_ENCODED.items()}})


_TAG = __import__("re").compile(r"(<[^<>\n]*>)")


def decode(s: str) -> str:
    """Game-encoded string -> readable Russian (lowercase Cyrillic).

    Markup tags such as <Sign:1> or <color=#00e6f0> are left untouched:
    their Latin capitals are part of the tag, not encoded Cyrillic.
    """
    return "".join(p if i % 2 else p.translate(_DEC) for i, p in enumerate(_TAG.split(s)))


def encode(s: str) -> str:
    """Readable Russian -> game encoding (for future patching stages)."""
    return s.translate(_ENC)
