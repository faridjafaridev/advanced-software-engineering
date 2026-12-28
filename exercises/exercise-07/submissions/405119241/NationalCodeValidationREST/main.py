"""REST API for the national code validation component from Exercise 03."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, ConfigDict, Field, StrictStr
import uvicorn

from national_code_validator import NationalCodeValidator


app = FastAPI(
    title="National Code Validation API",
    version="1.0.0",
    description=(
        "Checks the format of an Iranian national code using the component "
        "from Exercise 03. It checks exactly ten ASCII digits only. "
        "It does not check the checksum, registration or identity. "
        "The service does not store submitted codes."
    ),
)


class ValidationRequest(BaseModel):
    # A string preserves leading zeros. Invalid strings must reach the validator.
    model_config = ConfigDict(extra="forbid")
    code: StrictStr = Field(
        description="Candidate national code as text. Use fictional examples.",
        examples=["0123456789", "123456789A"],
    )


class ValidationResult(BaseModel):
    is_valid: bool = Field(description="Whether the two format rules are satisfied.")
    message: str = Field(description="Result or reason for format rejection.")


class ErrorResponse(BaseModel):
    error: str


class HealthResponse(BaseModel):
    status: str


REQUEST_ERROR = 'Send a JSON object containing only the string field "code".'


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    # Do not echo raw submitted values, including in error descriptions.
    return JSONResponse(status_code=422, content={"error": REQUEST_ERROR})


@app.get("/", include_in_schema=False)
def home():
    """Open the interactive API documentation."""
    return RedirectResponse("/docs")


@app.get("/health", response_model=HealthResponse, tags=["Service"])
def health():
    """Check that the web service is running."""
    return {"status": "ok"}


@app.post(
    "/validations",
    response_model=ValidationResult,
    tags=["Validation"],
    summary="Validate national code format",
    responses={
        200: {
            "description": "Validation completed. The code may be valid or invalid.",
            "content": {
                "application/json": {
                    "examples": {
                        "valid": {"value": {
                            "is_valid": True,
                            "message": "National code format is valid.",
                        }},
                        "invalid": {"value": {
                            "is_valid": False,
                            "message": "National code must contain only digits from 0 to 9.",
                        }},
                    }
                }
            },
        },
        422: {
            "model": ErrorResponse,
            "description": "The request body does not match the API contract.",
            "content": {
                "application/json": {
                    "example": {"error": REQUEST_ERROR}
                }
            },
        },
    },
)
def validate_national_code(request: ValidationRequest):
    """Check the format. No checksum, identity lookup or persistent storage."""
    valid, message = NationalCodeValidator.validate(request.code)
    return ValidationResult(is_valid=valid, message=message)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
