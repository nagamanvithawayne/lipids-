from datetime import datetime
import os
from typing import List, Optional

from fastapi.security import OAuth2PasswordBearer
from app import models
from app.SimpleCAS import SimpleCAS
from fastapi import FastAPI, Request, HTTPException, Depends,status
from fastapi.responses import FileResponse,JSONResponse
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from app.database import engine, SessionLocal
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.models import CompoundData, Compounds, InventoryItem
from .logger_config import setup_logger
from .models import User, UserProfile
from .schemas import UserCreate, UserLogin, UserProfileResponse, UserResponse
from .utils import hash_password, verify_password
from .auth import create_access_token
from .auth import decode_access_token
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr, BaseModel
from .emailConfig import emailConfig
from fastapi import Path

# Setup logger
logger = setup_logger()
# Create FastAPI app
app = FastAPI(title="Lipidomics")

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://nagamanvithawayne.github.io",   # GitHub Pages frontend
        "https://wsu-lcf.med.wayne.edu",          # WSU production
        "http://localhost:3000",                   # Local dev
    ],
    allow_credentials=True,
    allow_methods=["*"],  # This allows all methods; you can restrict it to the methods you use
    allow_headers=["*"],  # This allows all headers; you can restrict it to the headers you use
)
models.Base.metadata.create_all(bind=engine)

class UserBase(BaseModel):
    username:str

class EquipmentBase(BaseModel):
    name:str
    description:str
    quantity:int

class LipidsBase(BaseModel):
    type:str
    value:float
    unit:str
    last_updated:str



class DilutionsRequest(BaseModel):
    dil1: float
    dil1_units: str
    solvent1: str
    dil1_loc: str
    dil2: Optional[float] = None
    dil2_units: Optional[str] = None
    solvent2: Optional[str] = None
    dil2_loc: Optional[str] = None
    dil3: Optional[float] = None
    dil3_units: Optional[str] = None
    dil3_loc: Optional[str] = None
    dil4: Optional[float] = None
    dil4_units: Optional[str] = None
    dil4_loc: Optional[str] = None

class CreateCompoundRequest(BaseModel):
    common_name: str
    chemical_name: str
    molecular_formula: str
    # class_name: str 
    # sub_class: str
    # formula_weight: float
    # category: str
    # supplier: str
    # catalogNo: str
    # state: str
    # solvent: str
    # ploc: str
    # freezer: str
    # original_box: str
    # original_concentration: float
    # original_concentration_units: str
    dil: bool = False
    dil_id: Optional[int]
    dilutions: Optional[DilutionsRequest]

class CompoundBase(BaseModel):
    id:int
    dil_id: Optional[int]
    last_updated: datetime

class DilutionsBase(BaseModel):
    dil_id: int
    last_updated: datetime

class CompoundDataBase(BaseModel):
    common_name: str
    chemical_name: Optional[str] = None
    molecular_formula: str
    formula_weight: Optional[str] = None
    class_: Optional[str] = None
    sub_class: Optional[str] = None
    group: Optional[str] = None
    category: Optional[str] = None
    O_std_loc: Optional[str] = None
    state: Optional[str] = None
    original_quantity: Optional[str] = None
    original_concentration_units: Optional[str] = None
    dilution_solvent: Optional[str] = None
    dilution1: Optional[str] = None
    dilution2: Optional[str] = None
    dilution3: Optional[str] = None
    dilution4: Optional[str] = None
    dilution1_units: Optional[str] = None
    dilution2_units: Optional[str] = None
    dilution3_units: Optional[str] = None
    dilution4_units: Optional[str] = None 
    dil1_loc: Optional[str] = None
    dil2_loc: Optional[str] = None
    dil3_loc: Optional[str] = None
    dil4_loc: Optional[str] = None
    remaining_quantity: Optional[str] = None
    dil1_remaining_quantity: Optional[str] = None
    dil2_remaining_quantity: Optional[str] = None
    dil3_remaining_quantity: Optional[str] = None
    dil4_remaining_quantity: Optional[str] = None
    supplier1: Optional[str] = None
    supplier1_catalog: Optional[str] = None
    supplier2: Optional[str] = None
    supplier2_catalog: Optional[str] = None
    supplier3: Optional[str] = None
    supplier3_catalog: Optional[str] = None
    notes: Optional[str] = None
    synonym1: Optional[str] = None
    synonym2: Optional[str] = None
    solvent: Optional[str] = None

