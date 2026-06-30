import os

UPLOAD_DIR = "./data/uploads"
DB_DIR = "./data/qdrant_storage"  # Qdrant cluster config namespace path

os.makedirs(UPLOAD_DIR, exist_ok=True)