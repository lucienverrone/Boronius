# -*- coding: utf-8 -*-
"""
sheets_puller.py
Utility functions for retrieving data from a Google Sheets document
using a Google Cloud service account JSON key.

=========================================================
HOW TO OBTAIN THE GOOGLE SERVICE ACCOUNT CREDENTIALS (JSON)
=========================================================

1. Open the Google Cloud Console:
       https://console.cloud.google.com/

2. Select correct google account.

3. Navigate:
       API & Services → Credentials → Service Accounts 

4. Select the sheets puller service account.

5. Open the "Keys" tab.

6. Click:
       Add Key → Create New Key → JSON

   A JSON file will download to your computer. This file contains the
   credentials required for programmatic access.

7. Move the JSON file to a secure directory on your computer.
   You will provide the full file path to this script when creating the client.
   When specifying the path, use forward slashes (/) or double backslashes (\\)

8. Ensure your Google Sheet is shared with the service account's email address.
   This email is visible inside the JSON file or in the service account details.
   You can group files and folders together in Google Drive for easier sharing.

=========================================================
USAGE EXAMPLE
=========================================================

from sheets_puller import GoogleSheetsClient

client = GoogleSheetsClient(
    credential_json="DO_NOT_PUBLISH/boroniusKey.json",
    spreadsheet_name="BoroniusData"
)

# Specify the sheet (tab) name to retrieve data from:
rows      = client.list_list("Data00")       # List of lists
records   = client.list_dict("Data00")       # List of dictionaries
df        = client.sheet_dataframe("Data00") # Pandas DataFrame
"""

import gspread
import pandas as pd


class GoogleSheetsClient:
    """
    Google Sheets access wrapper.
    """

    def __init__(self, credential_json, spreadsheet_name):
        """
        Parameters
        ----------
        credential_json : str
            Full file path to the service-account JSON key.
        spreadsheet_name : str
            Name of the Google Sheets document.
        """

        if not credential_json or credential_json.strip() == "":
            raise ValueError("A valid JSON credential file path must be provided.")

        if not spreadsheet_name or spreadsheet_name.strip() == "":
            raise ValueError("A valid spreadsheet name must be provided.")

        # Authenticate using the provided JSON file
        try:
            self.gc = gspread.service_account(filename=credential_json)
        except Exception as e:
            raise RuntimeError(
                "Failed to load service-account credentials from the provided JSON file."
            ) from e

        # Open the spreadsheet
        try:
            self.sh = self.gc.open(spreadsheet_name)
        except Exception as e:
            raise RuntimeError(
                f"Unable to open spreadsheet '{spreadsheet_name}'. "
                "Verify the spreadsheet name and service account access."
            ) from e

    def _validate_sheet(self, sheet):
        if sheet is None or not isinstance(sheet, str) or sheet.strip() == "":
            raise ValueError("A valid sheet (tab) name must be provided.")

    def list_list(self, sheet):
        """
        Return all worksheet values as a list of lists.
        """
        self._validate_sheet(sheet)
        worksheet = self.sh.worksheet(sheet)
        return worksheet.get_all_values()

    def list_dict(self, sheet):
        """
        Return worksheet values as a list of dictionaries.
        The first row is interpreted as the header row.
        """
        self._validate_sheet(sheet)
        worksheet = self.sh.worksheet(sheet)
        return worksheet.get_all_records()

    def sheet_dataframe(self, sheet):
        """
        Return worksheet values as a pandas DataFrame.
        """
        records = self.list_dict(sheet)
        return pd.DataFrame(records)
