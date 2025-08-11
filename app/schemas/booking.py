# app/schemas/booking.py
from pydantic import BaseModel
from datetime import date

class BookingCreate(BaseModel):
    user_id: int
    date: date
    time_slot: str
    service_type: str

class BookingOut(BookingCreate):
    id: int

    class Config:
        orm_mode = True