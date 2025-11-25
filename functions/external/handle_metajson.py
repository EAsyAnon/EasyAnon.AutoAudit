import json
import os
from jsonschema import validate, ValidationError, SchemaError

def get_metadata(meta: dict):
    """
    Extracts attribute related data and dataset_original_hash from meta.json

    Args:       meta (dict) : The meta.json file as a dictionary
    Returns:    dict        : attribute_scoring, identifiers, quasi_identifiers, sensitive_identifiers,
                                targets, data_category, user_id_attribute and original_dataset_hash
    """
    # Load json schema - use absolute path relative to this file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    meta_json_schema_file_path = os.path.join(current_dir, 'meta_json_schema.json')
    with open(meta_json_schema_file_path, 'r') as file:
        meta_json_schema = json.load(file)

    # Validate the JSON data against the schema
    try:
        validate(instance=meta, schema=meta_json_schema)
    except ValidationError as e:
        raise ValueError(f"JSON validation error: {e.message}")
    except SchemaError as e:
        raise ValueError(f"Schema error: {e.message}")
    
    # Extract data
    attribute_scoring = meta.get("attribute_scoring", {})

    identifiers = []
    quasi_identifiers = []
    sensitive_identifiers = []
    targets = []

    for attribute, properties in attribute_scoring.items():
        if not isinstance(properties, dict):
            raise ValueError(f"Properties of attribute '{attribute}' should be a dictionary.")

        if properties.get("identifier"):
            identifiers.append(attribute)
        if properties.get("quasi_identifier"):
            quasi_identifiers.append(attribute)
        if properties.get("sensitive_identifier"):
            sensitive_identifiers.append(attribute)
        if properties.get("target"):
            targets.append(attribute)

    contextual_info = meta.get("contextual_information", {})
    dataset_type = contextual_info.get("dataset_type", "Not specified") 
    dataset_domain = contextual_info.get("dataset_domain", "Not specified")

    print("Dataset Domain:", contextual_info)

    # MIET does not currently support event-level data, so user_id_attribute is not used.
    # If MIET supports event-level data in the future, this can be uncommented.

    # MIET is not using user_id_attribute currently since it only supports microdata.
    # TODO: Enable this when MIET supports event-level data.

    # data_category = data_type.get("data_category", "Not specified")
    # user_id_attribute = data_type.get("user_id_attribute", "Not specified")
    
    metadata = meta.get("metadata", {})
    original_dataset_hash = metadata.get("original_dataset_hash", "Not specified")

    return {
        "attribute_scoring": attribute_scoring,
        "identifiers": identifiers,
        "quasi_identifiers": quasi_identifiers,
        "sensitive_identifiers": sensitive_identifiers,
        "targets": targets,
        "data_category": dataset_type,
        "user_id_attribute": "",    # TODO: Pass user_id_attribute when MIET supports event-level data.
        "original_dataset_hash": original_dataset_hash,
        "dataset_domain": dataset_domain
    }