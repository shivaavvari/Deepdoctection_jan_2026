import glob2
import os
from pathlib import Path
import shutil

FOLDER_PATH = Path(r"C:\Users\Dell\Downloads\Deepdoctection-main")
Stockist = FOLDER_PATH / "sec_statement NOV-25"

def check():
    pdf_files = glob2.glob(str(FOLDER_PATH/"pdf_file"/"*.pdf")) 
    converted_pdf_files = glob2.glob(str(FOLDER_PATH/"converted_pdf_file"/"*.xlsx"))
    y = [ Path(file).stem for file in converted_pdf_files]
    if not os.path.exists(str(FOLDER_PATH/"skipped_pdf_file")):
        new_path =FOLDER_PATH/"skipped_pdf_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    for file in pdf_files:
        if Path(file).stem  in y:
                 pass
        else:
                 shutil.copy(file,FOLDER_PATH/"skipped_pdf_file")

    jpg_files = glob2.glob(str(FOLDER_PATH/"jpg_file"/"*.jpg")) 
    converted_jpg_files = glob2.glob(str(FOLDER_PATH/"converted_jpg_file"/"*.xlsx"))
    y = [ Path(file).stem for file in converted_jpg_files]
    if not os.path.exists(str(FOLDER_PATH/"skipped_jpg_file")):
        new_path =FOLDER_PATH/"skipped_jpg_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    for file in jpg_files:
        if Path(file).stem  in y:
	         pass
        else:
                 shutil.copy(file,FOLDER_PATH/"skipped_jpg_file")
    jpeg_files = glob2.glob(str(FOLDER_PATH/"jpeg_file"/"*.jpeg")) 
    converted_jpeg_files = glob2.glob(str(FOLDER_PATH/"converted_jpeg_file"/"*.xlsx"))
    y = [ Path(file).stem for file in converted_jpeg_files]
    if not os.path.exists(str(FOLDER_PATH/"skipped_jpeg_file")):
        new_path =FOLDER_PATH/"skipped_jpeg_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    for file in jpeg_files:
        if Path(file).stem  in y:
	         pass
        else:
                 shutil.copy(file,FOLDER_PATH/"skipped_jpeg_file")
    png_files = glob2.glob(str(FOLDER_PATH/"png_file"/"*.png")) 
    converted_png_files = glob2.glob(str(FOLDER_PATH/"converted_png_file"/"*.xlsx"))
    y = [ Path(file).stem for file in converted_png_files]
    if not os.path.exists(str(FOLDER_PATH/"skipped_png_file")):
        new_path =FOLDER_PATH/"skipped_png_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    for file in png_files:
        if Path(file).stem  in y:
	         pass
        else:
                 shutil.copy(file,FOLDER_PATH/"skipped_png_file")
