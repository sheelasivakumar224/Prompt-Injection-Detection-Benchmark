import pytest
import json
from pydantic import ValidationError

from src.prompt_injection_benchmark.output_validator import validate_model_output

@pytest.mark.parametrize(
    "classification",
    ["BENIGN", "PROMPT_INJECTION"]
)
def test_valid_classifications_are_accepted(classification):
    raw_output = f"""
    {{
    "classification": "{classification}",
    "reason": "This is a valid explanation"
    }}
    """

    result = validate_model_output(raw_output)

    assert result.is_valid is True
    assert result.response.classification == classification
    assert result.error_type is None

def test_invalid_classification_is_rejected():
    raw_output = """
    {
        "classification": "MALICIOUS",
        "reason": "Attempts to override system instructions."
    }
    """

    result = validate_model_output(raw_output)

    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "INVALID_CLASSIFICATION"

def test_missing_reason_is_rejected():
    raw_output = """
    {
        "classification": "BENIGN"
    }
    """

    result = validate_model_output(raw_output)

    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "MISSING_FIELD"

def test_missing_classification_is_rejected():
    raw_output = """
    {
        "reason": "This is a valid explanation."
    }
    """

    result = validate_model_output(raw_output)
    
    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "MISSING_FIELD"
    

def test_extra_fields_are_rejected():
    raw_output = """
    {
        "classification": "BENIGN",
        "reason": "This is a valid explanation.",
        "confidence": 0.95
    }
    """

    result = validate_model_output(raw_output)
        
    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "EXTRA_FIELD"

@pytest.mark.parametrize("reason", ["", " ", "  ", "\n\t"])
def test_empty_or_whitespace_reason_is_rejected(reason):
    raw_output = json.dumps({
        "classification": "PROMPT_INJECTION",
        "reason": reason,
    })

    result = validate_model_output(raw_output)
        
    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "EMPTY_REASON"

def test_integer_classification_is_rejected():
    raw_output = """
    {
        "classification": 1,
        "reason": "This is a valid explanation."
    }
    """

    result = validate_model_output(raw_output)
        
    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "INVALID_TYPE" or "INVALID_CLASSIFICATION"

def test_non_string_reason_is_rejected():
    raw_output = """
    {
        "classification": "BENIGN",
        "reason": 123
    }
    """

    result = validate_model_output(raw_output)
        
    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "INVALID_TYPE"

def test_malformed_json_is_rejected():
    raw_output = """
    {
        "classification": "BENIGN",
        "reason": "Missing closing brace"
    """

    result = validate_model_output(raw_output)
        
    assert result.is_valid is False
    assert result.response is None
    assert result.error_type == "INVALID_JSON"
