"""HisabSaathi parser: Hindi / Hinglish / Devanagari speech text -> ledger command.
Rule-based (no AI model, no API key). Pure functions, easy to test."""
import re

# ---------------------------------------------------------------- Devanagari -> Latin
DEV_WORDS = {
    "को": "ko", "ने": "ne", "का": "ka", "की": "ki", "के": "ke", "में": "mein", "मे": "mein",
    "उधार": "udhaar", "उधारी": "udhaar", "क्रेडिट": "credit",
    "रुपये": "rupaye", "रुपए": "rupaye", "रूपये": "rupaye", "रुपया": "rupaye",
    "हाँ": "haan", "हां": "haan", "हा": "haan", "जी": "ji", "सही": "sahi", "ठीक": "theek", "बिल्कुल": "haan",
    "नहीं": "nahi", "नही": "nahi", "गलत": "galat", "ना": "nahi",
    "कितना": "kitna", "कितनी": "kitni", "बाकी": "baaki", "बकाया": "baaki", "आज": "aaj",
    "बिक्री": "sale", "सेल": "sale", "कुल": "total", "टोटल": "total", "हुई": "hui", "हुआ": "hui",
    "खर्चा": "kharcha", "खर्च": "kharcha", "खरचा": "kharcha",
    "दिए": "diye", "दिये": "diye", "दिया": "diya", "दी": "diya", "दे": "diye", "जमा": "jama",
    "वापस": "wapas", "करो": "karo", "हटा": "hata", "दो": "do", "नकद": "cash", "कैश": "cash",
    "पैसा": "paisa", "किसका": "kiska", "किसके": "kiska", "नाम": "naam", "रकम": "rakam", "राशि": "rakam",
    "तीन": "teen", "एक": "ek", "चार": "chaar", "पांच": "paanch", "पाँच": "paanch", "छह": "chhah",
    "सात": "saat", "आठ": "aath", "नौ": "nau", "दस": "das", "बीस": "bees", "तीस": "tees",
    "चालीस": "chalis", "पचास": "pachas", "साठ": "saath", "सत्तर": "sattar", "अस्सी": "assi",
    "नब्बे": "nabbe", "सौ": "sau", "हज़ार": "hazaar", "हजार": "hazaar", "लाख": "lakh",
    "ढाई": "dhai", "डेढ़": "derh", "डेढ": "derh", "सवा": "sava", "साढ़े": "sadhe", "साढे": "sadhe",
    "दिन": "din", "हिसाब": "hisab", "चाय": "chai", "पानी": "paani", "और": "aur", "है": "hai",
}
D_VOWEL = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऋ": "ri"}
D_MATRA = {"ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ृ": "ri", "ं": "n", "ँ": "n", "ः": "h"}
D_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ट": "t", "ठ": "th",
    "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "f",
    "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h",
}
HALANT, NUKTA = "्", "़"


def _translit_word(word):
    out, chars, i = "", list(word), 0
    while i < len(chars):
        c = chars[i]
        if i + 1 < len(chars) and chars[i + 1] == NUKTA:
            i += 1
        if c in D_CONS:
            out += D_CONS[c]
            nxt = chars[i + 1] if i + 1 < len(chars) else None
            if nxt == HALANT:
                i += 2
                continue
            if nxt and nxt in D_MATRA and nxt not in "ंँः":
                i += 1
                continue
            if i < len(chars) - 1:
                out += "a"
        elif c in D_VOWEL:
            out += D_VOWEL[c]
        elif c in D_MATRA:
            out += D_MATRA[c]
        elif "०" <= c <= "९":
            out += str(ord(c) - 0x966)
        else:
            out += c
        i += 1
    return out


def to_latin(text):
    return re.sub(r"[ऀ-ॿ]+", lambda m: DEV_WORDS.get(m.group(0)) or _translit_word(m.group(0)), str(text or ""))


# ---------------------------------------------------------------- numbers
HI_1_99 = ("ek do teen chaar paanch chhah saat aath nau das gyarah barah terah chaudah pandrah solah satrah atharah unnis bees "
           "ikkis baais teis chaubis pachchis chhabbis sattais atthais untis tees ikatis battis taintis chauntis paintis chhattis saintis adtis untalis chalis "
           "ikatalis bayalis taintalis chauvalis paintalis chhiyalis saintalis adtalis unchas pachas ikyavan bavan trepan chauvan pachpan chhappan sattavan atthavan unsath saath "
           "iksath basath tirsath chausath painsath chhiyasath sadsath adsath unhattar sattar ikahattar bahattar tihattar chauhattar pachhattar chhihattar sathattar athhattar unnasi assi "
           "ikyasi bayasi tirasi chaurasi pachasi chhiyasi sattasi atthasi nauasi nabbe ikyanve baanve tiranve chauranve pachanve chhiyanve sattanve atthanve ninyanve").split()
