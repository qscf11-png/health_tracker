from sqlmodel import Field, SQLModel, Relationship
from typing import Optional, List
from datetime import date, datetime

class UserBase(SQLModel):
    username: str = Field(index=True, unique=True)
    email: str = Field(index=True, unique=True)
    
    # 基本資料與目標設定
    gender: str = Field(description="male or female")
    height_cm: float
    target_weight: Optional[float] = None
    activity_level: str = Field(description="sedentary, light, moderate, active, very_active")
    goal: str = Field(description="lose, maintain, gain", default="maintain")

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # 關聯
    weight_records: List["WeightRecord"] = Relationship(back_populates="user")
    diet_records: List["DietRecord"] = Relationship(back_populates="user")
    water_records: List["WaterRecord"] = Relationship(back_populates="user")

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int
    created_at: datetime

class WeightRecordBase(SQLModel):
    weight_kg: float
    body_fat_percentage: Optional[float] = None
    record_date: date = Field(default_factory=date.today)

class WeightRecord(WeightRecordBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    
    # 關聯
    user: User = Relationship(back_populates="weight_records")

class WeightRecordCreate(WeightRecordBase):
    pass

class WeightRecordRead(WeightRecordBase):
    id: int
    user_id: int

# --- Phase 2 Models ---

class DietRecordBase(SQLModel):
    food_name: str
    calories: float
    protein_g: Optional[float] = 0
    carbs_g: Optional[float] = 0
    fat_g: Optional[float] = 0
    record_date: date = Field(default_factory=date.today)
    meal_type: str = Field(description="breakfast, lunch, dinner, snack")

class DietRecord(DietRecordBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    
    # 關聯
    user: User = Relationship(back_populates="diet_records")

class DietRecordCreate(DietRecordBase):
    pass

class DietRecordRead(DietRecordBase):
    id: int
    user_id: int

class WaterRecordBase(SQLModel):
    amount_ml: int
    record_date: date = Field(default_factory=date.today)

class WaterRecord(WaterRecordBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    
    # 關聯
    user: User = Relationship(back_populates="water_records")

class WaterRecordCreate(WaterRecordBase):
    pass

class WaterRecordRead(WaterRecordBase):
    id: int
    user_id: int

class Token(SQLModel):
    access_token: str
    token_type: str

class TokenData(SQLModel):
    username: Optional[str] = None
