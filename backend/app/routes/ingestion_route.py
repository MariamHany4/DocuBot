import shutil
from fastapi import HTTPException,status,UploadFile,File,APIRouter
from typing import Annotated
import traceback

from backend.core.config import UPLOAD_DIR
from backend.ingestion.ingestion import ingest_data


router=APIRouter()
@router.post("/uploadfile/")
async def upload_file(file: Annotated[UploadFile, File(description="Upload a file")]):
    # Validate file type (allow only PDFs)
    if file.content_type not in ["application/pdf"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only PDF files are allowed."
        )
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF filename."
        )
    file_path = UPLOAD_DIR / file.filename
    try:
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        ingest_data(file_path)
    except Exception as e:
        
        traceback.print_exc()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save or ingest the file: {str(e)}"
        )
    finally:
        await file.close()
    
      
    return {
        "message": "File uploaded and ingested successfully.",
        "filename": file.filename
    }