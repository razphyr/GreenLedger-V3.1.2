VALID_DEPARTMENTS = {
    "ENG": "Engineering",
    "MFG / OPS": "Manufacturing & Operations",
    "IT": "Information Technology",
    "SCM": "Supply Chain Management",
    "SMG / SALES & MKT": "Sales, Marketing & Communications",
    "FIN": "Finance",
    "HR": "Human Resources",
    "LEG / CORP": "Legal & Corporate Services"
}

VALID_CATEGORIES = {
    "PC": "Paper & Cardboard",
    "P": "Plastics",
    "MG": "Metal & Glass",
    "OEW": "Office E-Waste"
}

VALID_CONDITIONS = [
    "Clean & Dry",
    "Contains Liquid / Food Residue",
    "Greasy / Wet / Broken",
    "Electronic / Battery Item"
]


def validate_input(employee_name, department_code, category_code, weight_raw, waste_condition):
    """Checks required fields and ensures weight > 0."""
    if not employee_name or not employee_name.strip():
        return False, "Please enter your Name before submitting.", 0.0

    if department_code not in VALID_DEPARTMENTS:
        return False, "Please select a valid Department / Team Code.", 0.0

    if category_code not in VALID_CATEGORIES:
        return False, "Please select a valid Category Code (PC, P, MG, or OEW).", 0.0

    if waste_condition not in VALID_CONDITIONS:
        return False, "Please select a valid Waste Condition.", 0.0

    try:
        weight_kg = float(weight_raw)
        if weight_kg <= 0:
            return False, "Weight must be greater than 0 kg.", 0.0
    except (ValueError, TypeError):
        return False, "Please enter a valid numeric weight in kg.", 0.0

    return True, "", round(weight_kg, 3)


def classify_waste(category_code, waste_condition):
    """Routes waste into Recyclable, Prep Required - Rinse, Not Recyclable, or E-Waste Collection."""
    if category_code == "OEW":
        return (
            "E-Waste Collection",
            "blue",
            "Place batteries, cables, or broken office electronics strictly into the Office E-Waste Box (OEW-01)."
        )

    if waste_condition == "Greasy / Wet / Broken":
        return (
            "Not Recyclable",
            "red",
            "Contaminated or hazardous item. Dispose into the General Waste Bin so it does not ruin clean recyclables."
        )

    if waste_condition == "Contains Liquid / Food Residue":
        if category_code == "PC":
            return (
                "Not Recyclable",
                "red",
                "Soiled or wet paper/cardboard cannot be recycled. Place into the General Waste Bin."
            )
        else:
            bin_name = "Orange Bin (Plastics)" if category_code == "P" else "Brown/Metal-Glass Bin"
            return (
                "Prep Required - Rinse",
                "amber",
                f"Empty liquid/food residue and rinse at the pantry sink first, then place into the {bin_name}."
            )

    if waste_condition == "Clean & Dry":
        if category_code == "PC":
            return (
                "Recyclable",
                "green",
                "Clean & dry! Flatten cardboard/paper and place directly into the Blue Recycling Bin."
            )
        elif category_code == "P":
            return (
                "Recyclable",
                "green",
                "Clean & dry! Place directly into the Orange Recycling Bin."
            )
        elif category_code == "MG":
            return (
                "Recyclable",
                "green",
                "Clean & dry! Place cans or intact glass bottles directly into the Metal & Glass Bin."
            )

    return (
        "Not Recyclable",
        "red",
        "Uncertain condition. Dispose into General Waste to prevent bin contamination."
    )