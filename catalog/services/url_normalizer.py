import hashlib
import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

# Common marketing/tracking query parameters to remove
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "ref", "ref_", "tag", "qid", "sr", "keywords", "dib", "dib_tag",
    "gclid", "fbclid", "msclkid", "aff_id", "affid", "pf_rd_r", "pf_rd_p",
    "pd_rd_r", "pd_rd_w", "pd_rd_wg", "psc", "th", "smid", "linkCode",
    "marketplace", "store", "otracker", "otracker1", "ssid", "iid", "ppt",
    "ppn", "cid", "cmpid", "lid", "pid",
}

PLATFORM_DOMAINS = {
    "amazon.in": "Amazon",
    "www.amazon.in": "Amazon",
    "flipkart.com": "Flipkart",
    "www.flipkart.com": "Flipkart",
    "croma.com": "Croma",
    "www.croma.com": "Croma",
    "reliancedigital.in": "Reliance Digital",
    "www.reliancedigital.in": "Reliance Digital",
}


def detect_platform(url: str) -> str:
    """Identify the e-commerce platform from a URL hostname."""
    host = urlparse(url.strip()).netloc.lower()
    if host in PLATFORM_DOMAINS:
        return PLATFORM_DOMAINS[host]
    for domain, name in PLATFORM_DOMAINS.items():
        if host.endswith(domain):
            return name
    return "Other"


def normalize_url(raw_url: str) -> str:
    """Clean and canonicalize an e-commerce product URL."""
    if not raw_url or not isinstance(raw_url, str):
        return ""

    url = raw_url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)
    scheme = "https"
    netloc = parsed.netloc.lower()
    if netloc.startswith("m."):
        netloc = "www." + netloc[2:]

    # Remove trailing slash on path (except root)
    path = re.sub(r"/+", "/", parsed.path).rstrip("/") or "/"

    # Simplify Amazon URLs to /dp/<ASIN>
    if "amazon." in netloc:
        match = re.search(r"/(?:dp|gp/product)/([A-Z0-9]{10})", path, re.IGNORECASE)
        if match:
            path = f"/dp/{match.group(1).upper()}"

    # Keep only non-tracking query parameters, sorted for consistency
    clean_params = [
        (k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if k.lower() not in TRACKING_PARAMS and not k.lower().startswith("utm_")
    ]
    clean_params.sort()
    query = urlencode(clean_params)

    # Drop fragments (#section)
    return urlunparse((scheme, netloc, path, "", query, ""))


def url_fingerprint(raw_url: str) -> str:
    """Return a SHA-256 hex digest of the normalized URL."""
    canonical = normalize_url(raw_url)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
