from pydantic import BaseModel, Field, validator

class EmployeeCreate(BaseModel):
    name: str
    age: int = Field(..., ge=0, le=100)
    gender: str
    mobile: str

    @validator("gender")
    def validate_gender(cls, v):
        if v.upper() not in ("M", "F"):
            raise ValueError("Gender must be 'M' or 'F'")
        return v.upper()

    @validator("mobile")
    def validate_mobile(cls, v):
        if not v.isdigit() or len(v) != 10:
            raise ValueError("Mobile number must be exactly 10 digits")
        return v