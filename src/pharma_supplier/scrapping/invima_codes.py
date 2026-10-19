"""Extract INVIMA sanitary registration codes from free text (product pages, labels...).

Structures seen in official INVIMA resolutions and forms:

    2024M-0021271      medicamentos             year + type letters + number
    2024DM-0028402     dispositivos medicos
    2024L-0012958      bebidas alcoholicas
    SD2024-0004715     suplementos dietarios    prefix + year + number
    PFT2024-0001430    fitoterapeuticos (PFT tradicional, PFM medicamento)
    NSOC09875-21CO     cosmeticos (NSO)
    RSA-0029524-2024   alimentos (current format)
    ...any of them may end in -R1, -R2 (renewals)
    M-012345, L-004710 legacy format, only trusted right after the word INVIMA
"""
import re

STRUCTURED = re.compile(
    r"""
    (?<![A-Z0-9])                         # don't start in the middle of a token
    (?P<code>
        (?:
            \d{4}[A-Z]{1,3}-\d{4,8}       # 2024M-0021271 / 2024DM-0028402 / 2024L-0012958
          | [A-Z]{2,4}\d{4}-\d{4,8}       # SD2024-0004715 / PFT2024-0001430
          | NSO[A-Z]\d{5}-\d{2}[A-Z]{2}   # NSOC09875-21CO
          | [A-Z]{3}-\d{4,8}-\d{4}        # RSA-0029524-2024
        )
        (?:-R\d{1,2})?                    # renewal suffix
    )
    (?![A-Z0-9])                          # don't end in the middle of a token
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Too generic to trust on its own (could match SKUs), so it needs the INVIMA anchor.
LEGACY = re.compile(
    r"""
    INVIMA \s* [:.\-]? \s*
    (?P<code>[A-Z]{1,2}-\d{5,7}(?:-R\d{1,2})?)
    (?![A-Z0-9])
    """,
    re.IGNORECASE | re.VERBOSE,
)

_DASHES = str.maketrans({"\u2013": "-", "\u2014": "-", "\u2010": "-", "\u2011": "-", "\u2212": "-"})
_SPACED_HYPHEN = re.compile(r"(?<=[A-Za-z0-9])\s*-\s*(?=[A-Za-z0-9])")

_SEGMENTS = [
    (re.compile(r"^\d{4}DM-"), "medical_device"),
    (re.compile(r"^\d{4}M-"), "medicine"),
    (re.compile(r"^\d{4}L-"), "alcoholic_beverage"),
    (re.compile(r"^SD\d{4}-"), "dietary_supplement"),
    (re.compile(r"^PF[TM]\d{4}-"), "phytotherapeutic"),
    (re.compile(r"^NSO"), "cosmetic_nso"),
    (re.compile(r"^[RPN]SA-"), "food"),
]


def normalize(text: str) -> str:
    """Unify dash variants and spaces around hyphens: '2024DM \u2013 0028402' -> '2024DM-0028402'."""
    text = text.translate(_DASHES)
    return _SPACED_HYPHEN.sub("-", text)


def extract_invima_codes(text: str) -> list[str]:
    """Unique, upper-cased codes in order of appearance."""
    text = normalize(text)
    found = [m.group("code") for m in STRUCTURED.finditer(text)]
    found += [m.group("code") for m in LEGACY.finditer(text)]
    return list(dict.fromkeys(code.upper() for code in found))


def classify(code: str) -> str:
    code = code.upper()
    for pattern, segment in _SEGMENTS:
        if pattern.match(code):
            return segment
    return "legacy_or_unknown"


if __name__ == "__main__":
    # Codes taken from real INVIMA resolutions
    positives = {
        "Registro sanitario INVIMA 2024DM-0028402": "2024DM-0028402",
        "INVIMA 2024M-0021271": "2024M-0021271",
        "INVIMA 2013L-0006798": "2013L-0006798",
        "Reg. SD2024-0004715.": "SD2024-0004715",
        "SD2024-0001725-R1": "SD2024-0001725-R1",
        "PFT2024-0001430-R1": "PFT2024-0001430-R1",
        "PFM2010-0001618": "PFM2010-0001618",
        "Notificaci\u00f3n NSOC09875-21CO": "NSOC09875-21CO",
        "RSA-0029524-2024": "RSA-0029524-2024",
        "invima 2024dm \u2013 0028402": "2024DM-0028402",   # lowercase + en dash + spaces
        "INVIMA M-012345": "M-012345",                     # legacy, anchored
        "INVIMA: L-004710": "L-004710",
    }
    negatives = ["2024-10-19", "SKU-12345", "Tel 310 555-1234", "ABC123", "Lote A2024-1"]

    for text, expected in positives.items():
        got = extract_invima_codes(text)
        assert got == [expected], (text, got)
    for text in negatives:
        assert extract_invima_codes(text) == [], (text, extract_invima_codes(text))

    for code in ("2024DM-0028402", "SD2024-0004715-R1", "NSOC09875-21CO", "RSA-0029524-2024", "INVIMA 2024M-0021271"):
        print(f"{code:22} -> {classify(code)}")
    print("All tests passed")
