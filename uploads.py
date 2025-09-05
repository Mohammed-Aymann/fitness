from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import List
import os
import uuid
from pathlib import Path
import shutil

from auth import get_current_user

router = APIRouter(prefix="/uploads", tags=["uploads"])

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("/app/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Allowed file types
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"}
ALLOWED_FILE_TYPES = {"application/pdf", "text/plain", "application/msword", 
                     "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}

@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload image file."""
    
    # Validate file type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )
    
    # Validate file size (max 5MB)
    if file.size > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size too large. Maximum 5MB allowed.")
    
    # Generate unique filename
    file_extension = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / "images" / unique_filename
    
    # Create images directory if it doesn't exist
    (UPLOAD_DIR / "images").mkdir(exist_ok=True)
    
    try:
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return {
            "filename": unique_filename,
            "original_filename": file.filename,
            "file_path": str(file_path),
            "file_url": f"/api/uploads/images/{unique_filename}",
            "file_size": file.size,
            "content_type": file.content_type
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

@router.post("/profile-picture")
async def upload_profile_picture(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload profile picture."""
    
    # Validate file type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )
    
    # Validate file size (max 2MB for profile pictures)
    if file.size > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size too large. Maximum 2MB allowed for profile pictures.")
    
    # Generate unique filename with user ID
    file_extension = Path(file.filename).suffix
    unique_filename = f"profile_{current_user['user_id']}_{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / "profiles" / unique_filename
    
    # Create profiles directory if it doesn't exist
    (UPLOAD_DIR / "profiles").mkdir(exist_ok=True)
    
    try:
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Update user profile picture in database
        from database import users_collection
        await users_collection.update_one(
            {"id": current_user["user_id"]},
            {"$set": {"profile_picture": f"/api/uploads/profiles/{unique_filename}"}}
        )
        
        return {
            "filename": unique_filename,
            "original_filename": file.filename,
            "file_url": f"/api/uploads/profiles/{unique_filename}",
            "file_size": file.size,
            "message": "Profile picture updated successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving profile picture: {str(e)}")

@router.post("/progress-photos")
async def upload_progress_photos(
    files: List[UploadFile] = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload multiple progress photos."""
    
    if len(files) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 files allowed per upload")
    
    uploaded_files = []
    
    for file in files:
        # Validate each file
        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type for {file.filename}. Allowed types: {', '.join(ALLOWED_IMAGE_TYPES)}"
            )
        
        if file.size > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is too large. Maximum 5MB allowed."
            )
        
        # Generate unique filename
        file_extension = Path(file.filename).suffix
        unique_filename = f"progress_{current_user['user_id']}_{uuid.uuid4()}{file_extension}"
        file_path = UPLOAD_DIR / "progress" / unique_filename
        
        # Create progress directory if it doesn't exist
        (UPLOAD_DIR / "progress").mkdir(exist_ok=True)
        
        try:
            # Save file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            uploaded_files.append({
                "filename": unique_filename,
                "original_filename": file.filename,
                "file_url": f"/api/uploads/progress/{unique_filename}",
                "file_size": file.size
            })
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error saving {file.filename}: {str(e)}")
    
    return {
        "uploaded_files": uploaded_files,
        "total_files": len(uploaded_files),
        "message": "Progress photos uploaded successfully"
    }

@router.post("/document")
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload document file."""
    
    # Validate file type
    if file.content_type not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_FILE_TYPES)}"
        )
    
    # Validate file size (max 10MB)
    if file.size > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size too large. Maximum 10MB allowed.")
    
    # Generate unique filename
    file_extension = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / "documents" / unique_filename
    
    # Create documents directory if it doesn't exist
    (UPLOAD_DIR / "documents").mkdir(exist_ok=True)
    
    try:
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return {
            "filename": unique_filename,
            "original_filename": file.filename,
            "file_path": str(file_path),
            "file_url": f"/api/uploads/documents/{unique_filename}",
            "file_size": file.size,
            "content_type": file.content_type
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

# Serve uploaded files
from fastapi import Response
from fastapi.responses import FileResponse

@router.get("/images/{filename}")
async def get_image(filename: str):
    """Serve uploaded image."""
    file_path = UPLOAD_DIR / "images" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)

@router.get("/profiles/{filename}")
async def get_profile_picture(filename: str):
    """Serve profile picture."""
    file_path = UPLOAD_DIR / "profiles" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Profile picture not found")
    return FileResponse(file_path)

@router.get("/progress/{filename}")
async def get_progress_photo(filename: str):
    """Serve progress photo."""
    file_path = UPLOAD_DIR / "progress" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Progress photo not found")
    return FileResponse(file_path)

@router.get("/documents/{filename}")
async def get_document(filename: str):
    """Serve document file."""
    file_path = UPLOAD_DIR / "documents" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Document not found")
    return FileResponse(file_path)

@router.delete("/file/{filename}")
async def delete_file(
    filename: str,
    file_type: str,  # images, profiles, progress, documents
    current_user: dict = Depends(get_current_user)
):
    """Delete uploaded file."""
    
    valid_types = ["images", "profiles", "progress", "documents"]
    if file_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid file type. Valid types: {', '.join(valid_types)}")
    
    file_path = UPLOAD_DIR / file_type / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        os.remove(file_path)
        return {"message": f"File {filename} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")