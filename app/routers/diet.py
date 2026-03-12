from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, func
from typing import List
from app.database import get_session
from app.models import User, DietRecord, DietRecordCreate, DietRecordRead
from app.core.dependencies import get_current_user
from datetime import date

router = APIRouter(prefix="/diet", tags=["diet"])

@router.post("/", response_model=DietRecordRead)
def create_diet_record(
    record: DietRecordCreate, 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    db_record = DietRecord.model_validate(record, update={"user_id": current_user.id})
    session.add(db_record)
    session.commit()
    session.refresh(db_record)
    return db_record

@router.get("/", response_model=List[DietRecordRead])
def get_diet_records(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    target_date: date = date.today()
):
    records = session.exec(
        select(DietRecord)
        .where(DietRecord.user_id == current_user.id)
        .where(DietRecord.record_date == target_date)
    ).all()
    return records

@router.get("/summary")
def get_diet_summary(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    target_date: date = date.today()
):
    results = session.exec(
        select(
            func.sum(DietRecord.calories).label("total_calories"),
            func.sum(DietRecord.protein_g).label("total_protein"),
            func.sum(DietRecord.carbs_g).label("total_carbs"),
            func.sum(DietRecord.fat_g).label("total_fat")
        )
        .where(DietRecord.user_id == current_user.id)
        .where(DietRecord.record_date == target_date)
    ).first()
    
    return {
        "date": target_date,
        "summary": {
            "calories": results[0] or 0,
            "protein": results[1] or 0,
            "carbs": results[2] or 0,
            "fat": results[3] or 0
        }
    }
