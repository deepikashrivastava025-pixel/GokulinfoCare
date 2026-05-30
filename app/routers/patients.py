import re
from datetime import date
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db
from ..services.ai_service import analyze_health

router = APIRouter()
_TEMPLATES_DIR = str(Path(__file__).resolve().parent.parent.parent / "templates")
templates = Jinja2Templates(directory=_TEMPLATES_DIR)

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _validate_form(form: dict, db: Session, exclude_id: int = None) -> tuple[dict, dict]:
    """Validate raw form data; return (cleaned_values, errors)."""
    errors: dict = {}
    cleaned: dict = {}

    # Full name
    full_name = form.get("full_name", "").strip()
    if not full_name:
        errors["full_name"] = "Full name is required."
    else:
        cleaned["full_name"] = full_name

    # Date of birth
    dob_str = form.get("date_of_birth", "").strip()
    if not dob_str:
        errors["date_of_birth"] = "Date of birth is required."
    else:
        try:
            dob = date.fromisoformat(dob_str)
            if dob >= date.today():
                errors["date_of_birth"] = "Date of birth cannot be today or a future date."
            else:
                cleaned["date_of_birth"] = dob
        except ValueError:
            errors["date_of_birth"] = "Invalid date format."

    # Email
    email = form.get("email", "").strip().lower()
    if not email or not EMAIL_RE.match(email):
        errors["email"] = "A valid email address is required."
    else:
        existing = crud.get_patient_by_email(db, email)
        if existing and existing.id != exclude_id:
            errors["email"] = "A patient with this email already exists."
        else:
            cleaned["email"] = email

    # Numeric blood-test values
    for field, label in [("glucose", "Glucose"), ("haemoglobin", "Haemoglobin"), ("cholesterol", "Cholesterol")]:
        raw = form.get(field, "").strip()
        try:
            val = float(raw)
            if val <= 0:
                errors[field] = f"{label} must be a positive number."
            else:
                cleaned[field] = val
        except (ValueError, TypeError):
            errors[field] = f"{label} must be a numeric value."

    return cleaned, errors


# ─────────────────────────────────────────────────────────────────────────────
# HTML routes  (starlette 1.x API: TemplateResponse(request, name, context))
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse)
def list_patients(request: Request, db: Session = Depends(get_db)):
    patients = crud.get_patients(db)
    return templates.TemplateResponse(request, "index.html", {"patients": patients})


@router.get("/patients/create", response_class=HTMLResponse)
def create_form(request: Request):
    return templates.TemplateResponse(request, "create.html", {
        "today": date.today().isoformat(),
    })


@router.post("/patients/create", response_class=HTMLResponse)
async def create_submit(request: Request, db: Session = Depends(get_db)):
    form = dict(await request.form())
    cleaned, errors = _validate_form(form, db)

    if errors:
        return templates.TemplateResponse(request, "create.html", {
            "today": date.today().isoformat(),
            "errors": errors,
            "form_data": form,
        })

    remarks = analyze_health(cleaned["glucose"], cleaned["haemoglobin"], cleaned["cholesterol"])
    patient_in = schemas.PatientCreate(**cleaned)
    crud.create_patient(db, patient_in, remarks=remarks)
    return RedirectResponse(url="/", status_code=303)


@router.get("/patients/{patient_id}", response_class=HTMLResponse)
def view_patient(request: Request, patient_id: int, db: Session = Depends(get_db)):
    patient = crud.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return templates.TemplateResponse(request, "detail.html", {"patient": patient})


@router.get("/patients/{patient_id}/edit", response_class=HTMLResponse)
def edit_form(request: Request, patient_id: int, db: Session = Depends(get_db)):
    patient = crud.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return templates.TemplateResponse(request, "edit.html", {
        "patient": patient,
        "today": date.today().isoformat(),
    })


@router.post("/patients/{patient_id}/edit", response_class=HTMLResponse)
async def edit_submit(request: Request, patient_id: int, db: Session = Depends(get_db)):
    patient = crud.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    form = dict(await request.form())
    cleaned, errors = _validate_form(form, db, exclude_id=patient_id)

    if errors:
        return templates.TemplateResponse(request, "edit.html", {
            "patient": patient,
            "today": date.today().isoformat(),
            "errors": errors,
            "form_data": form,
        })

    remarks = analyze_health(cleaned["glucose"], cleaned["haemoglobin"], cleaned["cholesterol"])
    patient_in = schemas.PatientUpdate(**cleaned)
    crud.update_patient(db, patient_id, patient_in, remarks=remarks)
    return RedirectResponse(url=f"/patients/{patient_id}", status_code=303)


@router.post("/patients/{patient_id}/delete")
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = crud.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    crud.delete_patient(db, patient_id)
    return RedirectResponse(url="/", status_code=303)


# ─────────────────────────────────────────────────────────────────────────────
# JSON API endpoints (bonus — useful for testing / external integration)
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/api/patients", response_model=List[schemas.PatientResponse])
def api_list(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_patients(db, skip=skip, limit=limit)


@router.get("/api/patients/{patient_id}", response_model=schemas.PatientResponse)
def api_get(patient_id: int, db: Session = Depends(get_db)):
    patient = crud.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient
