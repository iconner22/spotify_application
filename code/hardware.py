import spotipy.util as util
import requests
from gpiozero import LED, Button
from signal import pause
import os
import json
# Initialize Buttons
prev_song = Button(5)
play_pause = Button(6)
next_song = Button(13)
playlist_1 = Button(19)
playlist_2 = Button(26)
set_playlist = Button(4)
shuffle = Button(16)

red_set = LED(18)
p1 = LED(12)
p2 = LED(27)
# Global Variables to keep track of Spotipy Information
playlist_dict = {"playlist_1" : None, "playlist_2" : None}
playing = True

# Global Variables to setup for spotify
CLIENT_ID = '39352de2dd8b4d8f96f0a14f6ceaff12'
CLIENT_SECRET = 'ae9eb06983754f8a903b5dbb5fd97ea9'
REDIRECT_URI = 'http://localhost:8888/callback'
USERNAME = 'ian.g.conner'
#USERNAME = 'mritenour22'
SCOPES = ["user-modify-playback-state", "user-read-playback-state"]
DEVICE_ID = 'c435ef402b69ca12f231b2933049362d0e34a368'
PLAYLIST_FILE_PATH = os.path.join(".", "playlist.json")





def open_file():
	print("opening file")
	with open(PLAYLIST_FILE_PATH, 'r') as fin:
		global playlist_dict
		playlist_dict = json.load(fin)
		print(playlist_dict)
def write_file():
	print("writing file")
	with open(PLAYLIST_FILE_PATH, 'w') as fout:
		global playlist_dict
		json.dump(playlist_dict, fout, indent = 4)
		
		
def prev_function():
	#play the previous song
	print("prev function")
	token = get_token()
	url = "https://api.spotify.com/v1/me/player/previous"

	headers = {
		"Authorization": f"Bearer {token}"
	}
	params = {}
	if DEVICE_ID:
		params["device_id"] = DEVICE_ID

	response = requests.post(url, headers=headers, params=params)

def play_function():
	# play or pause depending on current state
	global playing
	if get_playing():
		print("pause")
		token = get_token()
		url = "https://api.spotify.com/v1/me/player/pause"
		
		headers = {
			"Authorization": f"Bearer {token}"
		}
		params = {}
		if DEVICE_ID:
			params["device_id"] = DEVICE_ID
		
		response = requests.put(url, headers=headers, params=params)
	else:
		print("playing")
		token = get_token()
		url = "https://api.spotify.com/v1/me/player/play"
		
		headers = {
			'Authorization': f'Bearer {token}'
		}
		params = {}
		if DEVICE_ID:
			params['device_id'] = DEVICE_ID
		response = requests.put(url, headers=headers, params=params)
		
		
	playing = not playing

def next_function():
	# skip to the next song
	print("next song")
	token = get_token()  # Replace with your valid access token
	url = "https://api.spotify.com/v1/me/player/next"

	headers = {
	"Authorization": f"Bearer {token}",
	"Content-Type": "application/json"
	}

	params = {}
	if DEVICE_ID:
		params["device_id"] = DEVICE_ID	

	response = requests.post(url, headers=headers, params=params)

def shuffle_toggle():
	token = get_token()
	url = "https://api.spotify.com/v1/me/player/shuffle"
	
	headers = {
		"Authorization": f"Bearer {token}"
	}
	
	params = {}
	
	if get_shuffle_state(): #currently shuffled
		params['state'] = 'false'
	else:
		params['state'] = 'true'
	
	response = requests.put(url, headers=headers, params=params)

		

def playlist_one():
	# play playlist one (need to check that a uri is set for p1)
	print(f"play playlist 1 {playlist_dict['playlist_1']}")
	if playlist_dict['playlist_1'] is not None:
		token = get_token()
		url = "https://api.spotify.com/v1/me/player/play"
		
		headers = {
			"Authorization": f"Bearer {token}"
		}
		
		data = {
			"context_uri": playlist_dict['playlist_1']
		}
		
		params = {}
		if DEVICE_ID:
			params["device_id"] = DEVICE_ID
		
		response = requests.put(url, headers=headers, json=data, params=params)

