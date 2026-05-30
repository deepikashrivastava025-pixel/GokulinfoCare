from sqlalchemy.orm import Session
from . import models, schemas


def get_patients(db: Session, skip: int = 0, limit: int = 200):
    return db.query(models.Patient).order_by(models.Patient.id.desc()).offset(skip).limit(limit).all()


def get_patient(db: Session, patient_id: int):
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()


def get_patient_by_email(db: Session, email: str):
    return db.query(models.Patient).filter(models.Patient.email == email).first()


def create_patient(db: Session, patient: schemas.PatientCreate, remarks: str = None):
    db_patient = models.Patient(**patient.model_dump(), remarks=remarks)
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient


def update_patient(db: Session, patient_id: int, patient: schemas.PatientUpdate, remarks: str = None):
    db_patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not db_patient:
        return None
    for field, value in patient.model_dump().items():
        setattr(db_patient, field, value)
    if remarks is not None:
        db_patient.remarks = remarks
    db.commit()
    db.refresh(db_patient)
    return db_patient


def delete_patient(db: Session, patient_id: int):
    db_patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if db_patient:
        db.delete(db_patient)
        db.commit()
    return db_patient
