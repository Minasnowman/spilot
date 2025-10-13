import gspread
from google.oauth2.service_account import Credentials
import pandas as pd

class gsBackend:
    """
    Backend implementation for Google Sheets API.
    This class handles all direct interactions with a Google Sheet,
    such as reading, writing, and formatting cells.
    """

    def __init__(self, credential_path, api_doc):
        """
        Initializes the connection to Google Sheets.

        Parameters:
            credential_path (str): Path to the Google Cloud service account JSON file.
            api_doc (dict): The API documentation dictionary (for reference).
        """
        print("Initializing Google Sheets Backend...")
        
        # Define the scope of access
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        
        # Authenticate
        self.credentials = Credentials.from_service_account_file(credential_path, scopes=scopes)
        self.client = gspread.authorize(self.credentials)
        
        # Placeholder for the active spreadsheet and worksheet
        self.spreadsheet = None
        self.worksheet = None
        
        print("Google Sheets Backend Initialized.")

    def Open(self, name: str, worksheet_name: str = "Sheet1"):
        """
        Opens a Google Sheet by its name and activates a specific worksheet.

        Parameters:
            name (str): The name of the Google Sheet to open.
            worksheet_name (str): The name of the worksheet to activate.
        
        Returns:
            (bool, str): A tuple indicating success and a message.
        """
        try:
            self.spreadsheet = self.client.open(name)
            self.worksheet = self.spreadsheet.worksheet(worksheet_name)
            print(f"Successfully opened spreadsheet '{name}' and worksheet '{worksheet_name}'.")
            return True, f"Successfully opened spreadsheet '{name}'."
        except gspread.exceptions.SpreadsheetNotFound:
            return False, f"Error: Spreadsheet with name '{name}' not found."
        except gspread.exceptions.WorksheetNotFound:
            return False, f"Error: Worksheet with name '{worksheet_name}' not found in '{name}'."
        except Exception as e:
            return False, f"An unexpected error occurred: {e}"

    # --- To be implemented ---
    # We will add more methods like Write, Read, etc., here.
    # For now, let's start with the Open method.