class CompoundDataCreate(CompoundDataBase):
    pass

class CompoundDataResponse(CompoundDataBase):
    id: int
    last_updated: Optional[datetime]

    class Config:
        orm_mode = True

class InventoryItemCreate(BaseModel):
    item: str
    company: str
    catalogue: str
    quantity: str
    type: Optional[str] = None
    customType: Optional[str] = None

    class Config:
        orm_mode = True

# Dependency to get the database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# db_dependency = Annotated(Session,Depends(get_db))


# home_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "static"))
# app.mount("/", StaticFiles(directory=home_path,html=True), name="home")

# router = APIRouter()

# app.include_router(
#     router,
#     prefix="/api",  # No prefix for the API routes
#     #tags=["api"],
# )

# #app = FastAPI(title="Lipidomics",root_path="/api",openapi_url="/api/openapi.json")


# Routes to handle medical school equipment details
@app.post("/equipment/", response_model=EquipmentBase)
async def create_equipment(equipment: EquipmentBase, db: Session = Depends(get_db)):
    try:
        equipment_data = equipment.dict()
        equipment_data['last_updated'] = datetime.now().astimezone().isoformat()
        db_equipment = models.Equipment(**equipment_data)
        #print(f"Request Payload: {await Request.body()}")
        print(f"Equipment Data: {equipment_data}")
        db.add(db_equipment)
        db.commit()
        db.refresh(db_equipment)
        return JSONResponse(content="OK", status_code=status.HTTP_201_CREATED)
    except Exception as e:
        print(f"Exception: {e}")
        raise HTTPException(status_code=422, detail=str(e))

