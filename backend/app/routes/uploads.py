import os
import io
import uuid
from fastapi import APIRouter, UploadFile, File, Query, HTTPException, Depends, status, Request
from PIL import Image
from ..models.user import User
from .auth import get_current_user

router = APIRouter(prefix="/uploads", tags=["Media Uploads"])

UPLOAD_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads"))
MAX_BYTES = 10 * 1024 * 1024  # 10 MB

@router.post("/image", summary="Upload and persist a donation or proof-of-delivery image")
async def upload_image(
    request: Request,
    category: str = Query("donations", description="Subfolder: donations or pod"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    if category not in ("donations", "pod"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category must be 'donations' or 'pod'")

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file must be a valid image.")

    raw = await file.read()
    if len(raw) == 0 or len(raw) > MAX_BYTES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Image size must be between 1 byte and 10 MB.")

    try:
        img = Image.open(io.BytesIO(raw))
        img.verify()
        # Re-open to save normalized JPEG/PNG cleanly
        img = Image.open(io.BytesIO(raw))
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid image file: {exc}")

    target_dir = os.path.join(UPLOAD_ROOT, category)
    os.makedirs(target_dir, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.jpg"
    save_path = os.path.join(target_dir, filename)
    img.save(save_path, format="JPEG", quality=88)

    rel_url = f"/uploads/{category}/{filename}"
    base = str(request.base_url).rstrip("/")
    full_url = f"{base}{rel_url}"

    return {
        "success": True,
        "url": rel_url,
        "fullUrl": full_url,
        "uploadedBy": current_user.email
    }
