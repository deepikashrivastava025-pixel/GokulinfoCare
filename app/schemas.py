from pydantic import BaseModel, EmailStr, Field
from datetime import date, datetime
from typing import Optional


class PatientCreate(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: date
    email: EmailStr
    glucose: float = Field(..., gt=0)
    haemoglobin: float = Field(..., gt=0)
    cholesterol: float = Field(..., gt=0)


class PatientUpdate(PatientCreate):
    pass


class PatientResponse(PatientCreate):
    id: int
    remarks: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