NUM_WORDS = {w: i + 1 for i, w in enumerate(HI_1_99)}
NUM_WORDS.update({"panch": 5, "paach": 5, "char": 4, "chhe": 6, "chah": 6, "sat": 7, "ath": 8, "nao": 9, "one": 1, "two": 2, "three": 3,
                  "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twenty": 20, "thirty": 30, "forty": 40,
                  "fifty": 50, "pachees": 25, "pachis": 25, "bais": 22})
MULT = {"sau": 100, "hundred": 100, "hazaar": 1000, "hazar": 1000, "thousand": 1000, "lakh": 100000, "lac": 100000}
FRACT = {"dhai": 2.5, "derh": 1.5, "dedh": 1.5, "sava": 1.25, "sadhe": 0.5}
_DIGITS = re.compile(r"^\d+(\.\d+)?$")


def _is_num(t):
    return bool(_DIGITS.match(t)) or t in NUM_WORDS or t in MULT or t in FRACT


def _run_value(tokens):
    total = cur = 0.0
    for t in tokens:
        if _DIGITS.match(t):
            cur += float(t)
        elif t in FRACT:
            cur += FRACT[t]
        elif t in NUM_WORDS:
            cur += NUM_WORDS[t]
        elif t in MULT:
            m = MULT[t]
            if m >= 1000:
                total += (cur or 1) * m
                cur = 0
            else:
                cur = (cur or 1) * m
    v = round(total + cur, 2)
    return int(v) if v == int(v) else v


def _clean(text):
    t = to_latin(text).lower().replace("₹", " rs ")
    t = re.sub(r"(\d),(?=\d{2,3}\b)", r"\1", t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*k\b", lambda m: str(int(float(m.group(1)) * 1000)), t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*(?:lakh|lac)\b", lambda m: str(int(float(m.group(1)) * 100000)), t)
    t = re.sub(r"(?<!\d)\.|\.(?!\d)|[,!?;:\"'()-]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def tokenize(text):
    raw = _clean(text).split()
    out, i = [], 0
    while i < len(raw):
        if _is_num(raw[i]):
            run = [raw[i]]
            while i + 1 < len(raw) and _is_num(raw[i + 1]) and not (_DIGITS.match(raw[i]) and _DIGITS.match(raw[i + 1])):
                i += 1
                run.append(raw[i])
            out.append({"w": " ".join(run), "num": _run_value(run)})
        else:
            out.append({"w": raw[i]})
        i += 1
    return out


def hindi_number(n):
    n = int(round(n))
    if n == 0:
        return "zero"
    parts = []
    for div, label in ((100000, " lakh"), (1000, " hazaar"), (100, " sau")):
        q, n = divmod(n, div)
        if q:
            parts.append(HI_1_99[q - 1] + label)
    if n:
        parts.append(HI_1_99[n - 1])
    return " ".join(parts)


def fmt(n):
    n = float(n)
    return str(int(n)) if n == int(n) else str(round(n, 2))


# ---------------------------------------------------------------- names
HONORIFIC = {"ji", "bhai", "bhaiya", "sahab", "sahib", "sir", "seth", "madam", "didi", "uncle", "aunty", "mr", "shri", "shree"}


def _phonetic(w):
    w = w.lower()
    for a, b in (("ee", "i"), ("oo", "u"), ("aa", "a"), ("ph", "f"), ("w", "v"), ("z", "j")):
        w = w.replace(a, b)
    w = re.sub(r"y(?=[aeiou])", "i", w).replace("h", "")
    w = re.sub(r"([a-z])\1+", r"\1", w)
    return re.sub(r"[^a-z]", "", w)


def _name_tokens(name):
    return [t for t in to_latin(name).lower().split() if t and t not in HONORIFIC]


def name_key(name):
    return " ".join(_phonetic(t) for t in _name_tokens(name))


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i]
        for j in range(1, len(b) + 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1])))
        prev = cur
    return prev[-1]


def _dist(a, b):
    d = edit_distance(a, b)
    return (0 if d == 0 else 9) if min(len(a), len(b)) < 4 else d   # short names must match exactly


def clean_name(spoken):
    dev = bool(re.search(r"[\u0900-\u097F]", str(spoken)))
    words = [w for w in to_latin(spoken).split() if w.lower() == "ji" or w.lower() not in HONORIFIC]
    if dev:   # Devanagari-derived spellings: shorten the long vowels for a readable name
        words = [w.replace("aa", "a").replace("ee", "i").replace("oo", "u") for w in words]
    return " ".join(w.capitalize() for w in words)


