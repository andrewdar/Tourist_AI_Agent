import os
import datetime
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar.events']

CREDENTIALS_DIR = os.path.join(os.path.dirname(__file__), "..", "credentials")
TOKEN_PATH = os.path.join(CREDENTIALS_DIR, "token.json")
CLIENT_SECRET_PATH = os.path.join(CREDENTIALS_DIR, "credentials.json")

def get_calendar_service():
    """Shows basic usage of the Google Calendar API.
    Prints the start and name of the next 10 events on the user's calendar.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    
    # Ensure credentials directory exists
    os.makedirs(CREDENTIALS_DIR, exist_ok=True)
    
    if os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
        except Exception as e:
            print(f"Error loading token: {e}")
            creds = None
            
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Error refreshing token: {e}. Removing token.json and re-authenticating.")
                if os.path.exists(TOKEN_PATH):
                     os.remove(TOKEN_PATH)
                creds = None
                
        if not creds:
             if not os.path.exists(CLIENT_SECRET_PATH):
                 raise FileNotFoundError(
                     f"Google Calendar credentials not found at {CLIENT_SECRET_PATH}. "
                     "Please download your OAuth 2.0 Client ID JSON from Google Cloud Console "
                     f"and save it to {CLIENT_SECRET_PATH}"
                 )
             
             flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_PATH, SCOPES)
             # This will open a browser window for the user to authenticate
             creds = flow.run_local_server(port=0)
             
        # Save the credentials for the next run
        with open(TOKEN_PATH, 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('calendar', 'v3', credentials=creds)
        return service
    except Exception as error:
        print(f"An error occurred building calendar service: {error}")
        raise error

def add_to_calendar(events: list) -> dict:
    """
    Adds a list of itinerary events to the user's Google Calendar.
    
    Args:
        events: A list of dicts. Each dict must have:
            - summary (str): The title of the event (e.g., "Visit Louvre")
            - start_time (str): Isoformat datetime string for start
            - end_time (str): Isoformat datetime string for end
            - description (str, optional): Details about the event
            
    Returns:
        A dict containing status and a list of created event links.
    """
    try:
        service = get_calendar_service()
    except Exception as e:
         return {"error": f"Calendar authentication failed: {str(e)}"}
         
    created_events = []
    
    for event_data in events:
        try:
            event_body = {
              'summary': event_data.get('summary', 'Tourist Activity'),
              'description': event_data.get('description', ''),
              'start': {
                'dateTime': event_data['start_time'],
                'timeZone': 'UTC', # Standardize to UTC or allow model to pass it
              },
              'end': {
                'dateTime': event_data['end_time'],
                'timeZone': 'UTC',
              },
            }
            
            event = service.events().insert(calendarId='primary', body=event_body).execute()
            created_events.append({
                "summary": event.get('summary'),
                "link": event.get('htmlLink')
            })
            
        except KeyError as e:
             return {"error": f"Missing required field in event data: {str(e)}"}
        except Exception as e:
             return {"error": f"Failed to create event '{event_data.get('summary')}': {str(e)}"}
             
    return {
        "status": "success",
        "message": f"Successfully created {len(created_events)} events.",
        "events": created_events
    }
