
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

"""
GALXY E-Commerce Customization Platform
Configurator Service

Handles server-side validation of customer-selected attributes against category schemas.
Ensures zero arbitrary data injection, validates required fields, enforces option membership,
boolean types, numerical slider bounds, and text input lengths.
"""

from typing import Any, Dict, List, Union


def _get_attribute_map(schema: Any) -> Dict[str, Dict[str, Any]]:
    """
    Convert schema into a dictionary mapping attribute key -> attribute definition.
    Supports list-of-dicts and dict-of-dicts schema formats.
    """
    attr_map: Dict[str, Dict[str, Any]] = {}
    if isinstance(schema, dict):
        for k, v in schema.items():
            if isinstance(v, dict):
                key = str(v.get("key") or v.get("id") or k)
                attr_map[key] = v
    elif isinstance(schema, list):
        for item in schema:
            if isinstance(item, dict):
                key = item.get("key") or item.get("id") or item.get("name") or item.get("attribute_key")
                if key is not None:
                    attr_map[str(key)] = item
    return attr_map


def validate_attributes(category: Dict[str, Any], selected_attributes: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate customer-selected attributes against the category schema.

    Args:
        category (Dict[str, Any]): Category document containing 'attribute_schema'.
        selected_attributes (Dict[str, Any]): Dictionary of customer selections.

    Returns:
        Dict[str, Any]: Exact contract structure:
            {
                "valid": bool,
                "errors": Dict[str, str]
            }
    """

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

    errors: Dict[str, str] = {}

    schema = category.get("attribute_schema")
    if schema is None:
        schema = category.get("attributes", [])

    attr_map = _get_attribute_map(schema)

    # 1. Check for unknown keys or disabled attributes in selected_attributes
    for sel_key, sel_val in selected_attributes.items():
        if sel_key not in attr_map:
            errors[str(sel_key)] = f"Unknown attribute '{sel_key}' is not permitted for this category."
            continue

        attr_def = attr_map[sel_key]

        # Check if disabled by admin
        if attr_def.get("is_active") is False or str(attr_def.get("is_active")).lower() in ("false", "0"):
            errors[str(sel_key)] = f"Attribute '{sel_key}' is currently disabled."
            continue

        # If selected value is None or empty, we handle required check below
        if sel_val is None or sel_val == "":
            continue

        attr_type = str(attr_def.get("type", "")).lower().strip()
        if not attr_type:
            if "options" in attr_def and attr_def["options"]:
                attr_type = "select"
            elif "price_formula" in attr_def:
                attr_type = "slider"
            elif isinstance(sel_val, bool):
                attr_type = "toggle"

        attr_label = str(attr_def.get("label") or attr_def.get("name") or sel_key)

        # 4.1 Option matching for select / color_swatch / image_swatch
        if attr_type in ("select", "color_swatch", "image_swatch", "dropdown", "radio"):
            options = attr_def.get("options", [])
            valid_vals = []
            matched = False

            if isinstance(options, list):
                for opt in options:
                    if isinstance(opt, dict):
                        opt_val = opt.get("value") if opt.get("value") is not None else (opt.get("id") if opt.get("id") is not None else opt.get("key"))
                        if opt_val is not None:
                            valid_vals.append(str(opt_val).lower())
                            if str(opt_val).lower() == str(sel_val).lower():
                                matched = True
                                break
                        opt_lbl = opt.get("label") or opt.get("name")
                        if opt_lbl is not None and str(opt_lbl).lower() == str(sel_val).lower():
                            matched = True
                            break
                    elif opt is not None and str(opt).lower() == str(sel_val).lower():
                        matched = True
                        break
            elif isinstance(options, dict):
                if str(sel_val) in options or str(sel_val).lower() in [str(k).lower() for k in options.keys()]:
                    matched = True

            if not matched:
                errors[str(sel_key)] = f"Invalid option '{sel_val}' for attribute '{attr_label}'."

        # 4.1 Boolean check for toggle
        elif attr_type in ("toggle", "boolean", "checkbox"):
            if not isinstance(sel_val, bool):
                errors[str(sel_key)] = f"Attribute '{attr_label}' must be strictly boolean."

        # 4.1 Numerical bounds check for slider / number
        elif attr_type in ("slider", "number", "range"):
            if isinstance(sel_val, bool):
                errors[str(sel_key)] = f"Attribute '{attr_label}' must be numeric."
            else:
                try:
                    num_val = float(sel_val)
                    min_val = attr_def.get("min")
                    max_val = attr_def.get("max")

                    if min_val is not None and num_val < float(min_val):
                        errors[str(sel_key)] = f"Value for '{attr_label}' must be at least {min_val}."
                    if max_val is not None and num_val > float(max_val):
                        errors[str(sel_key)] = f"Value for '{attr_label}' must not exceed {max_val}."
                except (ValueError, TypeError):
                    errors[str(sel_key)] = f"Attribute '{attr_label}' must be numeric."

        # 4.1 Server-side max length check for text_input
        elif attr_type in ("text_input", "text", "textarea"):
            if isinstance(sel_val, (list, dict)):
                errors[str(sel_key)] = f"Attribute '{attr_label}' must be text."
            else:
                max_len = attr_def.get("max_length", 60)
                try:
                    max_len_int = int(max_len)
                except (ValueError, TypeError):
                    max_len_int = 60
                if len(str(sel_val)) > max_len_int:
                    errors[str(sel_key)] = f"Text input for '{attr_label}' exceeds maximum length of {max_len_int} characters."

    # 2. Check required attributes
    for attr_key, attr_def in attr_map.items():
        if attr_def.get("is_active") is False or str(attr_def.get("is_active")).lower() in ("false", "0"):
            continue
        if attr_def.get("required") is True or str(attr_def.get("required")).lower() in ("true", "1"):
            sel_val = selected_attributes.get(attr_key)
            if sel_val is None or sel_val == "":
                attr_label = str(attr_def.get("label") or attr_def.get("name") or attr_key)
                if attr_key not in errors:
                    errors[str(attr_key)] = f"Required attribute '{attr_label}' is missing."


    return {
        "valid": len(errors) == 0,
        "errors": errors
    }
