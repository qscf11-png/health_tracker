from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from app.database import get_session
from app.models import User, WeightRecord, WeightRecordCreate, WeightRecordRead
from app.core.dependencies import get_current_user
from app.core.utils import calculate_bmr, calculate_tdee, get_goal_calories
from datetime import date

router = APIRouter(prefix="/records", tags=["records"])

@router.post("/", response_model=WeightRecordRead)
def create_weight_record(
    record: WeightRecordCreate, 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    db_record = WeightRecord.model_validate(record, update={"user_id": current_user.id})
    session.add(db_record)
    session.commit()
    session.refresh(db_record)
    return db_record

@router.get("/", response_model=List[WeightRecordRead])
def get_weight_records(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    records = session.exec(select(WeightRecord).where(WeightRecord.user_id == current_user.id).order_by(WeightRecord.record_date.desc())).all()
    return records

@router.get("/dashboard")
def get_user_dashboard(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    latest_record = session.exec(
        select(WeightRecord)
        .where(WeightRecord.user_id == current_user.id)
        .order_by(WeightRecord.record_date.desc())
    ).first()
    
    if not latest_record:
        return {"message": "No weight records yet", "user": current_user}
        
    # 計算最新指標 (這裡我們先預設一個年齡 30 歲，若需精確應加回 User model 中)
    age = 30
    bmr = calculate_bmr(current_user.gender, latest_record.weight_kg, current_user.height_cm, age)
    tdee = calculate_tdee(bmr, current_user.activity_level)
    target_calories = get_goal_calories(tdee, current_user.goal)
    
    return {
        "user_info": {
            "username": current_user.username,
            "goal": current_user.goal,
            "target_weight": current_user.target_weight
        },
        "latest_metrics": {
            "weight_kg": latest_record.weight_kg,
            "body_fat_percentage": latest_record.body_fat_percentage,
            "bmr": round(bmr, 2),
            "tdee": round(tdee, 2),
            "suggested_daily_calories": round(target_calories, 2)
        }
    }