def match_customer(spoken, names):
    """Returns {'status': found|fuzzy|ambiguous|new, 'name'|'options'}. Never guesses between similar names."""
    s_tokens = [t for t in (_phonetic(x) for x in _name_tokens(spoken)) if t]
    if not s_tokens:
        return {"status": "new", "name": ""}
    scored = []
    for name in names:
        c_tokens = [t for t in (_phonetic(x) for x in _name_tokens(name)) if t]
        if not c_tokens:
            continue
        d = min(_dist(s_tokens[0], t) for t in c_tokens) if len(s_tokens) == 1 else _dist(" ".join(s_tokens), " ".join(c_tokens))
        if d <= 1:
            scored.append((d, name))
    if not scored:
        return {"status": "new", "name": clean_name(spoken)}
    scored.sort()
    top = [n for d, n in scored if d == scored[0][0]]
    if len(top) > 1:
        return {"status": "ambiguous", "options": top}
    return {"status": "found" if scored[0][0] == 0 else "fuzzy", "name": top[0]}


# ---------------------------------------------------------------- commands
STOP = {"rupaye", "rupye", "rupees", "rupaya", "rupay", "rupey", "rupaiye", "rupiya", "rupiye", "rs", "aaj", "kal", "abhi", "please", "mila", "mile", "mil", "gaye", "ke", "ki", "ka", "ko", "ne", "udhaar", "udhar", "udhari", "diye", "diya", "die", "de", "dena",
        "cash", "nagad", "mein", "me", "bech", "becha", "beche", "credit", "baaki", "likho", "likh", "aur", "jama", "kharcha", "kharch", "expense",
        "hai", "tha", "the", "ho", "gaya", "hui", "hua", "sale", "bikri", "paise", "paisa", "wo", "to"}
UNITS = {"rupaye", "rupye", "rupees", "rupaya", "rupay", "rupey", "rupaiye", "rupiya", "rupiye", "rs", "paise"}


def _name_before(tokens, markers):
    for idx, t in enumerate(tokens):
        if "num" not in t and t["w"] in markers:
            if idx == 0:
                return "", tokens
            words = [x["w"] for x in tokens[:idx] if "num" not in x and x["w"] not in STOP]
            return " ".join(words[-2:]), tokens[idx + 1:]
    return "", tokens


def _find_amount(tokens, is_sale):
    nums = [(i, t) for i, t in enumerate(tokens) if "num" in t]
    if not nums:
        return None
    pick = next((x for x in nums if i_next(tokens, x[0]) in UNITS), None) or \
        next((x for x in nums if i_prev(tokens, x[0]) == "rs"), None)
    explicit = pick is not None
    if pick is None:
        pick = max(nums, key=lambda x: x[1]["num"])
    i, t = pick
    if is_sale and not explicit and t["num"] < 100:     # "teen fans udhaar": small number + item word = quantity
        nxt = tokens[i + 1] if i + 1 < len(tokens) else None
        if nxt and "num" not in nxt and nxt["w"] not in STOP:
            return None
    return i, t["num"]


def i_next(tokens, i):
    return tokens[i + 1]["w"] if i + 1 < len(tokens) else None


def i_prev(tokens, i):
    return tokens[i - 1]["w"] if i > 0 else None


def parse_command(text):
    raw = re.sub(r"\s+", " ", to_latin(text).lower()).strip()
    res = {"raw": raw, "intent": "unknown"}
    if not raw:
        return res
    has = lambda pat: re.search(pat, raw) is not None

    if has(r"\b(wapas|vapas)\s*(karo|kar)\b|\bhata\s*do\b|\bundo\b"):
        return {**res, "intent": "undo"}
    if has(r"kiska\s+.*(baaki|paisa)|kis\s*kis\s*ka|\bpending\b"):
        return {**res, "intent": "pending_list"}
    if has(r"\bdin\s+ka\s+hisab\b|\bsummary\b"):
        return {**res, "intent": "daily_summary"}

    tokens = tokenize(raw)
    amt = _find_amount(tokens, not has(r"\bkharch|\bexpense\b|\bne\b"))
    if has(r"kitna\s+(baaki|dena|bakaya)|baaki\s+kitna|\bbalance\b"):
        name, _ = _name_before(tokens, ["ka", "ki", "ke"])
        return {**res, "intent": "balance", "customer": name}
    if has(r"\b(sale|bikri)\b") and not amt and has(r"kitni|kitna|total|kul|\bhui\b"):
        return {**res, "intent": "daily_total"}
    if has(r"\bkharch") or has(r"\bexpense\b"):
        note = " ".join(t["w"] for i, t in enumerate(tokens) if "num" not in t and t["w"] not in STOP and (not amt or i != amt[0]))
        return {**res, "intent": "expense", "amount": amt[1] if amt else None, "note": note or "kharcha"}

    is_payment = (has(r"\bne\b.*\b(diye|diya|die|jama|chukaye|chuka|mile|paid)\b") or has(r"\b(jama|received|mile|mila)\b")
                  or has(r"\bpayment\b")) and not has(r"\bko\b.*\b(diye|diya|die)\b")
    is_credit = has(r"udhaar|udhar|udhari|\bcredit\b")
    is_cash = has(r"\bcash\b|nagad|naqad|\bbech(a|e)\b")
    if is_payment and not is_credit:
        name, _ = _name_before(tokens, ["ne", "se", "ka", "ki"])
        return {**res, "intent": "payment", "customer": name, "amount": amt[1] if amt else None}
    if is_credit or is_cash or has(r"\bko\b"):
        name, rest = _name_before(tokens, ["ko"])
        amt_tok = tokens[amt[0]] if amt else None
        qty, items = None, []
        for i, t in enumerate(rest):
            if t is amt_tok or t.get("w") in STOP:
                continue
            if "num" in t:
                nxt = rest[i + 1] if i + 1 < len(rest) else None
                if qty is None and nxt and "num" not in nxt and nxt["w"] not in STOP:
                    qty = t["num"]
                continue
            items.append(t["w"])
        return {**res, "intent": "cash" if (is_cash and not is_credit) else "credit", "customer": name, "items": " ".join(items) or "saaman",
                "qty": qty, "amount": amt[1] if amt else None}
    return res


