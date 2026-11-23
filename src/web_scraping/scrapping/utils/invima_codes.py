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
    """
    Unify dash variants and spaces around hyphens: '2024DM \u2013 0028402' -> '2024DM-0028402'.

    Parameters
    ----------
    text : str
        The string to be normalized.

    Returns
    -------
    str
        The normalized string.
    """

    text = text.translate(_DASHES)
    return _SPACED_HYPHEN.sub("-", text)


def extract_invima_codes(text: str) -> list[str]:
    """
    Search invima codes inside text.

    Parameters
    ----------
    text : str
        The text in which the invima codes will be searched for.

    Returns
    -------
    list[str]
        List of string with the founded codes.
    """

    text = normalize(text)
    found = [m.group("code") for m in STRUCTURED.finditer(text)]
    found += [m.group("code") for m in LEGACY.finditer(text)]
    return list(dict.fromkeys(code.upper() for code in found))


def classify(code: str) -> str:
    """"
    Classify an invima code into its possible categories

    Parameters
    ----------
    code : str
        An invima code.

    Returns
    -------
    str
        The invima code's category or group. e.g. Medicamentos (M), Dispositivos medicos (DM)
    """

    code = code.upper()
    for pattern, segment in _SEGMENTS:
        if pattern.match(code):
            return segment
    return "legacy_or_unknown"