import html as html_lib
from urllib.parse import urlsplit
from decimal import Decimal
import json
import re
from collections.abc import Iterator

from pharma_supplier.scrapping.utils import parse_price, clean_url, non_url_text, name_of, deref, lower_keys, clean_text
from pharma_supplier.config import scrape_settings


PRODUCT_TYPES = scrape_settings.PRODUCT_TYPES
ORG_TYPES = scrape_settings.ORG_TYPES

#TODO: Put this in a yaml config file
LDJSON_RE = re.compile(
    r"""<script\b[^>]*\btype\s*=\s*["']?application/ld\+json["']?[^>]*>(.*?)</script\s*>""",
    re.IGNORECASE | re.DOTALL,
    )

#TODO: Put this in a yaml config file
WRAPPERS_RE = re.compile(r"<!--|-->|<!\[CDATA\[|\]\]>|/\*.*?\*/", re.DOTALL)

#TODO: Put this in a yaml config file
REGISTRO_LABEL_RE = re.compile(r"registro|invima|sanitari", re.IGNORECASE)

def has_type(node: dict, wanted: set[str]) -> bool:
    t = node.get("@type")
    types = t if isinstance(t, list) else [t]
    return any(isinstance(x, str) and x.rsplit("/", 1)[-1] in wanted for x in types)


def iter_nodes(data) -> Iterator[dict]:
    """Every dict at the top level, inside lists, and inside @graph."""
    if isinstance(data, list):
        for item in data:
            yield from iter_nodes(item)
    elif isinstance(data, dict):
        yield data
        if "@graph" in data:
            yield from iter_nodes(data["@graph"])


def flatten_offers(offers) -> Iterator[dict]:
    """Offer | [Offer] | AggregateOffer(offers=[...]) -> flat stream of offer dicts."""
    if isinstance(offers, list):
        for offer in offers:
            yield from flatten_offers(offer)
    elif isinstance(offers, dict):
        if offers.get("offers"):
            yield from flatten_offers(offers["offers"])
        yield offers


def product_offers(product: dict) -> Iterator[dict]:
    yield from flatten_offers(product.get("offers"))
    variants = product.get("hasVariant")  # ProductGroup keeps offers on its variants
    if isinstance(variants, list):
        for variant in variants:
            if isinstance(variant, dict):
                yield from flatten_offers(variant.get("offers"))


def offer_price(offer: dict) -> tuple[float | None, str | None]:
    spec = offer.get("priceSpecification")
    specs = spec if isinstance(spec, list) else [spec]
    specs = [s for s in specs if isinstance(s, dict)]

    candidates = [offer.get("price"), offer.get("lowPrice")] + [s.get("price") for s in specs]
    price = next((p for p in map(parse_price, candidates) if p is not None), None)

    currency = offer.get("priceCurrency") or offer.get("currency")
    currency = currency or next((s.get("priceCurrency") for s in specs if s.get("priceCurrency")), None)
    return price, currency if isinstance(currency, str) else None


def normalize_availability(value) -> str | None:
    if isinstance(value, list):
        value = value[0] if value else None
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip().rsplit("/", 1)[-1]  # 'https://schema.org/InStock' -> 'InStock'


def load_json(raw: str):
    raw = WRAPPERS_RE.sub("", raw).strip()
    if not raw:
        return None
    for candidate in (raw, html_lib.unescape(raw)):
        try:
            # strict=False tolerates raw newlines/tabs inside strings, common in CMS output
            return json.loads(candidate, strict=False)
        except json.JSONDecodeError:
            continue
    return None


def registro_from_properties(p: dict, by_id: dict[str, dict]) -> str | None:
    """Value of an additionalProperty named like 'Registro sanitario' / 'INVIMA', if present."""
    props = p.get("additionalproperty")
    for prop in props if isinstance(props, list) else [props]:
        prop = deref(prop, by_id)
        if isinstance(prop, dict):
            label = clean_text(prop.get("name"))
            if label and REGISTRO_LABEL_RE.search(label):
                value = clean_text(prop.get("value"))
                if value:
                    return value
    return None


def build_product(node: dict,
                  offer: dict,
                  price: float,
                  currency,
                  availability,
                  by_id,
                  site_name,
                  page_url
                  ) -> dict:
    p, o = lower_keys(node), lower_keys(offer)

    # url: JSON-LD 'url', else '@id', mainEntityOfPage, the offer's url, productID (when they are URLs)
    url = next(
        (u for u in (clean_url(c, page_url) for c in (
            p.get("url"), p.get("id"), p.get("mainentityofpage"), o.get("url"), p.get("productid")
        )) if u),
        None,
    )

    # sku: 'sku', offer sku, productID, mpn, gtin*, and finally a non-URL '@id' like 'product-77'
    sku = next(
        (s for s in map(non_url_text, (
            p.get("sku"), o.get("sku"), p.get("productid"), p.get("mpn"), o.get("mpn"),
            p.get("gtin13"), p.get("gtin"), p.get("gtin12"), p.get("gtin8"), p.get("gtin14"), p.get("id"),
        )) if s),
        None,
    )

    host = (urlsplit(page_url).hostname or "").removeprefix("www.")
    registro = registro_from_properties(p, by_id)
    description = clean_text(p.get("description"))

    return {
        "price": Decimal(str(price)),
        "currency": currency.strip().upper() if currency else None,
        "availability": availability,
        "in_stock": None if availability is None else availability.lower() == "instock",
        "name": clean_text(p.get("name")) or clean_text(o.get("name")),
        "sku": sku,
        "brand": name_of(p.get("brand"), by_id) or name_of(p.get("manufacturer"), by_id),
        "supplier_name": (
            name_of(o.get("seller"), by_id) or name_of(o.get("offeredby"), by_id) or site_name or host or None
        ),
        "url": url,
        # Text where an INVIMA code may live outside the visible body
        "code_text": " ".join(t for t in (registro, description) if t),
    }


def extract_jsonld_product(html: str, page_url: str = "") -> dict | None:
    """Fields of the first Product that has a usable price, or None."""
    nodes: list[dict] = []
    for match in LDJSON_RE.finditer(html):
        data = load_json(match.group(1))
        if data is not None:
            nodes.extend(iter_nodes(data))
    if not nodes:
        return None

    by_id = {n["@id"]: n for n in nodes if isinstance(n.get("@id"), str)}
    site_name = next(
        (name for name in (clean_text(n.get("name")) for n in nodes if has_type(n, ORG_TYPES)) if name),
        None,
    )

    for node in nodes:
        if not has_type(node, PRODUCT_TYPES):
            continue
        priced = []
        for offer in product_offers(node):
            price, currency = offer_price(offer)
            if price is not None:
                priced.append((price, currency, normalize_availability(offer.get("availability")), offer))
        if not priced:
            continue

        # Prefer an in-stock offer when several are listed; otherwise the first one
        priced.sort(key=lambda o: not (o[2] and o[2].lower() == "instock"))
        price, currency, availability, offer = priced[0]
        return build_product(node, offer, price, currency, availability, by_id, site_name, page_url)
    return None