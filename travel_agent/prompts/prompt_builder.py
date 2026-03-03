import os
import pandas as pd
from PIL import Image
from datetime import datetime
from parser.itinerary_parser import get_itinerary_df, get_food_df
from parser.image_parser import get_media_files, extract_date_from_filename

def match_media_to_itinerary(itinerary_df, media_files):
    """
    Matches media files to itinerary dates and returns a mapping of 'Day' -> list of media paths.
    
    Args:
        itinerary_df: DataFrame with 'Date' and 'Day' columns
        media_files: List of tuples (file_path, datetime) from get_media_files()
    
    Returns:
        dict: Mapping of 'Day' -> list of file paths
    """
    day_media_map = {}
    
    for file_path, media_date in media_files:
        media_date_only = media_date.date()
        
        # Match media date to itinerary date
        for index, row in itinerary_df.iterrows():
            # Handle different date formats in itinerary
            itinerary_date = row.get('Date')
            if itinerary_date is None:
                continue
            
            # Convert to date if it's datetime
            if isinstance(itinerary_date, datetime):
                itinerary_date = itinerary_date.date()
            elif hasattr(itinerary_date, 'date'):
                itinerary_date = itinerary_date.date()
            elif isinstance(itinerary_date, str):
                try:
                    itinerary_date = datetime.strptime(itinerary_date, '%Y-%m-%d').date()
                except ValueError:
                    continue
            
            # Check if dates match
            if itinerary_date == media_date_only:
                day_key = row.get('Day', f"Day {index + 1}")
                day_media_map.setdefault(day_key, []).append(file_path)
                break  # Found match, move to next file
    
    # Sort media files by date/time within each day
    for day in day_media_map:
        day_media_map[day].sort(key=lambda x: extract_date_from_filename(x) or datetime.max)
    
    return day_media_map

def match_media_to_day(itinerary_row, media_files):
    """
    Filters the list of all media files to find only those 
    matching the date of a specific itinerary row.
    """
    matched_paths = []
    itinerary_date = itinerary_row.get('Date')
    
    if itinerary_date is None:
        return []
    
    # Standardize the itinerary date to a datetime.date object
    if isinstance(itinerary_date, datetime):
        itinerary_date = itinerary_date.date()
    elif hasattr(itinerary_date, 'date'):
        itinerary_date = itinerary_date.date()
    elif isinstance(itinerary_date, str):
        try:
            itinerary_date = datetime.strptime(itinerary_date, '%Y-%m-%d').date()
        except ValueError:
            return []
    else:
        return []

    for file_path, media_dt in media_files:
        if media_dt.date() == itinerary_date:
            matched_paths.append(file_path)
            
    return matched_paths

def build_gemini_payload(day_row, food_df, media_paths):
    """
    Creates the 'contents' list for the Gemini API.
    Replaces the old string-stitching logic.
    """
    # 1. Extract the day's narrative and notes
    # Looking for the specific column name found in your 'Italy Itinerary.xlsx'
    itinerary_content = day_row.get('Final high level itinerary - ', 'No activities listed.')
    day_label = day_row.get('Day', 'Unknown Day')
    
    # 2. Filter food recommendations for this specific day/city
    # Your Excel has a 'Location' column we can match against
    city = day_row.get('Location', '')
    food_notes = "No food recommendations available for this location."
    
    if not food_df.empty and 'Location' in food_df.columns:
        relevant_food = food_df[food_df['Location'].str.contains(city, na=False, case=False)]
        if not relevant_food.empty:
            # Check if required columns exist
            required_cols = ['Restaurant', 'Comments', 'Standout Dish']
            available_cols = [col for col in required_cols if col in relevant_food.columns]
            if available_cols:
                food_notes = relevant_food[available_cols].to_markdown(index=False)

    # 3. Construct the System/Instruction Prompt
    prompt_text = f"""
    CONTEXT FOR {day_label}:
    
    ITINERARY ACTIVITIES:
    {itinerary_content}
    
    LOCAL FOOD NOTES:
    {food_notes}
    
    TASK:
    Write a vibrant, first-person travel blog post for this day. 
    - Use the personal notes (e.g., 'Shriya liked it, Rishab thought it was mediocre') to add character.
    - If images are attached, describe the scenes and landmarks (like the Duomo or Navigli) as if we are looking at them now.
    - Keep the tone adventurous and honest.
    """

    # 4. Build the final list: [Text, Image1, Image2, ...]
    payload = [prompt_text]
    
    for path in media_paths:
        ext = os.path.splitext(path)[1].lower()
        if ext in ('.jpg', '.jpeg', '.png'):
            try:
                payload.append(Image.open(path))
            except Exception as e:
                print(f"Error loading image {path}: {e}")
        # Note: Videos (.mp4) should be handled via the File API for larger files
            
    return payload

def get_all_day_payloads():
    """
    Orchestrator function to get payloads for every day of the trip.
    """
    itinerary_df = get_itinerary_df()
    food_df = get_food_df()
    media_files = get_media_files()
    
    all_payloads = []
    
    for _, row in itinerary_df.iterrows():
        day_media = match_media_to_day(row, media_files)
        day_payload = build_gemini_payload(row, food_df, day_media)
        all_payloads.append({
            "day": row.get('Day'),
            "payload": day_payload
        })
        
    return all_payloads