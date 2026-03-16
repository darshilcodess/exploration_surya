import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Offline OCR Digitizer"
    UPLOAD_DIR: str = "backend/uploads"
    PROCESSED_DIR: str = "backend/processed"
    DATABASE_URL: str = "sqlite:///./ocr_system.db"
    
    # Surya OCR Config
    # Model loading can be heavy, so we configure them here
    DETECTOR_MODEL: str = "vikp/surya_det2"
    RECOGNITION_MODEL: str = "vikp/surya_rec2"
    LAYOUT_MODEL: str = "vikp/surya_layout2"
    ORDER_MODEL: str = "vikp/surya_order"

    class Config:
        case_sensitive = True

settings = Settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.PROCESSED_DIR, exist_ok=True)
