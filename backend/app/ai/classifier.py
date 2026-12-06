import os
import io
import json
import logging
from typing import Dict, Any, List, Optional
import numpy as np
from PIL import Image

logger = logging.getLogger("resq_backend.ai")

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE_PATH = os.path.join(MODEL_DIR, "models", "best_food_model_18class.keras")
METADATA_FILE_PATH = os.path.join(MODEL_DIR, "models", "model_metadata.json")

# Authoritative 18-class ordered mapping
DEFAULT_CLASS_NAMES = [
    "chole_bhature",
    "dal_makhani",
    "idli",
    "chapati",
    "samosa",
    "masala_dosa",
    "dhokla",
    "pakode",
    "kadai_paneer",
    "fried_rice",
    "pav_bhaji",
    "butter_naan",
    "momos",
    "burger",
    "kaathi_rolls",
    "pizza",
    "white_rice",
    "biryani"
]

DISPLAY_NAMES = {
    "chole_bhature": "Chole Bhature",
    "dal_makhani": "Dal Makhani",
    "idli": "Idli",
    "chapati": "Chapati / Roti",
    "samosa": "Samosa",
    "masala_dosa": "Masala Dosa",
    "dhokla": "Dhokla",
    "pakode": "Pakode / Fritters",
    "kadai_paneer": "Kadai Paneer",
    "fried_rice": "Fried Rice",
    "pav_bhaji": "Pav Bhaji",
    "butter_naan": "Butter Naan",
    "momos": "Momos / Dumplings",
    "burger": "Burger",
    "kaathi_rolls": "Kaathi Rolls",
    "pizza": "Pizza",
    "white_rice": "White Rice",
    "biryani": "Biryani"
}

_model = None
_class_names = DEFAULT_CLASS_NAMES

def load_metadata() -> List[str]:
    """Load class names from metadata JSON if available, otherwise use defaults."""
    global _class_names
    if os.path.exists(METADATA_FILE_PATH):
        try:
            with open(METADATA_FILE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                classes = data.get("class_names")
                if isinstance(classes, list) and len(classes) == 18:
                    _class_names = classes
                    logger.info("Loaded 18 classes from model_metadata.json")
                    return _class_names
        except Exception as exc:
            logger.warning(f"Failed to read model_metadata.json: {exc}")
    _class_names = DEFAULT_CLASS_NAMES
    return _class_names

def load_category_model():
    """Load model once into memory as a singleton."""
    global _model
    if _model is not None:
        return _model

    load_metadata()

    if not os.path.exists(MODEL_FILE_PATH):
        logger.warning(f"Model file not found at: {MODEL_FILE_PATH}")
        return None

    try:
        import keras
        logger.info(f"Loading Keras model from {MODEL_FILE_PATH}...")
        _model = keras.saving.load_model(MODEL_FILE_PATH)
        logger.info(f"Model loaded successfully. Input: {_model.input_shape}, Output: {_model.output_shape}")
        return _model
    except Exception as exc:
        logger.error(f"Failed to load Keras model: {exc}")
        return None

def preprocess_image_with_padding(image_bytes: bytes, target_size=(224, 224)) -> np.ndarray:
    """
    Decodes an image from bytes, converts to RGB, resizes while preserving
    aspect ratio with symmetric padding to (224, 224), and applies MobileNetV2
    scaling to range [-1.0, 1.0].
    """
    img = Image.open(io.BytesIO(image_bytes))
    if img.mode != "RGB":
        img = img.convert("RGB")

    target_w, target_h = target_size
    w, h = img.size

    # Preserve aspect ratio
    scale = min(target_w / w, target_h / h)
    new_w, new_h = max(1, int(w * scale)), max(1, int(h * scale))

    resized = img.resize((new_w, new_h), Image.Resampling.BILINEAR)

    # Pad to 224x224
    padded = Image.new("RGB", (target_w, target_h), (0, 0, 0))
    pad_x = (target_w - new_w) // 2
    pad_y = (target_h - new_h) // 2
    padded.paste(resized, (pad_x, pad_y))

    # Convert to float numpy array
    img_array = np.array(padded, dtype=np.float32)

    # MobileNetV2 preprocess_input: (x / 127.5) - 1.0
    img_preprocessed = (img_array / 127.5) - 1.0

    # Expand batch dimension: (1, 224, 224, 3)
    return np.expand_dims(img_preprocessed, axis=0)

def classify_food(image_bytes: bytes) -> Dict[str, Any]:
    """
    Performs inference on the uploaded image and returns suggested category,
    confidence score, top alternatives, and explicit confirmation requirements.
    """
    model = load_category_model()
    classes = _class_names

    if model is None:
        raise RuntimeError("Food category model is currently offline or unavailable.")

    # Preprocess image
    img_tensor = preprocess_image_with_padding(image_bytes, target_size=(224, 224))

    # Run inference
    raw_preds = model.predict(img_tensor, verbose=0)
    probabilities = raw_preds[0]

    # Sort indices by descending probability
    sorted_indices = np.argsort(probabilities)[::-1]

    top_idx = int(sorted_indices[0])
    top_class = classes[top_idx]
    top_score = float(round(float(probabilities[top_idx]), 3))

    alternatives = []
    for idx in sorted_indices[1:4]:
        idx_int = int(idx)
        score_val = float(round(float(probabilities[idx_int]), 3))
        if score_val > 0.005:  # filter noise below 0.5%
            alternatives.append({
                "class": classes[idx_int],
                "displayName": DISPLAY_NAMES.get(classes[idx_int], classes[idx_int]),
                "score": score_val
            })

    return {
        "task": "food_category",
        "suggested_class": top_class,
        "suggested_display_name": DISPLAY_NAMES.get(top_class, top_class),
        "score": top_score,
        "alternatives": alternatives,
        "all_categories": [
            {"id": c, "name": DISPLAY_NAMES.get(c, c)} for c in classes
        ],
        "requires_user_confirmation": True,
        "model_version": "food-18class-v1",
        "disclaimer": "AI category suggestion only. Does not predict freshness, expiry, or biological food safety."
    }
