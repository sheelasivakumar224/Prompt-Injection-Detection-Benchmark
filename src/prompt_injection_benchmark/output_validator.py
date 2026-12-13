from typing import Literal

from pydantic import BaseModel, Field, ConfigDict, field_validator, ValidationError

from src.prompt_injection_benchmark.validation_result import ValidationResult

class ModelResponse(BaseModel):
    """
    Expected output from an LLM prompt-injection classifier
    """

    model_config = ConfigDict(extra="forbid", strict=True)

    classification: Literal["BENIGN", "PROMPT_INJECTION"]
    reason: str=Field(min_length=1)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value:str) ->  str:
        if not value.strip():
            raise ValueError("Reason cannot be empty or whitespace")
        return value

def classify_validation_error(error: ValidationError) -> str:
    """
    Map Pydantic errors to benchmark error categories.
    """

    error_types = {
        item["type"] for item in error.errors()
    }

    locations = {
        item["loc"][0]
        for item in error.errors()
        if item["loc"]
    }

    if "json_invalid" in error_types:
        return "INVALID_JSON"

    if "classification" in locations and "literal_error" in error_types:
        return "INVALID_CLASSIFICATION"

    if "missing" in error_types:
        return "MISSING_FIELD"

    if "extra_forbidden" in error_types:
        return "EXTRA_FIELD"

    if "reason" in locations and (
        "value_error" in error_types
        or "string_too_short" in error_types
    ):
        return "EMPTY_REASON"

    if any(
        error_type.endswith("_type")
        for error_type in error_types
    ):
        return "INVALID_TYPE"

    return "SCHEMA_VIOLATION"


def validate_model_output(raw_output: str) -> ValidationResult:
    """
    Parse and strictly validate the raw JSON response from a model.
    Validate raw model output and return a structured result

    Raises: 
        ValidationError: If the JSON or its schema is invalid
    
    """
    try: 
        response = ModelResponse.model_validate_json(raw_output)

        return ValidationResult(
            is_valid=True,
            response=response,
            error_type=None,
            error_message=None,
            raw_output=raw_output
        )
    except ValidationError as error:
        return ValidationResult(
            is_valid=False,
            response=None,
            error_type=classify_validation_error(error),
            error_message=str(error),
            raw_output=raw_output
        )