"""Crop Disease Detection Service.

Provides image validation, preprocessing, MobileNetV3 transfer learning inference,
crop-aware filtering, uncertainty thresholding, and grounded ICAR advisory retrieval.
"""

import io
import json
import os
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
from PIL import Image, UnidentifiedImageError
import numpy as np
import torch
import torch.nn as nn
from torchvision import models, transforms

from backend.app.core.config import settings, BASE_DIR
from backend.app.core.logging import logger
from backend.app.database.db import log_disease_prediction

LEGACY_17_CROPS = {"Corn (Maize)", "Potato", "Tomato"}


class DiseaseService:
    def __init__(self):
        self.class_map_path = Path(settings.DISEASE_CLASS_MAP)
        self.metadata_path = Path(settings.DISEASE_METADATA)
        self.model_path = Path(settings.DISEASE_MODEL_PATH)
        self.confidence_threshold = getattr(settings, "CONFIDENCE_THRESHOLD", 0.60)
        self.classes: List[Dict[str, Any]] = []
        self.raw_to_info: Dict[str, Dict[str, Any]] = {}
        self.id_to_info: Dict[int, Dict[str, Any]] = {}
        self.active_id_to_info: Dict[int, Dict[str, Any]] = {}
        self.num_classes: int = 27
        self.model: Optional[nn.Module] = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.is_model_trained = False

        self._load_class_mapping()
        self._load_metadata()
        self._init_transforms()
        self._load_or_init_model()

    def _load_class_mapping(self):
        """Loads the PlantVillage class mapping (Tomato, Potato, Corn, Apple, Pepper, Grape)."""
        if self.class_map_path.exists():
            try:
                with open(self.class_map_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.classes = data.get("classes", [])
                    for item in self.classes:
                        self.raw_to_info[item["raw_class"]] = item
                        self.raw_to_info[item["raw_class"].lower()] = item
                        self.id_to_info[item["id"]] = item
                self.active_id_to_info = dict(self.id_to_info)
                self.num_classes = len(self.classes) if self.classes else 27
                logger.info(f"Loaded {len(self.classes)} disease classes successfully.")
            except Exception as e:
                logger.error(f"Error loading disease class mapping: {e}")
        else:
            logger.warning(f"Class mapping file not found at {self.class_map_path}")

    def _load_metadata(self):
        """Loads model metadata."""
        if self.metadata_path.exists():
            try:
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
            except Exception as e:
                logger.error(f"Error loading model metadata: {e}")
                self.metadata = {}
        else:
            self.metadata = {}

    def _init_transforms(self):
        """Defines standard PyTorch validation transforms matching MobileNetV3 requirements."""
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

    def _build_active_mapping(self, num_classes: int, class_names: Optional[List[str]] = None):
        """Aligns model output indices with class_mapping.json metadata."""
        if class_names:
            mapped: Dict[int, Dict[str, Any]] = {}
            for idx, raw_name in enumerate(class_names):
                info = self.raw_to_info.get(raw_name) or self.raw_to_info.get(raw_name.lower())
                if info:
                    mapped[idx] = info
                else:
                    parts = raw_name.split("___")
                    crop_guess = parts[0].replace("_", " ") if parts else "Unknown"
                    disease_guess = parts[1].replace("_", " ") if len(parts) > 1 else raw_name
                    mapped[idx] = {
                        "id": idx,
                        "raw_class": raw_name,
                        "crop": crop_guess,
                        "disease": disease_guess,
                        "is_healthy": "healthy" in raw_name.lower(),
                        "advisory": "Consult your local Krishi Vigyan Kendra (KVK) for crop-specific treatment.",
                        "source": "PlantVillage / ICAR Extension Advisory",
                    }
            self.active_id_to_info = mapped
            return

        if num_classes == len(self.classes):
            self.active_id_to_info = dict(self.id_to_info)
        elif num_classes == 17:
            # Backwards compatibility for legacy 17-class checkpoint (Corn, Potato, Tomato)
            legacy_items = [c for c in self.classes if c.get("crop") in LEGACY_17_CROPS]
            legacy_items.sort(key=lambda x: x["raw_class"])
            self.active_id_to_info = {idx: item for idx, item in enumerate(legacy_items)}
        else:
            self.active_id_to_info = dict(self.id_to_info)

    def _load_or_init_model(self):
        """Loads trained weights if available, adapting automatically to checkpoint class count."""
        num_classes = len(self.classes) if self.classes else 27
        try:
            state_dict = None
            checkpoint_class_names = None

            if self.model_path.exists():
                logger.info(f"Loading trained weights from {self.model_path}")
                checkpoint = torch.load(self.model_path, map_location=self.device)
                if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
                    state_dict = checkpoint["state_dict"]
                    checkpoint_class_names = checkpoint.get("class_names")
                elif isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
                    state_dict = checkpoint["model_state_dict"]
                    checkpoint_class_names = checkpoint.get("class_names")
                else:
                    state_dict = checkpoint

                if state_dict and "classifier.3.bias" in state_dict:
                    num_classes = int(state_dict["classifier.3.bias"].shape[0])
                elif checkpoint_class_names:
                    num_classes = len(checkpoint_class_names)

            self.num_classes = num_classes
            self.model = models.mobilenet_v3_small(weights=None)
            in_features = self.model.classifier[3].in_features
            self.model.classifier[3] = nn.Linear(in_features, num_classes)

            if state_dict is not None:
                self.model.load_state_dict(state_dict)
                self._build_active_mapping(num_classes, checkpoint_class_names)
                self.is_model_trained = True
                logger.info(f"Trained model checkpoint loaded successfully ({num_classes} classes).")
            else:
                self._build_active_mapping(num_classes)
                logger.warning(
                    f"No trained weights at {self.model_path}. "
                    "Operating with initialized architecture. (Train model in Colab)."
                )
                self.is_model_trained = False

            self.model.to(self.device)
            self.model.eval()
        except Exception as e:
            logger.error(f"Failed to initialize disease model: {e}")
            self.model = None

    def validate_image_bytes(self, image_bytes: bytes, filename: str = "upload.jpg") -> Tuple[bool, Optional[str], Optional[Image.Image]]:
        """Strict validation of image upload: file size, format, dimension, and integrity."""
        if not image_bytes or len(image_bytes) == 0:
            return False, "Uploaded image file is empty (0 bytes).", None

        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if len(image_bytes) > max_bytes:
            return False, f"File size ({len(image_bytes) / (1024*1024):.2f}MB) exceeds maximum limit of {settings.MAX_UPLOAD_SIZE_MB}MB.", None

        try:
            img = Image.open(io.BytesIO(image_bytes))
            img.verify()
            img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except (UnidentifiedImageError, OSError, Exception) as e:
            return False, f"Invalid or corrupted image format. Please upload a valid JPG, PNG, or WEBP image: {str(e)}", None

        width, height = img.size
        if width < 32 or height < 32:
            return False, f"Image resolution ({width}x{height}) is too small for accurate agricultural diagnosis (minimum 32x32 required).", None

        img_np = np.array(img)
        std_dev = np.std(img_np)
        if std_dev < 8.0:
            return False, "The uploaded image appears nearly monochromatic or blank. Please upload a clear photo of crop leaves.", None

        return True, None, img

    def predict(self, image_bytes: bytes, filename: str = "leaf.jpg", crop_hint: Optional[str] = None) -> Dict[str, Any]:
        """Runs validation, preprocessing, inference, and advisory retrieval with optional crop filtering."""
        is_valid, error_msg, img = self.validate_image_bytes(image_bytes, filename)
        if not is_valid or img is None:
            return {
                "crop_name": "Unknown",
                "disease_name": "Validation Failed",
                "is_healthy": False,
                "confidence": 0.0,
                "status": "rejected",
                "advisory": "Image could not be processed due to validation rejection.",
                "top_alternatives": [],
                "source_references": [],
                "warning": error_msg or "Image validation failed."
            }

        try:
            tensor = self.transform(img).unsqueeze(0).to(self.device)
        except Exception as e:
            logger.error(f"Image transformation failed: {e}")
            return {
                "crop_name": "Unknown",
                "disease_name": "Processing Error",
                "is_healthy": False,
                "confidence": 0.0,
                "status": "rejected",
                "advisory": "Error occurred during image preprocessing.",
                "top_alternatives": [],
                "source_references": [],
                "warning": str(e)
            }

        top_alternatives = []
        try:
            with torch.no_grad():
                logits = self.model(tensor)
                probabilities = torch.softmax(logits, dim=1).squeeze(0)

                target_ids = None
                if crop_hint and crop_hint.lower() not in ("auto", "all", "auto-detect", "none"):
                    hint_clean = crop_hint.split("(")[0].strip().lower()
                    matched_ids = [
                        idx for idx, info in self.active_id_to_info.items()
                        if hint_clean in info.get("crop", "").lower()
                    ]
                    if matched_ids:
                        target_ids = matched_ids

                if target_ids:
                    sub_probs = probabilities[target_ids]
                    sub_probs_norm = sub_probs / (sub_probs.sum() + 1e-8)
                    k_val = min(3, len(target_ids))
                    top_k_probs, top_k_indices = torch.topk(sub_probs_norm, k=k_val)

                    top_class_id = target_ids[top_k_indices[0].item()]
                    top_prob = float(top_k_probs[0].item())

                    for p, idx in zip(top_k_probs[1:], top_k_indices[1:]):
                        alt_id = target_ids[idx.item()]
                        alt_info = self.active_id_to_info.get(alt_id, {"raw_class": f"Class_{alt_id}", "crop": "Unknown", "disease": "Unknown"})
                        top_alternatives.append({
                            "label": alt_info.get("raw_class", ""),
                            "crop": alt_info.get("crop", "Unknown"),
                            "disease": alt_info.get("disease", "Unknown"),
                            "confidence": round(float(p.item()), 4)
                        })
                else:
                    k_val = min(3, len(self.active_id_to_info) or self.num_classes)
                    top_k_probs, top_k_indices = torch.topk(probabilities, k=k_val)
                    top_class_id = int(top_k_indices[0].item())
                    top_prob = float(top_k_probs[0].item())

                    for p, idx in zip(top_k_probs[1:], top_k_indices[1:]):
                        alt_id = int(idx.item())
                        alt_info = self.active_id_to_info.get(alt_id, {"raw_class": f"Class_{alt_id}", "crop": "Unknown", "disease": "Unknown"})
                        top_alternatives.append({
                            "label": alt_info.get("raw_class", ""),
                            "crop": alt_info.get("crop", "Unknown"),
                            "disease": alt_info.get("disease", "Unknown"),
                            "confidence": round(float(p.item()), 4)
                        })
        except Exception as e:
            logger.error(f"Inference execution failed: {e}")
            return {
                "crop_name": "Unknown",
                "disease_name": "Inference Error",
                "is_healthy": False,
                "confidence": 0.0,
                "status": "rejected",
                "advisory": "Model inference failed.",
                "top_alternatives": [],
                "source_references": [],
                "warning": str(e)
            }

        matched_info = self.active_id_to_info.get(top_class_id, {
            "crop": "Unknown",
            "disease": "Suspected Foliar Condition",
            "is_healthy": False,
            "advisory": "Scout the field for lesion progression and consult local KVK.",
            "source": "ICAR Extension Advisory"
        })

        crop_name = matched_info.get("crop", "Unknown")
        disease_name = matched_info.get("disease", "Unknown")
        is_healthy = matched_info.get("is_healthy", False)
        advisory = matched_info.get("advisory", "Consult an agricultural extension specialist.")
        source = matched_info.get("source", "ICAR Extension Services")

        status = "confident"
        warning = None

        if not self.is_model_trained:
            status = "uncertain"
            warning = (
                "Notice: Running on initialized MobileNetV3 transfer-learning architecture. "
                "For high-accuracy production inference, run the Colab training pipeline "
                "(notebooks/disease_training_colab.ipynb) and place model weights in models/disease/."
            )
        elif top_prob < self.confidence_threshold:
            status = "uncertain"
            warning = (
                f"Confidence ({top_prob:.1%}) is below the threshold ({self.confidence_threshold:.0%}). "
                "This is a preliminary AI assessment, not a definitive diagnosis. "
                "Please verify the symptoms with an agricultural extension officer or Krishi Vigyan Kendra."
            )

        log_disease_prediction(
            crop_name=crop_name,
            disease_name=disease_name,
            confidence=round(top_prob, 4),
            is_healthy=is_healthy,
            alternatives=top_alternatives,
            image_name=filename
        )

        return {
            "crop_name": crop_name,
            "disease_name": disease_name,
            "is_healthy": is_healthy,
            "confidence": round(top_prob, 4),
            "status": status,
            "advisory": advisory,
            "top_alternatives": top_alternatives,
            "source_references": [source],
            "warning": warning
        }


disease_service = DiseaseService()
