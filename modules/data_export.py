import pandas as pd
from utils import db_functions
from datetime import datetime
import os

def export_single_response_to_excel(response_id):
    """
    Fetches data for a single response and saves it to a uniquely named Excel file.
    """
    # Ensure the exports directory exists
    os.makedirs("data/exports", exist_ok=True)

    df = db_functions.get_response_details_by_id(response_id)
    if df.empty:
        print(f"No data found for response_id {response_id}")
        return

    # Create a unique filename
    user_name = df['respondent_name'].iloc[0].replace(" ", "_")
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"data/exports/Response_{response_id}_{user_name}_{timestamp}.xlsx"

    # Save to Excel
    df.to_excel(filename, index=False)
    print(f"Exported individual response to {filename}")

def export_all_data_to_excel():
    """
    Fetches all response data from the database and saves it to a master Excel file.
    Returns the path to the generated file.
    """
    # Ensure the exports directory exists
    os.makedirs("data/exports", exist_ok=True)

    df = db_functions.get_all_responses_with_details()
    if df.empty:
        return None

    filename = "data/exports/master_dataset.xlsx"
    
    # Save to Excel, overwriting the previous master file
    df.to_excel(filename, index=False)
    return filename
