"""
SafeEats Backend API
FastAPI application for allergen detection service
"""

from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from datetime import datetime

from backend.database import get_db, init_db
from backend.models import User, ScanHistory
from backend.schemas import (
    UserCreate, UserResponse, UserUpdate,
    ScanRequest, ScanResponse, ScanHistoryResponse,
    HealthCheck, AllergenInfo
)
from backend.allergen_detector import AllergenDetector
from backend.ocr_service import OCRService

# Initialize FastAPI app
app = FastAPI(
    title="SafeEats API",
    description="Allergen detection API for food product labels",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
ocr_service = OCRService()

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()


# Health check endpoint
@app.get("/health", response_model=HealthCheck)
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "1.0.0"
    }


# Allergen endpoints
@app.get("/allergens", response_model=List[AllergenInfo])
def get_allergens():
    """Get list of all available allergens"""
    return AllergenDetector.get_available_allergens()


# User endpoints
@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user with allergen preferences"""
    # Check if user exists
    existing_user = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already exists"
        )

    # Create new user
    db_user = User(
        username=user.username,
        email=user.email
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return {
        "id": db_user.id,
        "username": db_user.username,
        "email": db_user.email,
        "created_at": db_user.created_at,
        "allergens": user.allergens
    }


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at,
        "allergens": []
    }


@app.get("/users", response_model=List[UserResponse])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all users"""
    users = db.query(User).offset(skip).limit(limit).all()
    return [
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "created_at": user.created_at,
            "allergens": []
        }
        for user in users
    ]


@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update user information"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update fields if provided
    if user_update.username is not None:
        user.username = user_update.username
    if user_update.email is not None:
        user.email = user_update.email

    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at,
        "allergens": user_update.allergens or []
    }


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete a user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    db.delete(user)
    db.commit()
    return None


# Scan endpoints
@app.post("/scan", response_model=ScanResponse)
async def scan_image(
    file: UploadFile = File(...),
    user_id: Optional[int] = None,
    allergens: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Scan a food label image for allergens

    Args:
        file: Image file to scan
        user_id: Optional user ID for tracking
        allergens: Optional comma-separated list of allergens to check
    """
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an image"
            )

        # Read image bytes
        image_bytes = await file.read()

        # Extract text with confidence
        ocr_result = ocr_service.extract_text_with_confidence(image_bytes)

        if not ocr_result["text"].strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No text detected in image. Please upload a clearer image."
            )

        # Parse allergens list
        user_allergens = None
        if allergens:
            user_allergens = [a.strip() for a in allergens.split(',')]

        # Detect allergens
        detector = AllergenDetector(user_allergens=user_allergens)
        analysis = detector.analyze_ingredients(ocr_result["text"])

        # Save to history if user_id provided
        if user_id:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                detected_allergens = list(analysis["detected_allergens"].keys())
                scan_record = ScanHistory(
                    user_id=user_id,
                    original_text=analysis["original_text"],
                    cleaned_text=analysis["cleaned_text"],
                    allergens_detected=json.dumps(detected_allergens),
                    is_safe=1 if analysis["summary"]["is_safe"] else 0
                )
                db.add(scan_record)
                db.commit()

        return {
            "original_text": analysis["original_text"],
            "cleaned_text": analysis["cleaned_text"],
            "summary": analysis["summary"],
            "confidence": ocr_result["confidence"],
            "word_count": ocr_result["word_count"]
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing image: {str(e)}"
        )


@app.post("/scan/text", response_model=ScanResponse)
def scan_text(
    text: str,
    user_id: Optional[int] = None,
    allergens: Optional[List[str]] = None,
    db: Session = Depends(get_db)
):
    """
    Scan ingredient text for allergens (without image upload)

    Args:
        text: Ingredient text to analyze
        user_id: Optional user ID for tracking
        allergens: Optional list of allergens to check
    """
    try:
        if not text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Text cannot be empty"
            )

        # Detect allergens
        detector = AllergenDetector(user_allergens=allergens)
        analysis = detector.analyze_ingredients(text)

        # Save to history if user_id provided
        if user_id:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                detected_allergens = list(analysis["detected_allergens"].keys())
                scan_record = ScanHistory(
                    user_id=user_id,
                    original_text=analysis["original_text"],
                    cleaned_text=analysis["cleaned_text"],
                    allergens_detected=json.dumps(detected_allergens),
                    is_safe=1 if analysis["summary"]["is_safe"] else 0
                )
                db.add(scan_record)
                db.commit()

        return {
            "original_text": analysis["original_text"],
            "cleaned_text": analysis["cleaned_text"],
            "summary": analysis["summary"],
            "confidence": None,
            "word_count": len(text.split())
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing text: {str(e)}"
        )


@app.get("/users/{user_id}/history", response_model=List[ScanHistoryResponse])
def get_user_history(
    user_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get scan history for a user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    scans = db.query(ScanHistory).filter(
        ScanHistory.user_id == user_id
    ).order_by(
        ScanHistory.created_at.desc()
    ).offset(skip).limit(limit).all()

    return [
        {
            "id": scan.id,
            "original_text": scan.original_text,
            "cleaned_text": scan.cleaned_text,
            "is_safe": bool(scan.is_safe),
            "allergens_detected": json.loads(scan.allergens_detected) if scan.allergens_detected else [],
            "created_at": scan.created_at
        }
        for scan in scans
    ]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
