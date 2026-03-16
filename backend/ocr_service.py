import torch
from PIL import Image
from typing import List

# Instead of from surya.models import load_predictors (which contains broken imports)
# we import precisely what we need from the underlying modules.
from surya.detection import DetectionPredictor
from surya.recognition import RecognitionPredictor
from surya.layout import LayoutPredictor
from surya.foundation import FoundationPredictor
from surya.settings import settings

class OCRService:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.predictors = {}

    def load_models(self):
        """Load specific models into memory, bypassing broken surya.models.load_predictors."""
        print(f"Loading Surya predictors on {self.device}...")
        
        # Manually initialize the predictors as surya.models.load_predictors would,
        # but skip "ocr_error" which causes the ModuleNotFoundError.
        
        self.predictors["detection"] = DetectionPredictor(device=self.device)
        
        # Recognition and Layout both use FoundationPredictor
        rec_foundation = FoundationPredictor(checkpoint=settings.RECOGNITION_MODEL_CHECKPOINT, device=self.device)
        self.predictors["recognition"] = RecognitionPredictor(rec_foundation)
        
        layout_foundation = FoundationPredictor(checkpoint=settings.LAYOUT_MODEL_CHECKPOINT, device=self.device)
        self.predictors["layout"] = LayoutPredictor(layout_foundation)
        
        print("Required predictors loaded successfully.")

    def process_document(self, images: List[Image.Image]):
        """
        Run OCR and Layout on a list of PIL images.
        """
        if not self.predictors:
            raise RuntimeError("Models not loaded. Call load_models() first.")

        det_predictor: DetectionPredictor = self.predictors["detection"]
        rec_predictor: RecognitionPredictor = self.predictors["recognition"]
        layout_predictor: LayoutPredictor = self.predictors["layout"]

        # Run OCR
        ocr_results = rec_predictor(images, det_predictor=det_predictor)
        
        # Run Layout
        layout_results = layout_predictor(images)
        
        return ocr_results, layout_results

ocr_service = OCRService()