@app.get("/equipment/{equipment_id}", response_model=EquipmentBase)
async def read_equipment(equipment_id: int, db: Session = Depends(get_db)):
    equipment = db.query(models.Equipment).filter(models.Equipment.id == equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return equipment

# Routes to handle lipids details
@app.post("/lipids/", response_model=LipidsBase)
async def create_lipids(lipids: LipidsBase, db: Session = Depends(get_db)):
    lipids_data = lipids.dict()
    lipids_data['last_updated'] = datetime.utcnow()
    db_lipids = models.Lipids(**lipids_data)
    db.add(db_lipids)
    db.commit()
    db.refresh(db_lipids)
    return db_lipids

@app.get("/lipids/{lipids_id}", response_model=LipidsBase)
async def read_lipids(lipids_id: int, db: Session = Depends(get_db)):
    lipids = db.query(models.Lipids).filter(models.Lipids.id == lipids_id).first()
    if lipids is None:
        raise HTTPException(status_code=404, detail="Lipids not found")
    return lipids

def create_dilution(db: Session, dilutions_data: DilutionsRequest) -> Optional[int]:
    try:
        if dilutions_data:
            dilution = models.Dilutions(**dilutions_data.dict())
            db.add(dilution)
            db.commit()
            db.refresh(dilution)
            return dilution.id
    except Exception as e:
        error_message = f"create_dilution: Error: {str(e)}"
        logger.error(error_message)
        raise HTTPException(status_code=500, detail=str(e))
    return None

@app.get("/api/compounds", response_model=List[CompoundBase])
def get_compounds(db: Session = Depends(get_db)):
    try:
        compounds = db.query(Compounds).all()
        return compounds
    except Exception as e:
        error_message = f"get compounds: Error: {str(e)}"
        logger.error(error_message)
        raise HTTPException(status_code=500, detail=str(e))
    return None

@app.post("/api/compounds/", response_class=JSONResponse)
async def create_compound(request: CreateCompoundRequest, db: Session = Depends(get_db)):
    try:
        dil_data = request.dilutions if request.dil else {}
        #dil_data = jsonable_encoder(dil_data)
        dil_id = create_dilution(db, dil_data)
        print("Dilution Added ",dil_id)
        #compound_data = jsonable_encoder(request)
        #compound_data["dil_id"] = dil_id 
        compound_data = request
        setattr(compound_data, "dil_id", dil_id)
        #compound_data.update({"dil_id":dil_id}) # Assign dilution ID to compound data
        print("compound_data updated ",compound_data)
        compound_data = jsonable_encoder(compound_data)
        print("compound_data Json encoded ",compound_data)
        compound = models.Compounds(**compound_data)
        print("compound_data mapped ",compound_data)

        db.add(compound)
        db.commit()
        db.refresh(compound)
        
        return JSONResponse(jsonable_encoder(compound), status_code=status.HTTP_201_CREATED)
    except Exception as e:
        error_message = f"create_compound: Error processing POST request: {str(e)}"
        logger.error(error_message)
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/dilutions/", response_model=DilutionsBase)
def create_dilutions_request(request: DilutionsRequest, db: Session = Depends(get_db)):
    dilution = models.Dilutions(**request.dict())
    db.add(dilution)
    db.commit()
    db.refresh(dilution)
    return dilution

@app.put("/dilutions/{dilution_id}", response_model=DilutionsBase)
def update_dilution(dilution_id: int, request: DilutionsRequest, db: Session = Depends(get_db)):
    dilution = db.query(models.Dilutions).filter(models.Dilutions.id == dilution_id).first()
    if not dilution:
        raise HTTPException(status_code=404, detail="Dilution not found")

    for key, value in request.dict().items():
        setattr(dilution, key, value)
    
    db.commit()
    db.refresh(dilution)
    return dilution

@app.post("/api/compoundsData/", response_model=CompoundDataResponse)
def create_compound(compound: CompoundDataCreate, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    user_data = get_current_user(token)
    if not user_data:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    try:
        db_compound = CompoundData(**compound.dict())
        db.add(db_compound)
        db.commit()
        db.refresh(db_compound)
        return db_compound
    except Exception as e:
        db.rollback()
        error_message = f"create_compound: Error: {str(e)}"
        logger.error(error_message)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/compoundsData/", response_model=List[CompoundDataResponse])
def read_compounds(skip: Optional[int] = None, limit: Optional[int] = None, db: Session = Depends(get_db)):
    try:
        query = db.query(CompoundData)
        
        # Apply pagination only if skip or limit is provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)
        
        compounds = query.all()
        return compounds
    except Exception as e:
        error_message = f"read_compounds: Error: {str(e)}"
        logger.error(error_message)
        raise HTTPException(status_code=500, detail="Error fetching compounds")

@app.get("/api/compoundsData/{compound_id}", response_model=CompoundDataResponse)
def read_compound(compound_id: int, db: Session = Depends(get_db)):
    compound = db.query(CompoundData).filter(CompoundData.id == compound_id).first()
    if compound is None:
        raise HTTPException(status_code=404, detail="Compound not found")
    return compound

@app.put("/api/compoundsData/{compound_id}", response_model=CompoundDataResponse)
def update_compound(compound_id: int, compound: CompoundDataCreate, db: Session = Depends(get_db)):
    db_compound = db.query(CompoundData).filter(CompoundData.id == compound_id).first()
    if db_compound is None:
        raise HTTPException(status_code=404, detail="Compound not found")
    
    for key, value in compound.dict().items():
        setattr(db_compound, key, value)
    
    db.commit()
    db.refresh(db_compound)
    return db_compound

@app.delete("/api/compoundsData/{compound_id}", response_model=CompoundDataResponse)
def delete_compound(compound_id: int, db: Session = Depends(get_db)):
    db_compound = db.query(CompoundData).filter(CompoundData.id == compound_id).first()
    if db_compound is None:
        raise HTTPException(status_code=404, detail="Compound not found")
    
    db.delete(db_compound)
    db.commit()
    return db_compound


# Assuming SimpleCAS class is already defined (as shown earlier)
simple_cas = SimpleCAS()

@app.get("/casLogin")
async def login(request: Request):
    # Step 1: Perform authentication
    auth_success = await simple_cas.auth(request)
    
    # Step 2: Check if authentication was successful
    if auth_success:
        # Step 3: Get the username (or access ID)
        accessid = simple_cas.get_username()
        return {"accessid": accessid}
    else:
        return {"error": "Authentication failed"}
    
def get_admin_user(token: str = Depends(oauth2_scheme)):
    payload = decode_access_token(token)
    if payload is None or payload.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return payload

@app.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db),
    token: str = Depends(get_admin_user)):
    # Check if username or email already exists
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    db_email = db.query(UserProfile).filter(UserProfile.email == user.email).first()
    if db_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash the password
    hashed_pw = hash_password(user.password)
    
    # Create new User object
    new_user = User(username=user.username, hashed_password=hashed_pw, role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create UserProfile object linked to the user
    profile = UserProfile(full_name=user.full_name, email=user.email, bio=user.bio, user_id=new_user.id)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    
    return new_user

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    print(f"DB User: {db_user}")
    print(f"User: {user}")
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    # Generate JWT token
    access_token = create_access_token(data={"sub": db_user.username, "role": db_user.role})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/api/inventory/", response_model=InventoryItemCreate, status_code=201)
async def create_inventory_item(item: InventoryItemCreate, db: Session = Depends(get_db)):
    try:
        db_item = InventoryItem(**item.dict())
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item
    except Exception as e:
        logger.error(f"create_inventory_item: Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Error storing inventory item")

@app.put("/api/inventory/{item_id}", response_model=InventoryItemCreate)
async def update_inventory_item(
    item_id: int = Path(..., description="The ID of the inventory item to update"),
    item: InventoryItemCreate = None,
    db: Session = Depends(get_db)
):
    db_item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    for key, value in item.dict().items():
        setattr(db_item, key, value)
    db.commit()
    db.refresh(db_item)
    return db_item

@app.delete("/api/inventory/{item_id}", response_model=InventoryItemCreate)
async def delete_inventory_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    db.delete(db_item)
    db.commit()
    return db_item

@app.get("/api/inventory/", response_model=List[InventoryItemCreate])
async def list_inventory_items(db: Session = Depends(get_db)):
    return db.query(InventoryItem).all()

@app.get("/api/inventory/{item_id}", response_model=InventoryItemCreate)
async def get_inventory_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return db_item


def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return payload


@app.get("/profile", response_model=UserResponse)
def get_profile(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    logger.debug("Fetching current user from token")
    user_data = get_current_user(token)
    logger.debug(f"User data from token: {user_data}")
    
    db_user = db.query(User).filter(User.username == user_data['sub']).first()
    if not db_user:
        logger.error("User not found")
        raise HTTPException(status_code=404, detail="User not found")
    
    logger.debug(f"Returning user profile for username: {db_user.username}, profile: {db_user.profile}")
    return UserResponse.from_orm(db_user)

@app.put("/profile", response_model=UserProfileResponse)
def update_profile(profile: UserProfileResponse, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user_data = get_current_user(token)
    db_user = db.query(User).filter(User.username == user_data['sub']).first()
    
    if not db_user or not db_user.profile:
        raise HTTPException(status_code=404, detail="User profile not found")

    # Update the profile fields
    db_user.profile.full_name = profile.full_name
    db_user.profile.email = profile.email
    db_user.profile.bio = profile.bio
    
    db.commit()
    db.refresh(db_user.profile)
    return db_user.profile

# Admin-only route to get all users
@app.get("/admin/users", response_model=List[UserResponse])
def get_all_users(db: Session = Depends(get_db), token: str = Depends(get_admin_user)):
    return db.query(User).all()

class EmailSchema(BaseModel):
    email: List[EmailStr]

@app.get("/send-email/")
async def send_email():
    message = MessageSchema(
        subject="Test Email",
        recipients= [
        os.environ.get("TEST_EMAIL_RECIPIENT", "admin@wayne.edu")
    ],
        body="This is a test email from FastAPI.",
        subtype="html"
    )

    fm = FastMail(emailConfig)
    await fm.send_message(message)
    return {"message": "email has been sent"}

# frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../frontend/build"))
# app.mount("/ui/", StaticFiles(directory=frontend_path,html=True), name="build")

home_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "static"))
app.mount("/", StaticFiles(directory=home_path,html=True), name="home")

