import pandas as pd
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_itinerary_df():
    """
    Reads and returns the itinerary DataFrame from the Excel file.
    
    Returns:
        pd.DataFrame: DataFrame with 'Date' and 'Itinerary' columns
    """
    data_path = os.getenv('DATA_PATH')
    if not data_path:
        raise ValueError("DATA_PATH environment variable is not set")
    
    # Normalize path separators for cross-platform compatibility
    data_path = os.path.normpath(data_path)
    xlsx_file_path = os.path.join(data_path, 'Italy Itinerary.xlsx')
    
    # Read the itinerary sheet
    itinerary_df = pd.read_excel(xlsx_file_path, sheet_name='Itinerary')
    
    # Add 'Day' column if it doesn't exist
    if 'Day' not in itinerary_df.columns:
        itinerary_df['Day'] = [f"Day {i+1}" for i in range(len(itinerary_df))]
    
    return itinerary_df

def get_food_df():
    """
    Reads and returns the food recommendations DataFrame from the Excel file.
    
    Returns:
        pd.DataFrame: DataFrame with food recommendations
    """
    data_path = os.getenv('DATA_PATH')
    if not data_path:
        raise ValueError("DATA_PATH environment variable is not set")
    
    # Normalize path separators for cross-platform compatibility
    data_path = os.path.normpath(data_path)
    xlsx_file_path = os.path.join(data_path, 'Italy Itinerary.xlsx')
    
    # Read the food sheet
    food_df = pd.read_excel(xlsx_file_path, sheet_name='Food & Drink')
    
    return food_df
