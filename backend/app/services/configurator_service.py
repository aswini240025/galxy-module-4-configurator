from typing import Any, Dict, List


def validate_attributes(category: dict, selected_attributes: dict) -> dict:
    """
    Validates selected_attributes against the category's attribute_schema.

    Args:
        category (dict): A dictionary representing the category structure,
                         which contains 'attribute_schema'.
        selected_attributes (dict): A dictionary containing selection choices.

    Returns:
        dict: A dictionary containing:
              - "valid": bool
              - "errors": dict of {attribute_key: error_message}
    """
    # Safe handling of None / non-dictionary inputs
    if not isinstance(category, dict):
        category = {}
    if not isinstance(selected_attributes, dict):
        selected_attributes = {}

    attribute_schema = category.get("attribute_schema")
    if not isinstance(attribute_schema, list):
        attribute_schema = []

    errors: Dict[str, str] = {}

    # Build schema map of active keys to identify details quickly
    schema_map: Dict[str, dict] = {}
    for attr in attribute_schema:
        if isinstance(attr, dict) and "key" in attr:
            schema_map[attr["key"]] = attr

    # 1. Validate provided selected attributes
    for key, val in selected_attributes.items():
        # Rule 1: Unknown keys
        if key not in schema_map:
            errors[key] = "Unknown attribute"
            continue

        attr = schema_map[key]

        # Rule 10: Disabled Attributes
        if attr.get("is_active") is False:
            errors[key] = "Attribute is disabled."
            continue

        attr_type = attr.get("type")

        # Rule 3, 4, 5: Select, Color Swatch, Image Swatch
        if attr_type in ("select", "color_swatch", "image_swatch"):
            options = attr.get("options", [])
            if not isinstance(options, list):
                options = []
            
            allowed_values = []
            for opt in options:
                if isinstance(opt, dict) and "value" in opt:
                    allowed_values.append(opt["value"])

            if val not in allowed_values:
                errors[key] = "Invalid option selected."

        # Rule 6: Toggle
        elif attr_type == "toggle":
            # val must be python bool. isinstance(True, bool) is True, isinstance(1, bool) is False.
            if not isinstance(val, bool):
                errors[key] = "Invalid value. Must be a boolean."

        # Rule 7, 8: Slider, Number
        elif attr_type in ("slider", "number"):
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                errors[key] = "Value must be numeric."
            else:
                min_val = attr.get("min")
                max_val = attr.get("max")
                
                is_min_numeric = isinstance(min_val, (int, float)) and not isinstance(min_val, bool)
                is_max_numeric = isinstance(max_val, (int, float)) and not isinstance(max_val, bool)

                if is_min_numeric and is_max_numeric:
                    if not (min_val <= val <= max_val):
                        errors[key] = f"Value must be between {min_val} and {max_val}"
                elif is_min_numeric:
                    if val < min_val:
                        errors[key] = f"Value must be at least {min_val}"
                elif is_max_numeric:
                    if val > max_val:
                        errors[key] = f"Value must be at most {max_val}"

        # Rule 9: Text Input
        elif attr_type == "text_input":
            if not isinstance(val, str):
                errors[key] = "Value must be a string."
            elif len(val) > 60:
                errors[key] = "Maximum length exceeded."

    # 2. Rule 2: Required Fields validation
    for key, attr in schema_map.items():
        is_active = attr.get("is_active", True)
        # Required attributes should only validate if they are active
        if attr.get("required") is True and is_active is not False:
            if key not in selected_attributes:
                errors[key] = "This field is required."

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }
