from RPLCD.gpio import CharLCD
import RPi.GPIO as GPIO
from gpiozero import LED, Button

import time
import spotipy.util as util
import requests
LCD_RS = 25
LCD_E = 24
LCD_DATA_PINS = [23,17,21,22]
# Global Variables to setup for spotify
CLIENT_ID = '39352de2dd8b4d8f96f0a14f6ceaff12'
CLIENT_SECRET = 'ae9eb06983754f8a903b5dbb5fd97ea9'
REDIRECT_URI = 'http://localhost:8888/callback'
USERNAME = 'ian.g.conner'
SCOPES = ["user-modify-playback-state", "user-read-playback-state"]
DEVICE_ID = 'c435ef402b69ca12f231b2933049362d0e34a368'
lcd = CharLCD(pin_rs = LCD_RS, pin_rw = None, pin_e = LCD_E, pins_data = LCD_DATA_PINS, numbering_mode = GPIO.BCM, cols = 16, rows = 2, dotsize = 8, auto_linebreaks = False,)

play_symbol = [ 0b00000, 0b01000,0b01100, 0b01110, 0b01110, 0b01100, 0b01000, 0b00000, ]
pause_symbol = [0b00000, 0b01010, 0b01010, 0b01010, 0b01010, 0b01010, 0b01010, 0b00000,] 
shuffle_symbol = [0b00000, 0b00000,  0b00000, 0b11011, 0b00100, 0b11011, 0b00000,0b00000,]
lcd.create_char(0, play_symbol)
lcd.create_char(1, pause_symbol)
lcd.create_char(2,shuffle_symbol)
def get_token():
    token = util.prompt_for_user_token(USERNAME, SCOPES, client_id=CLIENT_ID, client_secret=CLIENT_SECRET, redirect_uri=REDIRECT_URI, show_dialog= True)
    return token

def get_current_song():
	access_token = get_token()
	url = "https://api.spotify.com/v1/me/player"
	headers = {
		"Authorization": f"Bearer {access_token}"
	}

	# Make the GET request to the Spotify API
	response = requests.get(url, headers=headers)

	if response.status_code == 200:
		data = response.json()
		if data['item']:
			song_name = data['item']['name']
			artist_name = ','.join(artist['name'] for artist in data['item']['artists'])
			album_name = data['item']['album']['name']
			duration = data['item']['duration_ms']/1000
			mins = duration//60
			seconds = duration% 60
			
			progress = data['progress_ms']/1000
			progress_mins = progress//60
			progress_seconds = progress %60
			playing = data['is_playing']
			shuffle = data['shuffle_state']
			
			return song_name, artist_name, album_name, f"{progress_mins:.0f}:{progress_seconds:02.0f}/{mins:.0f}:{seconds:02.0f}", playing, shuffle
			

def loop():

	while True:
		try:
			print("new song")
			lcd.clear()
			time.sleep(0.0001)

			lcd.cursor_mode = 'hide'
			song, artist, album, prog, playing, shuffle = get_current_song()
			current_song = song
			string = f"{song} - {artist}"
			orig_length = len(string)
			start = 0
			if orig_length > 16:
				string += " "
			while current_song == song:
				
				print("on same song")
				if orig_length <=16:
					lcd.cursor_pos = (0,0)
					time.sleep(0.0001)
					lcd.write_string(string)
					time.sleep(0.0001)
					lcd.cursor_pos = (1,0)
					time.sleep(0.0001)
					lcd.write_string(prog)
					time.sleep(0.0001)
					lcd.cursor_pos = (1,14)
					time.sleep(0.01)
					if shuffle:
						lcd.write_string('\x02')
					else:
						lcd.write_string(' ')
					time.sleep(0.01)
					
					lcd.cursor_pos = (1,15)

					time.sleep(0.01)
					if playing:
						lcd.write_string('\x01')
					else:
						lcd.write_string('\x00')
						
				else:
					start = start % len(string)

					if len(string) - start > 16:
						end = start + 16
						tmp_string = string[start:end]
					else:
						end = len(string)
						front_half = string[start:end]
						rem = 16 - len(front_half)
						tmp_string = front_half + string[:rem]
					lcd.cursor_pos = (0,0)
					time.sleep(0.0001)
					lcd.write_string(tmp_string)
					time.sleep(0.0001)
					lcd.cursor_pos = (1,0)
					time.sleep(0.0001)
					lcd.write_string(prog)
					time.sleep(0.0001)
					lcd.cursor_pos = (1,14)
					time.sleep(0.01)
					if shuffle:
						lcd.write_string('\x02')
					else:
						lcd.write_string(' ')
					time.sleep(0.01)
					lcd.cursor_pos = (1,15)
					time.sleep(0.01)
					if playing:
						lcd.write_string('\x01')
					else:
						lcd.write_string('\x00')
					song, artist, album, prog, playing, shuffle = get_current_song()
					start += 1
					time.sleep(1)
					#lcd.clear()
					
		except:
			lcd.clear()
			time.sleep(0.05)
			lcd.cursor_pos = (0,0)
			time.sleep(0.01)
			lcd.write_string("No Device")
			time.sleep(0.01)
			lcd.cursor_pos = (1,0)
			time.sleep(0.01)
			lcd.write_string("Connected")
			time.sleep(5)


def test_loop():
	lcd.cursor_pos = (1,15)
	time.sleep(1)
	lcd.write_string('\x02')
	time.sleep(5)
def test_func():
	print("testing")

loop()
lcd.clear()
lcd.close()
print("exiting")		
