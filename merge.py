import pandas as pd
import glob2
from pathlib import Path
import shutil 
import os 
#FOLDER_PATH = Path(r"D:\deepdoctection-main\deepdoctection-main")
#Stockist = FOLDER_PATH / "excel4"

test=['KABGL18',
'ORPUR02',
'ORBBS02',
'ORBBS03',
'ORBBS04',
'MHMLU03',
'TNCHN0033',
'TNCHN0035',
'TNCHN03',
'TNCHN04',
'TNCHN05',
'TNCHN09',
'TNCHN10',
'TNCHN11',
'TNCHN12',
'TNCHN13',
'TNCHN15',
'TNCHN16',
'ORCTK010',
'ORSLP01',
'MHVRR02',
'DELDEL37',
]


FOLDER_PATH = Path(r"D:\PythonProject")
Stockist = FOLDER_PATH / "Downloads_today"
#Stockist = FOLDER_PATH / "pdf_file"
files = glob2.glob(str(Stockist /"*.*"))

if not os.path.exists(str(FOLDER_PATH/"test_dir")):
       os.mkdir(str(FOLDER_PATH/"test_dir"))
       os.chdir(str(FOLDER_PATH/"test_dir"))
       for file in files:
           if file.split('\\')[3].split('_')[1] in test:
              shutil.copy(file,str(FOLDER_PATH/"test_dir"))
         



#xlsx_files = glob2.glob(str(Stockist / "*.*"))
#merged_df = pd.concat([pd.read_excel(file) for file in xlsx_files], ignore_index=True)
         
#print(merged_df)
#merged_df.to_excel("test10.xlsx")
