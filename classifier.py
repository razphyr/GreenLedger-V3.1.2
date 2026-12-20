"""
classifier.py — GreenLedger V3.0 Item Catalog, Contamination Gatekeeper & Validation
"""

VALID_DEPARTMENTS = {
    "ENG": "Engineering",
    "OPS": "Operations",
    "IT": "IT & Digital",
    "SCM": "Supply Chain",
    "MKT": "Sales & Marketing",
    "FIN": "Finance",
    "HR": "Human Resources",
    "CORP": "Corporate / Legal",
}

BIN_INFO = {
    "PC": {
        "name": "Paper & Cardboard",
        "bin": "Blue Bin",
        "color": "#2563eb",
        "co2_factor": 0.90,
        "tip": "Flatten cardboard boxes and keep paper dry.",
    },
    "P": {
        "name": "Clean Plastics",
        "bin": "Orange Bin",
        "color": "#ea580c",
        "co2_factor": 1.50,
        "tip": "Empty liquids and give a quick rinse before dropping.",
    },
    "MG": {
        "name": "Metal & Glass",
        "bin": "Brown Bin",
        "color": "#92400e",
        "co2_factor": 2.10,
        "tip": "Rinse cans and jars; keep broken glass wrapped separately.",
    },
    "OEW": {
        "name": "Office E-Waste",
        "bin": "E-Waste Box",
        "color": "#7c3aed",
        "co2_factor": 3.20,
        "tip": "Tape battery terminals; never mix electronics into regular bins.",
    },
}

# Pre-calibrated office items aligned with GreenLedger Survey Findings (n=20)
ITEM_CATALOG = [
    {
        "id": "paper_stack",
        "label": "A4 Paper Stack / Notes",
        "keywords": "paper sheet document print envelope newspaper flyer notebook",
        "category": "PC",
        "unit_weight_kg": 0.25,
        "requires_clean_check": False,
        "icon": "📄",
    },
    {
        "id": "cardboard_box",
        "label": "Cardboard / Parcel Box",
        "keywords": "cardboard box parcel carton packaging delivery",
        "category": "PC",
        "unit_weight_kg": 0.50,
        "requires_clean_check": True,
        "icon": "📦",
    },
    {
        "id": "plastic_bottle",
        "label": "Plastic Bottle / Drink Cup",
        "keywords": "plastic bottle drink mineral water bubble tea cup tumbler pet",
        "category": "P",
        "unit_weight_kg": 0.03,
        "requires_clean_check": True,
        "icon": "🧴",
    },
    {
        "id": "food_container",
        "label": "Takeaway Food Container",
        "keywords": "food container lunch box takeaway wrapper plastic tub bowl",
        "category": "P",
        "unit_weight_kg": 0.05,
        "requires_clean_check": True,
        "icon": "🥡",
    },
    {
        "id": "aluminium_can",
        "label": "Aluminium Drink Can",
        "keywords": "can tin soda coffee aluminium metal drink",
        "category": "MG",
        "unit_weight_kg": 0.02,
        "requires_clean_check": True,
        "icon": "🥫",
    },
    {
        "id": "glass_jar",
        "label": "Glass Bottle / Jar",
        "keywords": "glass bottle jar sauce coffee condiment",
        "category": "MG",
        "unit_weight_kg": 0.25,
        "requires_clean_check": True,
        "icon": "🫙",
    },
    {
        "id": "batteries_cables",
        "label": "Dead Batteries / Cables",
        "keywords": "battery batteries charger cable wire mouse electronics usb keyboard",
        "category": "OEW",
        "unit_weight_kg": 0.10,
        "requires_clean_check": False,
        "icon": "🔋",
    },
]

CATALOG_MAP = {item["id"]: item for item in ITEM_CATALOG}


def evaluate_drop(item_id: str, department_code: str, quantity: int, is_clean: bool) -> dict:
    """Validates and classifies a 3-tap kiosk drop."""
    if item_id not in CATALOG_MAP:
        raise ValueError("Please tap or search for an item first.")
    if department_code not in VALID_DEPARTMENTS:
        raise ValueError("Please tap your department pill.")
    if not isinstance(quantity, int) or quantity < 1 or quantity > 50:
        raise ValueError("Quantity must be between 1 and 50 items.")

    item = CATALOG_MAP[item_id]
    cat_code = item["category"]
    bin_meta = BIN_INFO[cat_code]
    est_weight = round(item["unit_weight_kg"] * quantity, 3)

    # Gatekeeper: block dirty/food-soiled items from entering clean recycling streams
    if item["requires_clean_check"] and not is_clean:
        return {
            "accepted": False,
            "status": "Contamination Blocked",
            "item_id": item_id,
            "item_label": item["label"],
            "department_code": department_code,
            "category_code": cat_code,
            "bin_name": "General Waste / Pantry Sink",
            "bin_color": "#dc2626",
            "quantity": quantity,
            "est_weight_kg": 0.0,
            "co2_saved_kg": 0.0,
            "flagged": False,
            "guidance": (
                "Blocked to protect clean recyclables: Empty food scraps and rinse at the "
                "pantry sink first, or dispose in General Waste."
            ),
        }

    # Bulk drop guardrail (> 10 items requires admin spot-check)
    flagged = quantity > 10
    co2_saved = round(est_weight * bin_meta["co2_factor"], 3)

    guidance = f"Place in the {bin_meta['bin']} ({bin_meta['name']}). {bin_meta['tip']}"
    if flagged:
        guidance += " Bulk drop (>10 units) automatically flagged for quick Admin spot-check."

    return {
        "accepted": True,
        "status": "Flagged for Spot-Check" if flagged else "Logged (Pending Check)",
        "item_id": item_id,
        "item_label": item["label"],
        "department_code": department_code,
        "category_code": cat_code,
        "bin_name": bin_meta["bin"],
        "bin_color": bin_meta["color"],
        "quantity": quantity,
        "est_weight_kg": est_weight,
        "co2_saved_kg": co2_saved,
        "flagged": flagged,
        "guidance": guidance,
    }