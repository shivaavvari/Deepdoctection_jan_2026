import os
from pathlib import Path

FOLDER_PATH = Path(r"C:\Users\Dell\Downloads\Deepdoctection-main")

class logger():
    def __init__(self):
        if not os.path.exists(str(FOLDER_PATH / 'logger'/ 'logs.txt')):
            os.makedirs(str(FOLDER_PATH / 'logger'),exist_ok=True)
    def save(self, text):
        file = os.path.join(str(FOLDER_PATH / 'logger'),'logs.txt')
        with open(file,'a') as f:
            f.write(text+'\n')

