import re

NUMBER_WORDS = {
    "zero": 0, "ek": 1, "एक": 1,
    "do": 2, "दो": 2,
    "teen": 3, "तीन": 3,
    "char": 4, "चार": 4,
    "paanch": 5, "panch": 5, "पांच": 5, "पाँच": 5,
    "chhe": 6, "छhe": 6, "छह": 6,
    "saat": 7, "सात": 7,
    "aath": 8, "आठ": 8,
    "nau": 9, "नौ": 9,
    "das": 10, "दस": 10,
}

TYPE_PATTERNS = {
    "payment": [
        "payment mila", "paise mile", "jama kiya",
        "received", "bhugtan mila", "भुगतान मिला", "पैसे मिले"
    ],
    "expense": [
        "kharcha", "expense", "खर्च", "दुकान के लिए"
    ],
    "cash": [
        "cash", "nakad", "नकद", "नगद", "cash sale"
    ],
    "credit": [
        "udhaar", "उधार", "baad mein", "खाते में", "credit"
    ],
}


def _detect_type(text):
    lowered = text.lower()

    if any(p in lowered for p in [
        "paise mile", "rupaye mile", "rupees received",
        "payment mila", "payment received", "jama kiya",
        "पैसे मिले", "रुपये मिले", "भुगतान मिला"
    ]):
        return "payment"

    if any(p in lowered for p in [
        "kharcha", "expense", "खर्च", "दुकान के लिए"
    ]):
        return "expense"

    if any(p in lowered for p in [
        "udhaar", "उधार", "baad mein", "खाते में", "credit"
    ]):
        return "credit"

    if any(p in lowered for p in [
        "cash", "nakad", "नकद", "नगद", "sale hui",
        "cash sale", "बिक्री"
    ]):
        return "cash"

    return "credit"

def _extract_amount(text):
    lowered = text.lower().replace(",", "")

    spoken_amounts = [
        (r"\b(dhai sau|ढाई सौ)\b", 250),
        (r"\b(ek sau|एक सौ)\b", 100),
        (r"\b(do sau|दो सौ)\b", 200),
        (r"\b(paanch hazaar|panch hazaar|पांच हजार|पाँच हजार)\b", 5000),
        (r"\b(teen hazaar|teen hazar|tin hazar|तीन हजार)\b", 3000),
        (r"\b(char hazaar|चार हजार)\b", 4000),
        (r"\b(do hazaar|दो हजार)\b", 2000),
        (r"\b(ek hazaar|एक हजार)\b", 1000),
        (r"\b(five thousand)\b", 5000),
        (r"\b(three thousand)\b", 3000),
        (r"\b(two thousand)\b", 2000),
        (r"\b(one thousand)\b", 1000),
    ]

    for pattern, value in spoken_amounts:
        if re.search(pattern, lowered, re.IGNORECASE):
            return float(value)

    patterns = [
        r"(?:₹|rs\.?|rupees?|rupaye|रुपये|रु)\s*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*(?:₹|rs\.?|rupees?|rupaye|रुपये|रु)",
        r"\b(\d+(?:\.\d+)?)\s*k\b",
        r"\b(\d{2,}(?:\.\d+)?)\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text.replace(",", ""), re.IGNORECASE)
        if match:
            value = float(match.group(1))
            if match.group(0).lower().endswith("k"):
                value *= 1000
            return round(value, 2)

    return None


def _extract_quantity(text):
    lowered = text.lower()

    # Quantity written as a digit immediately before a product.
    match = re.search(
        r"\b(\d+)\s+(?=(?:fans?|coolers?|items?|units?|pieces?|pcs?)\b)",
        lowered,
        re.IGNORECASE
    )
    if match:
        return int(match.group(1))

    # Quantity written in Hindi/Hinglish words before a product.
    product_words = [
        "fans", "fan", "coolers", "cooler",
        "items", "units", "pieces", "pcs",
        "पंखे", "कूलर"
    ]

    for product in product_words:
        match = re.search(
            r"\b([a-z]+)\s+" + re.escape(product) + r"\b",
            lowered
        )
        if match:
            word = match.group(1)
            if word in NUMBER_WORDS:
                return NUMBER_WORDS[word]

    # Hindi numeric quantity before a product.
    for product in ["पंखे", "कूलर"]:
        match = re.search(
            r"([०-९]+)\s*" + product,
            text
        )
        if match:
            return int(match.group(1).translate(
                str.maketrans("०१२३४५६७८९", "0123456789")
            ))

    return None

def _extract_customer(text):
    # Customer followed by ko / se / ji ko / ji se
    patterns = [
        r"^\s*([\w\u0900-\u097F]+(?:\s+(?:ji|bhai|जी|भाई))?)\s+(?:ko|se|ji ko|ji se|जी को|जी से)\b",
        r"(?:customer|grahak)\s+([\w\u0900-\u097F]+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip().title()

    # Do not automatically assign Walk-in Customer.
    return ""


def _extract_item(text):
    words = re.findall(r"[A-Za-z\u0900-\u097F]+", text.lower())

    stop_words = {
        "ko", "se", "ke", "ka", "ki", "mein", "me",
        "for", "to", "the", "a", "an", "and",
        "teen", "ek", "do", "char", "paanch", "chhe",
        "saat", "aath", "nau", "das",
        "तीन", "एक", "दो", "चार", "पांच", "पाँच",
        "को", "से", "के", "का", "की", "में",
        "udhaar", "diye", "diya", "di", "rupaye",
        "rupees", "rs", "cash", "credit", "payment",
        "mila", "mile", "received", "kharcha", "expense",
        "खर्च", "उधार", "दिए", "दिया", "रुपये",
        "पैसे", "मिले", "भुगतान", "customer", "grahak",
        "ji", "bhai", "sales", "sale", "hui", "hua",
        "ramesh", "sharma", "dukaan", "दुकान"
    }

    customer = _extract_customer(text)
    if customer:
        words = words[len(customer.lower().split()):]

    candidates = [
        word for word in words
        if word not in stop_words and not word.isdigit()
    ]

    return candidates[0] if candidates else ""

def parse_utterance(text):
    text = (text or "").strip()

    amount = _extract_amount(text)
    tx_type = _detect_type(text)
    customer = _extract_customer(text)
    quantity = _extract_quantity(text)
    item = _extract_item(text)

    if amount is None:
        return {
            "ok": False,
            "needs_clarification": True,
            "error": "Amount identify nahi hua. Please amount dobara bolein.",
            "customer": customer,
            "item": item,
            "quantity": quantity,
            "type": tx_type,
        }

    if tx_type == "expense":
        customer = "Shop Expense"
        item = ""

    # Cash sales without a named customer can use Walk-in Customer.
    if tx_type == "cash" and not customer:
        customer = "Walk-in Customer"

    if not customer:
        return {
            "ok": False,
            "needs_clarification": True,
            "error": "Customer ka naam identify nahi hua. Please customer ka naam batayein.",
            "customer": "",
            "item": item,
            "quantity": quantity,
            "amount": amount,
            "type": tx_type,
        }

    return {
        "ok": True,
        "needs_clarification": False,
        "customer": customer,
        "item": item,
        "quantity": quantity,
        "amount": amount,
        "type": tx_type,
        "spoken_summary": (
            f"{customer}, {item or 'transaction'}, "
            f"₹{amount:,.2f}, {tx_type}. Please confirm."
        ),
    }