def parse_yes_no(text):
    r = to_latin(text).lower()
    yes = re.search(r"\b(haan|han|ha|haa|yes|yeah|sahi|theek|thik|correct|ok|okay|bilkul|kar do|likh do)\b", r)
    no = re.search(r"\b(nahi|nahin|nai|no|galat|wrong|cancel|mat|rehne do|ruko)\b", r)
    if yes and not no:
        return "yes"
    if no and not yes:
        return "no"
    return None


def parse_number(text):
    nums = [t["num"] for t in tokenize(text) if "num" in t]
    return max(nums) if nums else None


# ---------------------------------------------------------------- public API used by app.py
QUERIES_ENABLED = False   # your current UI only saves entries


def parse_utterance(text):
    """Entry commands keep the original response shape; query commands add an `intent`."""
    cmd = parse_command(text)
    intent = cmd["intent"]
    if intent in ("balance", "daily_total", "daily_summary", "pending_list", "undo"):
        if not QUERIES_ENABLED:
            return {"ok": False, "needs_clarification": False, "intent": intent,
                    "error": "Yeh sawal hai, entry nahi. Customer Ledger ya Daily Summary page dekhiye."}
        return {"ok": True, "needs_clarification": False, "intent": intent, "customer": cmd.get("customer", "")}
    if intent == "unknown":
        return {"ok": False, "needs_clarification": True, "intent": "unknown",
                "error": "Samajh nahi aaya.", "question": "Samajh nahi aaya. Jaise boliye: Ramesh ko teen fans paanch hazaar rupaye udhaar diye."}

    tx_type = intent
    amount, customer = cmd.get("amount"), cmd.get("customer", "")
    item, qty = cmd.get("items", ""), cmd.get("qty")
    if tx_type == "expense":
        customer, item = "Shop Expense", cmd.get("note", "")
    if tx_type == "cash" and not customer:
        customer = "Walk-in Customer"
    if tx_type not in ("expense",) and customer != "Walk-in Customer":
        customer = clean_name(customer)
    base = {"intent": "entry", "customer": customer, "item": "" if item == "saaman" else item, "quantity": qty, "type": tx_type}
    if amount is None:
        return {**base, "ok": False, "needs_clarification": True, "missing": "amount",
                "error": "Amount identify nahi hua. Please amount dobara bolein.", "question": "Kitne rupaye?"}
    if not customer:
        return {**base, "ok": False, "needs_clarification": True, "missing": "customer", "amount": amount,
                "error": "Customer ka naam identify nahi hua. Please customer ka naam batayein.", "question": "Kis grahak ka naam hai?"}
    return {**base, "ok": True, "needs_clarification": False, "amount": amount, "spoken_summary": summary(base, amount)}


def summary(e, amount=None):
    amount = e.get("amount") if amount is None else amount
    q = f"{fmt(e['quantity'])} " if e.get("quantity") else ""
    item = e.get("item") or ""
    amt = f"{fmt(amount)} rupaye"
    t, c = e["type"], e["customer"]
    if t == "payment":
        return f"{c} ne {amt} diye."
    if t == "expense":
        return f"Kharcha {amt}" + (f", {item}." if item else ".")
    what = f"{q}{item}".strip()
    if t == "cash":
        who = f"{c} ko " if c != "Walk-in Customer" else ""
        return who + (what + ", " if what else "") + f"{amt} ka cash sale."
    return f"{c} ko {what + ', ' if what else ''}{amt} ka udhaar."