def playlist_two():
	# play playlist two (need to check that a uri is set for p2)
	print(f"play playlist 2 {playlist_dict['playlist_2']}")
	if playlist_dict['playlist_2'] is not None:
		token = get_token()
		url = "https://api.spotify.com/v1/me/player/play"
		
		headers = {
			"Authorization": f"Bearer {token}"
		}
		
		data = {
			"context_uri": playlist_dict['playlist_2']
		}
		
		params = {}
		if DEVICE_ID:
			params["device_id"] = DEVICE_ID
		
		response = requests.put(url, headers=headers, json=data, params=params)

def set_playlist_one():
	# set playlist one to the current uri
	print("setting playlist one")
	try:
		red_set.off()
		playlist_dict['playlist_1'] = current_playback()
		p1.blink(on_time = 0.25, off_time = 0.125, n = 3)
		write_file()
		
	except:
		red_set.off()
		red_set.blink(on_time = 0.25, off_time = 0.125, n = 3)
	playlist_1.when_released = playlist_one
	playlist_2.when_released = playlist_two
	

def set_playlist_two():
	# set playlist two to the current uri
	print("setting playlist two")
	try:
		red_set.off()
		playlist_dict['playlist_2'] = current_playback()
		p2.blink(on_time = 0.25, off_time = 0.125, n = 3)
		write_file()
	except:
		red_set.off()
		red_set.blink(on_time = 0.25, off_time = 0.125, n = 3)
	playlist_1.when_released = playlist_one
	playlist_2.when_released = playlist_two

def set_playlist_function():
	# enter set playlist mode
	print("setting playlists: make a selection")
	red_set.on()
	playlist_1.when_released = set_playlist_one


	playlist_2.when_released = set_playlist_two

	# Helper Functions

def get_token():
	token = util.prompt_for_user_token(USERNAME, SCOPES, client_id=CLIENT_ID, client_secret=CLIENT_SECRET, redirect_uri=REDIRECT_URI, show_dialog= True)
	return token

def get_available_devices():
	token = get_token()
	print(token)
	url = "https://api.spotify.com/v1/me/player/devices"

	headers = {
		"Authorization": f"Bearer {token}"
	}

	response = requests.get(url, headers=headers)
	print(response)
	if response.status_code == 200:
		devices = response.json()["devices"]
		print(devices)
		for device in devices:
			print(f"Name: {device['name']}, ID: {device['id']}, Type: {device['type']}")
		if not devices:
			print("No active devices found.")
	else:
		print("Failed to retrieve devices:", response.json())

def get_playing():
	access_token = get_token()
	url = "https://api.spotify.com/v1/me/player"
	headers = {
		"Authorization": f"Bearer {access_token}"
	}

	# Make the GET request to the Spotify API
	response = requests.get(url, headers=headers)
	playing = False
	if response.status_code == 200:
		data = response.json()
		playing = data.get('is_playing')  # Get playback context
	return playing

def current_playback():
	access_token = get_token()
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
			return context_uri
	raise Exception
	
def get_shuffle_state():
	
	access_token = get_token()
	url = "https://api.spotify.com/v1/me/player"
	headers = {
		"Authorization": f"Bearer {access_token}"
	}

	# Make the GET request to the Spotify API
	response = requests.get(url, headers=headers)
	if response.status_code == 200:
		data = response.json()
		shuffle = data.get('shuffle_state')  # Get playback context
		return shuffle

print(playlist_dict)
open_file()
print(playlist_dict)
# Initialize Button On Release Functions
prev_song.when_released = prev_function
play_pause.when_released = play_function
next_song.when_released = next_function
playlist_1.when_released = playlist_one
playlist_2.when_released = playlist_two
set_playlist.when_released = set_playlist_function
shuffle.when_released = shuffle_toggle
get_available_devices()

pause()

