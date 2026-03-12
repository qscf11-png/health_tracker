from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, func
from typing import List
from app.database import get_session
from app.models import User, WaterRecord, WaterRecordCreate, WaterRecordRead
from app.core.dependencies import get_current_user
from datetime import date

router = APIRouter(prefix="/water", tags=["water"])

@router.post("/", response_model=WaterRecordRead)
def create_water_record(
    record: WaterRecordCreate, 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    db_record = WaterRecord.model_validate(record, update={"user_id": current_user.id})
    session.add(db_record)
    session.commit()
    session.refresh(db_record)
    return db_record

@router.get("/", response_model=List[WaterRecordRead])
def get_water_records(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    target_date: date = date.today()
):
    records = session.exec(
        select(WaterRecord)
        .where(WaterRecord.user_id == current_user.id)
        .where(WaterRecord.record_date == target_date)
    ).all()
    return records

@router.get("/summary")
def get_water_summary(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    target_date: date = date.today()
):
    total_amount = session.exec(
        select(func.sum(WaterRecord.amount_ml))
        .where(WaterRecord.user_id == current_user.id)
        .where(WaterRecord.record_date == target_date)
    ).one()
    
    return {
        "date": target_date,
        "total_amount_ml": total_amount or 0
    }
