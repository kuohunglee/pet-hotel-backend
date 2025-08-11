# app/models.py
from sqlalchemy import Column, Integer, String, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(Date, nullable=False)
    time_slot = Column(String, nullable=False)
    service_type = Column(String, nullable=False)

    user = relationship("User", back_populates="bookings")

    __table_args__ = (
        # 全站每個時段僅能被預約一次
        UniqueConstraint("date", "time_slot", name="uq_booking_date_slot"),
    )