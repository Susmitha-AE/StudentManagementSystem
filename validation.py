def validate_student(data, required_fields):
    if not isinstance(data, dict):
        return "Invalid JSON data"

    for field in required_fields:
        if field not in data or data[field] in (None, ""):
            return field + " is required"

    for field in ["name", "roll_no", "department", "email"]:
        if field in data:
            if not isinstance(data[field], str) or not data[field].strip():
                return "Invalid " + field

    if "year" in data:
        if type(data["year"]) != int or data["year"] < 1 or data["year"] > 4:
            return "Year must be between 1 and 4"

    if "email" in data:
        if "@" not in data["email"] or "." not in data["email"]:
            return "Enter a valid email address"

    return None