import os
import eel

from engine.features import *
from engine.command import *

def start():
    # Initialize Eel with your UI folder
    eel.init("www")

    # Play assistant start sound
    playAssistantSound()

    # Open Edge app window
    os.system('start msedge.exe --app="http://localhost:8000/index.html"')

    # Start the Eel server (blocking)
    eel.start('index.html', mode=None, host='localhost', block=True)
