import spotipy.util as util
import requests
from gpiozero import LED, Button
import time

red_set = LED(18)
p1 = LED(12)
p2 = LED(27)
red_set.blink(on_time = 0.5, off_time = 0.5, n = 3)
time.sleep(3)

