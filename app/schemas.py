from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "user"  # Default role is 'user'
    full_name: str
    email: str
    bio: str = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserProfileResponse(BaseModel):
    full_name: str
    email: str
    bio: str = None

    class Config:
        orm_mode = True

class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    profile: UserProfileResponse

    class Config:
        orm_mode = True
