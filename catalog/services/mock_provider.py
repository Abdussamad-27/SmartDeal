from dataclasses import dataclass, asdict
from decimal import Decimal
from .url_normalizer import normalize_url
from .noise_filter import filter_listings


@dataclass
class MockListing:
    platform: str
    title: str
    price: float
    mrp: float
    url: str
    in_stock: bool = True
    rating: float = 4.3

    def to_dict(self) -> dict:
        data = asdict(self)
        data["normalized_url"] = normalize_url(self.url)
        data["discount_percent"] = round(((self.mrp - self.price) / self.mrp) * 100, 1) if self.mrp > 0 else 0.0
        return data


# Curated mock catalog for reliable offline demos
MOCK_CATALOG = [
    {
        "canonical_name": "Samsung Galaxy S24 5G (8GB RAM, 256GB)",
        "brand": "Samsung",
        "category": "Smartphones",
        "sku": "SM-S921B-256",
        "listings": [
            MockListing("Amazon", "Samsung Galaxy S24 5G (8GB, 256GB) Onyx Black", 64999.00, 79999.00,
                        "https://www.amazon.in/dp/B0CS69QQTG?utm_source=demo&tag=smartdeal-21&ref=sr_1_1", True, 4.5),
            MockListing("Flipkart", "Samsung Galaxy S24 5G (Onyx Black, 256 GB)", 63499.00, 79999.00,
                        "https://www.flipkart.com/samsung-galaxy-s24-5g/p/itm12345?otracker=search&utm_medium=web", True, 4.4),
            MockListing("Croma", "Samsung Galaxy S24 5G 256GB Onyx Black", 65999.00, 79999.00,
                        "https://www.croma.com/samsung-galaxy-s24-5g-256gb/p/304451?cid=demo", True, 4.6),
            # Intentional noise listings to test noise_filter
            MockListing("Amazon", "Samsung Galaxy S24 5G Silicone Back Cover Case Black", 499.00, 999.00,
                        "https://www.amazon.in/dp/B0CASE0001?tag=test", True, 4.0),
            MockListing("Flipkart", "Refurbished Samsung Galaxy S24 5G (256 GB)", 48999.00, 79999.00,
                        "https://www.flipkart.com/refurbished-s24/p/itm999?pid=demo", True, 3.8),
        ],
    },
    {
        "canonical_name": "Apple iPhone 15 (128GB, Black)",
        "brand": "Apple",
        "category": "Smartphones",
        "sku": "IPH15-128-BLK",
        "listings": [
            MockListing("Amazon", "Apple iPhone 15 (128 GB) - Black", 58999.00, 69900.00,
                        "https://www.amazon.in/dp/B0CHX1W1XY?ref_=cm_sw_r&utm_campaign=sale", True, 4.6),
            MockListing("Flipkart", "Apple iPhone 15 (Black, 128 GB)", 57999.00, 69900.00,
                        "https://www.flipkart.com/apple-iphone-15-black-128-gb/p/itm6ac6485515ae4?otracker=1", True, 4.6),
            MockListing("Reliance Digital", "Apple iPhone 15 128 GB, Black", 59490.00, 69900.00,
                        "https://www.reliancedigital.in/apple-iphone-15-128gb/p/493839309?utm_source=rd", True, 4.5),
            MockListing("Amazon", "iPhone 15 Tempered Glass Screen Guard Pack of 2", 299.00, 799.00,
                        "https://www.amazon.in/dp/B0GLASS15?ref=sr", True, 4.1),
        ],
    },
    {
        "canonical_name": "HP Pavilion 15 Laptop (Core i5, 16GB, 512GB SSD)",
        "brand": "HP",
        "category": "Laptops",
        "sku": "HP-PAV15-I5-16",
        "listings": [
            MockListing("Amazon", "HP Pavilion 15 Intel Core i5 13th Gen 16GB/512GB SSD", 56990.00, 71500.00,
                        "https://www.amazon.in/dp/B0HPPAV150?utm_source=web&tag=sd", True, 4.3),
            MockListing("Flipkart", "HP Pavilion 15 Core i5 13th Gen (16 GB/512 GB SSD)", 55490.00, 71500.00,
                        "https://www.flipkart.com/hp-pavilion-15/p/itmhp15?ssid=abc", True, 4.2),
            MockListing("Croma", "HP Pavilion 15 Core i5 16GB 512GB Laptop", 57990.00, 71500.00,
                        "https://www.croma.com/hp-pavilion-15/p/275011?gclid=xyz", True, 4.4),
        ],
    },
    {
        "canonical_name": "Sony WH-1000XM5 Wireless Noise Cancelling Headphones",
        "brand": "Sony",
        "category": "Audio",
        "sku": "SONY-XM5-BLK",
        "listings": [
            MockListing("Amazon", "Sony WH-1000XM5 Wireless Headphones - Black", 26990.00, 34990.00,
                        "https://www.amazon.in/dp/B09XS7JWHH?ref=pd_rd&tag=sd", True, 4.7),
            MockListing("Flipkart", "SONY WH-1000XM5 Bluetooth Headset (Black)", 25990.00, 34990.00,
                        "https://www.flipkart.com/sony-wh-1000xm5/p/itm_xm5?pid=head", True, 4.6),
            MockListing("Reliance Digital", "Sony WH-1000XM5 ANC Headphones Black", 27490.00, 34990.00,
                        "https://www.reliancedigital.in/sony-xm5/p/492850123?utm_medium=cpc", True, 4.7),
        ],
    },
]


class MockProviderAdapter:
    """Offline mock adapter for searching and fetching product listings."""

    def search(self, query: str, apply_noise_filter: bool = True, min_price: float = 0.0) -> list[dict]:
        q = (query or "").strip().lower()
        raw_results = []

        for product in MOCK_CATALOG:
            if not q or q in product["canonical_name"].lower() or q in product["brand"].lower() or q in product["category"].lower():
                for listing in product["listings"]:
                    d = listing.to_dict()
                    d["canonical_name"] = product["canonical_name"]
                    d["brand"] = product["brand"]
                    d["category"] = product["category"]
                    d["sku"] = product["sku"]
                    raw_results.append(d)

        if apply_noise_filter:
            return filter_listings(raw_results, query=query, min_price=min_price)
        return raw_results

    def get_best_deal(self, query: str) -> dict | None:
        results = self.search(query=query, apply_noise_filter=True)
        in_stock = [r for r in results if r.get("in_stock")]
        if not in_stock:
            return None
        return min(in_stock, key=lambda x: Decimal(str(x["price"])))
