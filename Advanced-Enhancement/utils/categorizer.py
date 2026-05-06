import re

# ── Category keyword rules ─────────────────────────────────────────────────────
# Order matters — first match wins.
RULES = [
    ("Income / Salary", [
        "payroll", "salary", "direct deposit", "ach deposit", "wages",
        "zelle in", "venmo in", "cashapp in", "tax refund", "irs", "dividend",
        "interest paid", "refund"
    ]),
    ("Rent / Mortgage", [
        "rent", "mortgage", "lease", "apartment", "housing", "hoa",
        "property management", "zillow", "realty"
    ]),
    ("Groceries", [
        "wholefds", "whole foods", "kroger", "safeway", "publix", "aldi",
        "trader joe", "sprouts", "costco", "sam's club", "walmart grocery",
        "target grocery", "food lion", "wegmans", "h-e-b", "heb", "meijer",
        "smart & final", "winn dixie", "market", "grocery"
    ]),
    ("Food & Dining", [
        "mcdonald", "starbucks", "chick-fil-a", "chipotle", "domino",
        "doordash", "uber eats", "grubhub", "instacart restaurant",
        "taco bell", "subway", "panera", "dunkin", "pizza", "burger",
        "restaurant", "cafe", "diner", "sushi", "wingstop", "five guys",
        "shake shack", "panda express", "in-n-out", "wendy", "kfc",
        "ihop", "denny", "olive garden", "cheesecake factory", "dining"
    ]),
    ("Transportation", [
        "uber", "lyft", "taxi", "transit", "metro", "bart", "mta", "cta",
        "parking", "toll", "ez pass", "fastrak", "gas", "chevron", "shell",
        "exxon", "bp", "valero", "arco", "76 station", "sunoco",
        "fuel", "autozone", "jiffy lube", "car wash", "dmv", "vehicle"
    ]),
    ("Utilities", [
        "electric", "water", "gas utility", "pge", "con ed", "edison",
        "atmos", "xcel", "utility", "sewage", "trash", "waste management",
        "internet", "comcast", "xfinity", "at&t", "verizon", "t-mobile",
        "sprint", "spectrum", "cox", "century link", "phone bill", "wireless"
    ]),
    ("Subscriptions", [
        "netflix", "spotify", "hulu", "disney+", "amazon prime", "apple",
        "google one", "youtube premium", "hbo", "paramount", "peacock",
        "crunchyroll", "twitch", "adobe", "microsoft 365", "dropbox",
        "icloud", "duolingo", "headspace", "calm", "audible", "kindle",
        "nytimes", "wsj", "subscription", "membership"
    ]),
    ("Shopping", [
        "amazon", "amzn", "walmart", "target", "best buy", "ebay",
        "etsy", "shein", "zara", "h&m", "gap", "old navy", "uniqlo",
        "nordstrom", "macy", "bloomingdale", "tj maxx", "marshalls",
        "ross", "kohls", "ikea", "wayfair", "home depot", "lowe",
        "dollar tree", "dollar general", "five below", "retail"
    ]),
    ("Health & Fitness", [
        "gym", "planet fitness", "24 hour fitness", "la fitness",
        "anytime fitness", "equinox", "peloton", "cvs", "walgreens",
        "rite aid", "pharmacy", "doctor", "dentist", "medical", "hospital",
        "clinic", "urgent care", "health insurance", "blue shield",
        "aetna", "cigna", "kaiser", "therapy", "counseling", "optometry"
    ]),
    ("Travel", [
        "airline", "united air", "delta", "american air", "southwest",
        "jetblue", "spirit air", "frontier", "flight", "airbnb", "vrbo",
        "hotel", "marriott", "hilton", "hyatt", "holiday inn", "motel",
        "expedia", "booking.com", "kayak", "priceline", "carnival",
        "royal caribbean", "norwegian cruise", "travel"
    ]),
    ("Entertainment", [
        "amc theatre", "regal cinema", "fandango", "eventbrite",
        "ticketmaster", "stubhub", "live nation", "steam", "playstation",
        "xbox", "nintendo", "gamestop", "movie", "concert", "theater",
        "bowling", "minigolf", "escape room", "arcade", "museum", "zoo"
    ]),
    ("Education", [
        "tuition", "university", "college", "coursera", "udemy", "skillshare",
        "linkedin learning", "khan academy", "chegg", "textbook", "school",
        "sdsu", "san diego state", "ucsd", "student fee", "enrollment fee",
        "bursar", "cashiers office", "financial aid", "student services",
        "semester fee", "lab fee", "registration fee"
    ]),
    ("ATM / Cash", [
        "atm", "cash withdrawal", "teller", "withdrawal"
    ]),
    ("Transfers", [
        "transfer", "zelle", "venmo", "cashapp", "paypal", "wire",
        "ach", "peer to peer", "p2p"
    ]),
]


def categorize(description: str) -> str:
    desc = description.lower()
    desc = re.sub(r"[^a-z0-9& ]", " ", desc)

    for category, keywords in RULES:
        for kw in keywords:
            if kw in desc:
                return category

    return "Other"


def categorize_dataframe(df):
    df = df.copy()
    df["Category"] = df["Description"].apply(categorize)
    return df