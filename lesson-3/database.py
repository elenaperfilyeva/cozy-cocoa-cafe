"""Cozy Cocoa Café data: menu, toppings, café info and daily specials.

Everything here is fake and lives in memory. Edit the dicts to change the menu.
"""

# ===== DRINKS =====
# To add a drink, copy one entry and change the values.
DRINKS = {
    "The Fireside Classic": {
        "description": "classic hot cocoa",
        "prices": {"small": 4.00, "large": 5.00},
        "contains": ["dairy"],
        "kid_friendly": True,
        "served": "hot",
    },
    "Candy Cane Lane": {
        "description": "peppermint hot cocoa",
        "prices": {"small": 4.50, "large": 5.50},
        "contains": ["dairy"],
        "kid_friendly": True,
        "served": "hot",
    },
    "Chili Chill-Chaser": {
        "description": "hot cocoa with cinnamon and a little chili",
        "prices": {"small": 4.50, "large": 5.50},
        "contains": ["dairy"],
        "kid_friendly": False,  # spicy
        "served": "hot",
    },
    "The Nutcracker Sweet": {
        "description": "hazelnut hot cocoa",
        "prices": {"small": 4.50, "large": 5.50},
        "contains": ["dairy", "nuts"],
        "kid_friendly": True,
        "served": "hot",
    },
    "Midnight Sleigh Ride": {
        "description": "dark hot cocoa made with oat milk (dairy-free, vegan)",
        "prices": {"small": 4.50, "large": 5.50},
        "contains": [],
        "kid_friendly": True,
        "served": "hot",
    },
    "Polar Plunge": {
        "description": "frozen hot chocolate",
        "prices": {"small": 5.00, "large": 6.00},
        "contains": ["dairy"],
        "kid_friendly": True,
        "served": "cold",
    },
    "Gingerbread Hearth": {
        "description": "hot cocoa with gingerbread spices and a hint of molasses",
        "prices": {"small": 4.75, "large": 5.75},
        "contains": ["dairy"],
        "kid_friendly": True,
        "served": "hot",
    },
}

SIZES = ["small", "large"]

# ===== TOPPINGS =====
TOPPINGS = {
    "Snowdrift": {
        "description": "whipped cream",
        "price": 0.75,
        "contains": ["dairy"],
    },
    "Tiny Snowballs": {
        "description": "marshmallows",
        "price": 0.50,
        "contains": ["gelatin (not vegetarian)"],
    },
}

# ===== CAFÉ INFO =====
CAFE_INFO = {
    "name": "Cozy Cocoa Café",
    "opens": "7:00 am",
    "closes": "7:00 pm",
    "open_days": "every day",
    "closed_on": ["December 25"],
    "time_zone": "America/Los_Angeles",  # US Pacific
}

# ===== DAILY SPECIALS =====
# One drink per weekday. No discount, just a recommendation.
DAILY_SPECIALS = {
    "Monday": "Candy Cane Lane",
    "Tuesday": "Chili Chill-Chaser",
    "Wednesday": "The Nutcracker Sweet",
    "Thursday": "Midnight Sleigh Ride",
    "Friday": "Polar Plunge",
    "Saturday": "The Fireside Classic",
    "Sunday": "Candy Cane Lane",
}


# ===== HELPERS =====
def find_drink(name: str) -> str | None:
    """Return the drink's exact menu name (case-insensitive match), or None."""
    for drink_name in DRINKS:
        if drink_name.lower() == name.strip().lower():
            return drink_name
    return None


def find_topping(name: str) -> str | None:
    """Return the topping's exact menu name (case-insensitive match), or None."""
    for topping_name in TOPPINGS:
        if topping_name.lower() == name.strip().lower():
            return topping_name
    return None


def item_price(item: dict) -> float:
    """Price of one drink in its size, plus its toppings."""
    price = DRINKS[item["drink"]]["prices"][item["size"]]
    for topping in item["toppings"]:
        price += TOPPINGS[topping]["price"]
    return round(price, 2)
