from sqlalchemy import Column,Boolean, Integer, String, Float, DateTime, ForeignKey, Text, func
from app.database import Base
from datetime import datetime, timezone
from sqlalchemy.orm import relationship,validates


# class User(Base):
#     __tablename__ = 'users'
#     id = Column(Integer, primary_key=True, index=True)
#     username = Column(String(191), index=True,unique=True)
#     password = Column(String(191))
#     name = Column(String(191))

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(191), index=True)
    description = Column(String(191))
    quantity = Column(Integer)
    last_updated = Column(DateTime, default=datetime.utcnow)

class Lipids(Base):
    __tablename__ = "lipids"
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(191), index=True)
    value = Column(Float)
    unit = Column(String(150))
    last_updated = Column(DateTime, default=datetime.utcnow)

class Compounds(Base):
    __tablename__ = "compounds"
    id = Column(Integer, primary_key=True, index=True)
    common_name = Column(String(191), index=True)
    chemical_name = Column(String(191), index=True)
    molecular_formula = Column(String(191), index=True)
    # class_name = Column(String(150))
    # sub_class = Column(String(255))
    # formula_weight = Column(Float)
    # category = Column(String(150))
    # supplier = Column(String(150))
    # catalogNo = Column(String(150))
    # state = Column(String(150))
    # solvent = Column(String(150))
    # ploc = Column(String(150))
    # freezer = Column(String(150))
    # original_box = Column(String(150))
    # original_concentration = Column(Float)
    # original_concentration_units = Column(String(150))
    dil= Column(Boolean,default=False)
    dil_id = Column(Integer, ForeignKey('dilutions.id'))
    last_updated = Column(DateTime, default=datetime.utcnow)
    dilutions = relationship("Dilutions", back_populates = "compound")

class Dilutions(Base):
    __tablename__ = "dilutions"
    id = Column(Integer, primary_key=True, index=True)
    dil1 = Column(Float, nullable=False)
    dil1_units = Column(String(25), nullable=False)
    solvent1 = Column(String(25), nullable=False)
    dil1_loc = Column(String(25), nullable=False)
    dil2 = Column(Float, nullable=True)
    dil2_units = Column(String(25), nullable=True)
    solvent2 = Column(String(25), nullable=True)
    dil2_loc = Column(String(25), nullable=True)
    dil3 = Column(Float, nullable=True)
    dil3_units = Column(String(25), nullable=True)
    dil3_loc = Column(String(25), nullable=True)
    dil4 = Column(Float, nullable=True)
    dil4_units = Column(String(25), nullable=True)
    dil4_loc = Column(String(25), nullable=True)
    last_updated = Column(DateTime, default=datetime.utcnow)
    compound = relationship("Compounds", back_populates="dilutions")
    
    @validates('dil1', 'dil1_units', 'solvent1', 'dil1_loc')
    def validate_units(self, key, value):
        if not value:
            raise ValueError(f"{key} cannot be empty")
        return value

class CompoundData(Base):
    __tablename__ = 'compoundsData'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    common_name = Column(String(255), index=True, nullable=True)
    chemical_name = Column(String(500), nullable=True)
    molecular_formula = Column(String(50), index=True, nullable=True)
    formula_weight = Column(String(50), nullable=True)
    class_ = Column(String(100), nullable=True)  # 'class' is a reserved keyword, so use 'class_'
    sub_class = Column(String(100), nullable=True)
    group = Column(String(50), nullable=True)
    category = Column(String(100), nullable=True)
    O_std_loc = Column(String(50), nullable=True)
    state = Column(String(50), nullable=True)
    original_quantity = Column(String(50), nullable=True)
    original_concentration_units = Column(String(50), nullable=True)
    dilution_solvent = Column(String(50), nullable=True)
    dilution1 = Column(String(50), nullable=True)
    dilution2 = Column(String(50), nullable=True)
    dilution3 = Column(String(50), nullable=True)
    dilution4 = Column(String(50), nullable=True)
    dilution1_units = Column(String(50), nullable=True)
    dilution2_units = Column(String(50), nullable=True)
    dilution3_units = Column(String(50), nullable=True)
    dilution4_units = Column(String(50), nullable=True)
    dil1_loc = Column(String(50), nullable=True)
    dil2_loc = Column(String(50), nullable=True)
    dil3_loc = Column(String(50), nullable=True)
    dil4_loc = Column(String(50), nullable=True)
    remaining_quantity = Column(String(50), nullable=True)
    dil1_remaining_quantity = Column(String(50), nullable=True)
    dil2_remaining_quantity = Column(String(50), nullable=True)
    dil3_remaining_quantity = Column(String(50), nullable=True)
    dil4_remaining_quantity = Column(String(50), nullable=True)
    supplier1 = Column(String(100), nullable=True)
    supplier1_catalog = Column(String(100), nullable=True)
    supplier2 = Column(String(100), nullable=True)
    supplier2_catalog = Column(String(100), nullable=True)
    supplier3 = Column(String(100), nullable=True)
    supplier3_catalog = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    synonym1 = Column(String(255), index=True, nullable=True)
    synonym2 = Column(String(255), index=True, nullable=True)
    solvent = Column(String(50), nullable=True)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    #last_updated = Column(DateTime, default=lambda: datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-5))), onupdate=lambda: datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-5))))



class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    hashed_password = Column(Text)
    role = Column(String(50), default="user")  # Either 'admin' or 'user'
    
    profile = relationship("UserProfile", back_populates="user", uselist=False)

class UserProfile(Base):
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(50))
    email = Column(String(50), unique=True)
    bio = Column(String(50), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    user = relationship("User", back_populates="profile")


class InventoryItem(Base):
    __tablename__ = "inventory_items"
    id = Column(Integer, primary_key=True, index=True)
    item = Column(String(191))
    company = Column(String(191))
    catalogue = Column(String(191))
    quantity = Column(String(50))
    type = Column(String(100), nullable=True)
    customType = Column(String(100), nullable=True)