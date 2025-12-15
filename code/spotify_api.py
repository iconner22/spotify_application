import spotipy.util as util
import requests
from gpiozero import LED, Button
import RPi.GPIO as GPIO
import time
#from Adafruit_CharLCD import Adafruit_CharLCD


#GLOBAL VARIABLES
CLIENT_ID = ''
CLIENT_SECRET = ''
REDIRECT_URI = ''
USERNAME = ''
SCOPES = ["user-modify-playback-state", "user-read-playback-state"]
DEVICE_ID = ''
DRIVE_PLAYLIST_URI = ''




def get_token():
    token = util.prompt_for_user_token(USERNAME, SCOPES, client_id=CLIENT_ID, client_secret=CLIENT_SECRET, redirect_uri=REDIRECT_URI, show_dialog= True)
    return token


def get_available_devices():
    token = get_token()
    url = "https://api.spotify.com/v1/me/player/devices"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        devices = response.json()["devices"]
        print(devices)
        for device in devices:
            print(f"Name: {device['name']}, ID: {device['id']}, Type: {device['type']}")
        if not devices:
            print("No active devices found.")
    else:
        print("Failed to retrieve devices:", response.json())


def get_playlists():
    """Retrieve a list of user's playlists and their URIs."""
    token = get_token()
    url = "https://api.spotify.com/v1/me/playlists"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        playlists = response.json()["items"]
        for playlist in playlists:
            print(f"Name: {playlist['name']}, URI: {playlist['uri']}")
    else:
        print("Failed to retrieve playlists:", response.json())


def start_playlist(playlist_uri = DRIVE_PLAYLIST_URI, device_id=DEVICE_ID):
    """Start playing a specific playlist."""
    token = get_token()
    url = "https://api.spotify.com/v1/me/player/play"
    print(token)
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    data = {
        "context_uri": playlist_uri
    }
    
    params = {}
    if device_id:
        params["device_id"] = device_id
    
    response = requests.put(url, headers=headers, json=data, params=params)
    if response.status_code == 204:
        print(f"Playing playlist: {playlist_uri}")
    else:
        print("Failed to play playlist:", response.json())

import requests

def check_playlist_uri(playlist_uri):
    # Extract playlist ID from the URI
    playlist_id = playlist_uri.split(":")[-1]
    
    # Spotify API endpoint to check playlist
    url = f"https://api.spotify.com/v1/playlists/{playlist_id}"
    
    # Provide a valid OAuth token
    token = get_token()  # Replace with your valid access token
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        print(f"Playlist '{playlist_uri}' is valid.")
        # print("Playlist details:", response.json())
    else:
        print(f"Invalid playlist URI: {playlist_uri}")
        print("Error:", response.json())


def pause_playback(device_id=DEVICE_ID):
    """Pause the playback on the active or specified device."""
    token = get_token()
    url = "https://api.spotify.com/v1/me/player/pause"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    params = {}
    if device_id:
        params["device_id"] = device_id
    
    response = requests.put(url, headers=headers, params=params)
    if response.status_code == 200:
        print("Playback paused.")
    else:
        print("Failed to pause playback:", response.json())


def resume_playback(device_id=DEVICE_ID):
    """Resume the playback on the active or specified device."""
    token = get_token()
    url = "https://api.spotify.com/v1/me/player/play"
    
    headers = {
        'Authorization': f'Bearer {token}'
    }
    params = {}
    if device_id:
        params['device_id'] = device_id
    response = requests.put(url, headers=headers, params=params)

    if response.status_code == 200:
        print("Playback resumed.")
    else:
        print("Failed to resume playback:", response.json())

def next_track(device_id=DEVICE_ID):
    token = get_token()  # Replace with your valid access token
    url = "https://api.spotify.com/v1/me/player/next"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    params = {}
    if device_id:
        print(device_id)
        params["device_id"] = device_id
    
    response = requests.post(url, headers=headers, params=params)
    
    if response.status_code == 200:
        print("Skipped to next track.")
    else:
        print("Error:", response.status_code, response.text)



def previous_track(device_id=DEVICE_ID):
    """Skip to the previous track."""
    token = get_token()
    url = "https://api.spotify.com/v1/me/player/previous"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    params = {}
    if device_id:
        print(device_id)
        params["device_id"] = device_id
    
    response = requests.post(url, headers=headers, params=params)
    if response.status_code == 200:
        print("Skipped to previous track.")
    else:
        print("Failed to skip to previous track:", response.json())

import requests

def get_current_playback_context(access_token = get_token()):
    """
    Fetches the current playback context (playlist or album) from Spotify.
    
    Args:
        access_token (str): Spotify API access token with `user-read-playback-state` scope.

    Returns:
        dict: A dictionary with the context type and name, or an error message.
    """
    url = "https://api.spotify.com/v1/me/player"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # Make the GET request to the Spotify API
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        context = data.get('context')  # Get playback context
        print(context)
        if context:
            context_type = context.get('type')  # 'playlist', 'album', or 'artist'
            print(context_type)
            context_uri = context.get('uri')  # URI of the context

            if context_type == "playlist":
                playlist_id = context_uri.split(":")[-1]
                return {"type": "playlist", "id": playlist_id}
            elif context_type == "album":
                album_id = context_uri.split(":")[-1]
                return {"type": "album", "id": album_id}
            else:
                return {"type": context_type, "id": None}
        else:
            return {"error": "No specific context (not playing from a playlist or album)."}
    elif response.status_code == 204:
        return {"error": "No content is currently playing."}
    else:
        return {"error": f"Failed to get playback information: {response.status_code}, {response.text}"}


if __name__ == "__main__":
    # Example usage
    print("Controlling Spotify playback...")
    
    # Pause playback
    # pause_playback()
    
    #resume playback
    # start_playlist()
    # # # # Skip to the next track
    # # # previous_track()
    # time.sleep(2)

 

    # next_track()

    get_available_devices()
    # get_current_playback_context()
    # # Skip to the previous track
    # previous_track()


