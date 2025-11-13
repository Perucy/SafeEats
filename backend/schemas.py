"""
Pydantic Schemas for API Request/Response validation
"""

from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    allergens: List[str] = Field(default_factory=list)


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    allergens: Optional[List[str]] = None


class UserResponse(UserBase):
    id: int
    created_at: datetime
    allergens: List[str] = []

    class Config:
        from_attributes = True


# Allergen Schemas
class AllergenInfo(BaseModel):
    id: str
    name: str
    category: str
    keywords_count: int


class AllergenMatchResponse(BaseModel):
    allergen: str
    category: str
    match_count: int
    matched_terms: List[str]


class AllergenSummary(BaseModel):
    is_safe: bool
    total_allergens_found: int
    categories: List[str] = []
    allergens: List[AllergenMatchResponse] = []
    message: str


# Scan Schemas
class ScanRequest(BaseModel):
    user_id: Optional[int] = None
    allergens: Optional[List[str]] = None


class ScanResponse(BaseModel):
    original_text: str
    cleaned_text: str
    summary: AllergenSummary
    confidence: Optional[float] = None
    word_count: Optional[int] = None


class ScanHistoryResponse(BaseModel):
    id: int
    original_text: str
    cleaned_text: Optional[str]
    is_safe: bool
    allergens_detected: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Health Check
class HealthCheck(BaseModel):
    status: str
    timestamp: datetime
    version: str
