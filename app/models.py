from sqlalchemy import Column, Integer, String, BigInteger, DateTime, func, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(BigInteger, unique=True, index=True, nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    username = Column(String)
    name = Column(String, nullable=False)  # اضافه کردن اسم کاربر (مثل "amir")
    wallet_balance = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    vpn_users = relationship("UserVPN", back_populates="owner")  # ارتباط با UserVPN
    has_used_test_plan = Column(Boolean, default=False)

class Plan(Base):
    __tablename__ = "plans"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)  # مثلاً "30GB_30Day"
    data_limit_mb = Column(Integer, nullable=False)  # حجم (MB)
    duration_days = Column(Integer, nullable=False)  # مدت زمان (روز)
    price = Column(Integer, nullable=False)  # قیمت (تومان)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class UserVPN(Base):
    __tablename__ = "user_vpns"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("plans.id"), nullable=False)
    username = Column(String, unique=True, nullable=False)  # یوزرنیم در Mikrotik
    password = Column(String, nullable=False)  # پسورد
    data_used_mb = Column(Integer, default=0)  # حجم مصرف‌شده
    active = Column(Integer, default=1)  # 1 برای فعال
    expiration_date = Column(DateTime(timezone=True))  # زمان پایان (برای چک تمدید)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    owner = relationship("User", back_populates="vpn_users")  # ارتباط با User
