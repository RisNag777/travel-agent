from google import genai
from parser.itinerary_parser import get_itinerary_df, get_food_df
from parser.image_parser import get_media_files
from prompts.prompt_builder import match_media_to_itinerary, build_gemini_payload
import os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

itinerary_df = get_itinerary_df()
food_df = get_food_df()
media_files = get_media_files()

# Use your existing matching logic
day_media_map = match_media_to_itinerary(itinerary_df, media_files)

for index, row in itinerary_df.iterrows():
    day_label = row['Day']
    photos = day_media_map.get(day_label, [])
    
    # Prepare the multimodal content
    # Gemini 2.0 Flash is great for this!
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=build_gemini_payload(row, food_df, photos)
    )
    
    print(f"--- {day_label} Blog Post ---")
    # Handle different possible response formats
    if hasattr(response, 'text'):
        print(response.text)
    elif hasattr(response, 'candidates') and len(response.candidates) > 0:
        if hasattr(response.candidates[0], 'content'):
            print(response.candidates[0].content.parts[0].text)
        else:
            print(str(response.candidates[0]))
    else:
        print(str(response))
    print("\n" + "="*30 + "\n")