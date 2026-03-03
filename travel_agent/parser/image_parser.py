import os
import re
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def extract_date_from_filename(filename):
    """
    Extracts date from filename patterns:
    - PXL_YYYYMMDD_HHMMSS... (Google Pixel)
    - IMG-YYYYMMDD-WA... (WhatsApp images)
    - VID-YYYYMMDD-WA... (WhatsApp videos)
    
    Args:
        filename: File path or filename string
    
    Returns:
        datetime object or None if date cannot be extracted.
    """
    filename = os.path.basename(filename)
    # Pattern 1: PXL_YYYYMMDD_HHMMSS (e.g., PXL_20260117_090518095.jpg)
    pxl_pattern = r'PXL_(\d{8})_(\d{6})'
    match = re.search(pxl_pattern, filename)
    if match:
        date_str = match.group(1)  # YYYYMMDD
        time_str = match.group(2)  # HHMMSS
        try:
            return datetime.strptime(f"{date_str}_{time_str}", '%Y%m%d_%H%M%S')
        except ValueError:
            try:
                # Fallback: just date
                return datetime.strptime(date_str, '%Y%m%d')
            except ValueError:
                pass
    
    # Pattern 2: IMG-YYYYMMDD-WA or VID-YYYYMMDD-WA (e.g., IMG-20260119-WA0009.jpg)
    wa_pattern = r'(IMG|VID)-(\d{8})-WA'
    match = re.search(wa_pattern, filename)
    if match:
        date_str = match.group(2)  # YYYYMMDD
        try:
            return datetime.strptime(date_str, '%Y%m%d')
        except ValueError:
            pass
    
    # Pattern 3: Generic YYYYMMDD pattern anywhere in filename
    generic_pattern = r'(\d{8})'
    match = re.search(generic_pattern, filename)
    if match:
        date_str = match.group(1)
        try:
            return datetime.strptime(date_str, '%Y%m%d')
        except ValueError:
            pass
    
    return None

def get_media_files():
    """
    Scans the media folder and returns all media files with their dates.
    
    Returns:
        list: List of tuples (file_path, datetime) for each media file
    """
    # Get media folder path from environment variable
    media_folder = os.getenv('MEDIA_PATH')
    if not media_folder:
        raise ValueError("MEDIA_PATH environment variable is not set")
    
    # Normalize path separators for cross-platform compatibility
    media_folder = os.path.normpath(media_folder)
    
    if not os.path.exists(media_folder):
        return []
    
    media_files = []
    # Supported media extensions
    media_extensions = ('.jpg', '.jpeg', '.png', '.mp4', '.mov', '.avi')
    
    for filename in os.listdir(media_folder):
        if filename.lower().endswith(media_extensions):
            file_path = os.path.join(media_folder, filename)
            media_date = extract_date_from_filename(file_path)
            if media_date:
                media_files.append((file_path, media_date))
    
    # Sort by date
    media_files.sort(key=lambda x: x[1])
    
    return media_files
