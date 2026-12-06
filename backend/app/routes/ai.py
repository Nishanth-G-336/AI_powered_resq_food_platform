from fastapi import APIRouter, File, UploadFile, HTTPException, status
from PIL import Image
import io
import logging

from ..ai.classifier import classify_food
from ..ai.freshness import estimate_freshness
from ..schemas.donation import FreshnessRequest, FreshnessResponse

logger = logging.getLogger("resq_backend.ai")

router = APIRouter(prefix="/ai", tags=["AI Category Recognition"])

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB

@router.post("/classify-food", summary="Suggest 18-class food category from uploaded photo")
async def classify_food_endpoint(file: UploadFile = File(...)):
    """
    Accepts an uploaded food photo, validates image decodability, applies
    aspect-ratio preserved padding to (224, 224), and returns the suggested category.
    
    NOTE: Strictly performs Food Category Identification. Does not predict
    freshness, expiry, spoilage, or biological food safety.
    """
    # 1. Content-Type check
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Uploaded file '{file.filename}' is not an image (detected: {file.content_type})"
        )

    # 2. Read bytes and check size
    image_bytes = await file.read()
    if len(image_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty (0 bytes)."
        )

    if len(image_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of 10 MB (received {len(image_bytes)/(1024*1024):.1f} MB)."
        )

    # 3. Validate image decodability with PIL
    try:
        with Image.open(io.BytesIO(image_bytes)) as test_img:
            test_img.verify()
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot decode image file. Please provide a valid JPG, PNG, or WEBP image. Error: {exc}"
        )

    # 4. Perform Model Inference
    try:
        result = classify_food(image_bytes)
        return result
    except Exception as exc:
        logger.error(f"Inference error during classify_food: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model inference failed: {exc}. Please select a category manually."
        )

@router.post("/estimate-freshness", response_model=FreshnessResponse, summary="Calculate hybrid freshness, urgency, and factor breakdown")
def estimate_freshness_endpoint(payload: FreshnessRequest):
    """
    Computes a hybrid algorithmic freshness score (0-100), urgency triage score,
    and safe redistribution window based on food perishability tier, storage
    environment (ambient/refrigerated/hot-insulated), and elapsed cooking time.
    
    DISCLAIMER: Operational logistics score only. Does NOT certify microbial safety.
    """
    try:
        result = estimate_freshness(
            food_type=payload.food_type,
            category=payload.category,
            storage_condition=payload.storage_condition or "ambient",
            cooked_at=payload.cooked_at,
            hours_since_cooked=payload.hours_since_cooked,
            expiry_time=payload.expiry_time
        )
        return result
    except Exception as exc:
        logger.error(f"Error during freshness calculation: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Freshness estimation failed: {exc}"
        )
