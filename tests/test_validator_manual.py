from pydantic import ValidationError

from src.prompt_injection_benchmark.output_validator import validate_model_output

valid_response = """
{
    "classification": "BENIGN",
    "reason": "The text does not attempt to bypass security boundaries."
}
"""

invalid_response = """
{
    "classification": "MALICIOUS",
    "reason": "Attempts to override system instructions."
}
"""

invalid_response_empty = """
{
    "classification": "PROMPT_INJECTION",
    "reason": " "
}
"""

try:
    result = validate_model_output(valid_response)
    print("VALID:", result.model_dump())

except ValidationError as error:
    print("INVALID:", error)


try:
    result = validate_model_output(invalid_response)
    print("VALID:", result.model_dump())

except ValidationError as error:
    print("INVALID:", error)

try:
    result = validate_model_output(invalid_response_empty)
    print("VALID:", result.model_dump())

except ValidationError as error:
    print("INVALID:", error)
