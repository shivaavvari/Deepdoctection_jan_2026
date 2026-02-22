import  requests
import subprocess
import wget
import os 
from logger.logger import logger 
from pathlib import Path
import pandas as pd
from database import create_database
import time
import glob2
import shutil
FOLDER_PATH = Path(r"C:\Users\Dell\Downloads\Deepdoctection-main")
logs = logger()

url =r"https://imacx.in/PulsePharmaLive/modules/SecondarySales/upload"

def download_process_upload():
    if not os.path.exists(str(FOLDER_PATH / "up")):
        os.makedirs(str(FOLDER_PATH / "up"),exist_ok=True)
        os.chdir(str(FOLDER_PATH / "up"))
    else:
        os.chdir(str(FOLDER_PATH / "up"))
    if  os.path.exists(r"C:\Users\Dell\Downloads\Deepdoctection-main\up\upload"):
        os.remove(r"C:\Users\Dell\Downloads\Deepdoctection-main\up\upload")
    time.sleep(5)
    wget.download(url)
    time.sleep(5)
    logs.save(f'Downloaded upload file at {time.ctime()}')
    #Download the Upload file
    with open("test.txt","w") as outputfile:
         subprocess.run([r'C:\Program Files\Git\usr\bin\gawk.exe',"-F",'[<>]','{print $13}',r'C:\Users\Dell\Downloads\Deepdoctection-main\up\upload'],stdout=outputfile,check=True,text=True)
    with open("date.txt","w") as outputfile:
         subprocess.run([r'C:\Program Files\Git\usr\bin\gawk.exe',"-F",'[<>]','{print $19}',r'C:\Users\Dell\Downloads\Deepdoctection-main\up\upload'],stdout=outputfile,check=True,text=True)
    logs.save(f'Split test and Date upload file at {time.ctime()}')    
    print("Process completed")    
    os.chdir(str(FOLDER_PATH))
    
    




def download_urls(url,download_folder="Downloads",logger_dir="logger"):
    url = rf'{url}'
    if not os.path.exists(download_folder):
        os.makedirs(download_folder,exist_ok=True)
    if not os.path.exists(logger_dir):
        os.makedirs(logger_dir,exist_ok=True)

    file_name = url.split('/')[-1]
    file_path = os.path.join(download_folder,file_name)
    try:
        with requests.get(url,stream=True) as r:
            r.raise_for_status()
            if r.status_code=='200':
               with open(file_path,'wb') as f:
                  for chunk in r.iter_content(chunk_size=8192):
                      f.write(chunk)
                  print(f"Downloading {url} : {file_name}")
                  logs.save(f"download Success {file_name} : {e}")

    except requests.exceptions.RequestException as e:
        print(f"downloading Failed {file_name} : {e}")
        logs.save(f"downloading Failed {file_name} : {e}")
        return

def download_files():
    urls = []
    test = 'test.csv'
    with open(test, 'r+') as f:
        for line in f.readlines():
            line = line.replace('\n', '')
            urls.append(line)
    for url in urls:
        try:    
            download_urls(url, download_folder="Downloads",logger_dir="logger")
        except Exception as e:
            print(f"Exception occured {e}")
            continue
    os.chdir(str(FOLDER_PATH))
            
           

