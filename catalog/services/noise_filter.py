import re

# Keywords indicating accessories or non-primary items
ACCESSORY_KEYWORDS = {
    "case", "cover", "back cover", "flip cover", "bumper", "pouch",
    "tempered glass", "screen guard", "screen protector", "lens protector",
    "skin", "sticker", "decal", "charger", "adapter", "cable", "usb cable",
    "charging dock", "power bank", "earphone", "holder", "stand", "mount",
    "strap", "band", "replacement battery", "spare part", "dummy",
}

# Keywords indicating used/refurbished/damaged items
CONDITION_NOISE_KEYWORDS = {
    "refurbished", "renewed", "pre-owned", "pre owned", "used",
    "open box", "open-box", "second hand", "2nd hand", "damaged", "box only",
}


def _contains_phrase(text: str, phrase: str) -> bool:
    pattern = r"\b" + re.escape(phrase) + r"\b"
    return bool(re.search(pattern, text, re.IGNORECASE))


def is_noisy_listing(title: str, query: str = "", price: float | None = None, min_price: float = 0.0) -> tuple[bool, str]:
    """
    Determine whether a listing should be filtered out as noise.
    Returns (True, reason) if noisy, or (False, "ok") if valid.
    """
    if not title or not title.strip():
        return True, "empty_title"

    title_l = title.lower()
    query_l = (query or "").lower()

    # Check accessories (allow if user explicitly searched for it)
    for kw in ACCESSORY_KEYWORDS:
        if _contains_phrase(title_l, kw) and not _contains_phrase(query_l, kw):
            return True, f"accessory_keyword:{kw}"

    # Check refurbished/used listings (allow if user explicitly searched for it)
    for kw in CONDITION_NOISE_KEYWORDS:
        if _contains_phrase(title_l, kw) and not _contains_phrase(query_l, kw):
            return True, f"condition_noise:{kw}"

    # Optional minimum price sanity check
    if price is not None and min_price > 0 and price < min_price:
        return True, f"below_min_price:{price}"

    return False, "ok"


def filter_listings(listings: list[dict], query: str = "", min_price: float = 0.0) -> list[dict]:
    """Return only valid, non-noisy listing dictionaries."""
    cleaned = []
    for item in listings:
        noisy, _ = is_noisy_listing(
            title=item.get("title", ""),
            query=query,
            price=item.get("price"),
            min_price=min_price,
        )
        if not noisy:
            cleaned.append(item)
    return cleaned
