from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

# Schema for User Registration
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["John Doe"])
    email: EmailStr = Field(..., examples=["john@example.com"])
    password: str = Field(..., min_length=6, max_length=100, examples=["secret123"])
    role: Optional[str] = Field(default="member", pattern="^(admin|librarian|member)$", examples=["member"])

# Schema for User Outgoing Response (Excludes Password!)
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Schema for Login request
class UserLogin(BaseModel):
    email: EmailStr = Field(..., examples=["john@example.com"])
    password: str = Field(..., examples=["secret123"])

# Schema for Token response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
