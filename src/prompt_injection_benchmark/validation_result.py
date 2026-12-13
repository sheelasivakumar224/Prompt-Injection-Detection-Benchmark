from dataclasses import dataclass
from typing import Literal, TYPE_CHECKING

if TYPE_CHECKING:
    from src.prompt_injection_benchmark.output_validator import ModelResponse

ErrorType = Literal[
    "INVALID_JSON",
    "INVALID_CLASSIFICATION",
    "MISSING_FIELD",
    "EXTRA_FIELD",
    "EMPTY_REASON",
    "INVALID_TYPE",
    "SCHEMA_VIOLATION"
]

@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    response: "ModelResponse | None"
    error_type: ErrorType | None
    error_message: str | None
    raw_output: str
    
    def __post_init__(self):
        if self.is_valid:
            if self.response is None or self.error_type is not None:
                raise ValueError("Valid results must contain a response and no error.")
        else:
            if self.response is not None or self.error_type is None:
                raise ValueError("Invalid results must contain an error and no response.")