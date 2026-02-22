import sqlite3
import sqlalchemy
import subprocess
import wget
from sqlalchemy import text
from sqlalchemy import create_engine
from pathlib import Path
import os
import pandas as pd
FOLDER_PATH = Path(r"C:\Users\Dell\Downloads\Deepdoctection-main")
from logger.logger import logger
import time
logs=logger()
url =r"https://imacx.in/PulsePharmaLive/modules/SecondarySales/upload"
def create_database():
    # create sqlite db
    con = sqlite3.connect(r'C://Users//Dell//Downloads//Deepdoctection-main//ocrdata55.db')
    cur = con.cursor()
    cur.execute('create Table if not exists pdf_files ("index" , "StockistCode"  TEXT, "0" TEXT, "1" TEXT, "2", "3", "4", "5", "6", "7", "8","9","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25")')
    logs.save(f"created pdf_files table at {time.ctime()}")
    cur.execute('create Table if not exists jpeg_files ("index" , "StockistCode" , "0", "1", "2", "3", "4", "5", "6", "7", "8","9","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25")')
    logs.save(f"created jpeg_files table at {time.ctime()}")
    cur.execute('create Table if not exists xls_files ("index" , "StockistCode" , "0", "1", "2", "3", "4", "5", "6", "7","8","9","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25")')
    logs.save(f"created xls_files table at {time.ctime()}")
    cur.execute('create Table if not exists xlsx_files ("index" , "StockistCode" , "0", "1", "2", "3", "4", "5", "6", "7", "8","9","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25")')
    logs.save(f"created xlsx_files table at {time.ctime()}")
    cur.execute('create Table if not exists csv_files ("index" , "StockistCode" , "0", "1", "2", "3", "4", "5", "6", "7", "8","9","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25")')
    logs.save(f"created csv_files table at {time.ctime()}")
    cur.execute('create Table if not exists Maximus_closing_files ("index" INTEGER PRIMARY KEY AUTOINCREMENT unique, "Slno","columns1" ,"StockistCode","Product Name","Product Code","Closing Qty /Qoh")')
    logs.save(f"created MAximus Closing_files table at {time.ctime()}")
    cur.execute('create Table if not exists  Maximus_closing_salesExtract_files ("index" INTEGER PRIMARY KEY AUTOINCREMENT unique, "Slno","Column1" ,"StockistCode","Product_name","Product_code","Jan_closing","SalesExtract","Diff")')
    logs.save(f"created Maximus Closing Sales Extract_files table at {time.ctime()}")
    cur.execute('create Table if not exists upload_files ("index" INTEGER PRIMARY KEY AUTOINCREMENT unique,"name","date" ,"StockistCode" ,"territory"  ,"Division","base","Download_url" )')
    logs.save(f"created upload_files table at {time.ctime()}")

    con.commit()
     
    #create sqlite engine
    engine = create_engine('sqlite:///C://Users//Dell//Downloads//Deepdoctection-main//ocrdata55.db',echo=False)
    return engine

def upload_file():
    os.chdir(str(FOLDER_PATH / "uploads"))
    if not os.path.exists(r"C:\Users\Dell\Downloads\Deepdoctection-main\uploads\upload"):
       wget.download(url)
       time.sleep(5)
       logs.save(f'Downloaded upload file at {time.ctime()}')
    else:       
       os.remove(r"C:\Users\Dell\Downloads\Deepdoctection-main\uploads\upload")
       time.sleep(5)
       wget.download(url)
       time.sleep(5)
       logs.save(f'Downloaded upload file at {time.ctime()}')

    #Download the Upload file
    with open("test.txt","w") as outputfile:
         subprocess.run([r'C:\Program Files\Git\usr\bin\gawk.exe',"-F",'[<>]','{print $13}',r"C:\Users\Dell\Downloads\Deepdoctection-main\uploads\upload"],stdout=outputfile,check=True,text=True)
    with open("date.txt","w") as outputfile:
         subprocess.run([r'C:\Program Files\Git\usr\bin\gawk.exe',"-F",'[<>]','{print $19}',r"C:\Users\Dell\Downloads\Deepdoctection-main\uploads\upload"],stdout=outputfile,check=True,text=True)
    logs.save(f'Split test and Date upload file at {time.ctime()}')    

    df1 = pd.read_table("test.txt",header=None)[2:]
    df2 = pd.read_table("date.txt",header=None)[1:]
    df =pd.DataFrame(columns=['name','date'])
    df['name'] = df1
    df['date'] = df2
    df['date'] = pd.to_datetime(df['date'],errors="ignore",infer_datetime_format=True)
    df['StockistCode'] = df['name'].apply(lambda x: x.split('_')[1] )          
    df['territory'] = df['name'].apply(lambda x: x.split('_')[0] ) 
    df['Division'] = df['name'].apply(lambda x: x.split('-')[0] )
    df['base'] =r"https://imacx.in/PulsePharmaLive/modules/SecondarySales/upload"
    df['Download_url'] = df['base'] +"/" + df['name']
    df.to_sql(name="upload_files",con=create_database(), if_exists='replace')
    logs.save(f'uploaded to table upload_files at {time.ctime()}')    
     
    #df_jan = pd.read_excel(r'C:\Users\e10630\Downloads\max_jan.xlsx')
    #df_jan.to_sql(name="Maximus_closing_salesExtract_files",con=create_database(), if_exists='replace')
    #df_closing = pd.read_excel(r'C:\Users\e10630\Downloads\Maximus_closing_DEC-2025.xlsx')
    #df_closing.to_sql(name="Maximus_closing_files",con=create_database(), if_exists='replace')   
    #df_one = pd.read_excel(r"D:\Deepdoctection-main\Deepdoctection-main\uploads\merged_today.xlsx",header=None)
    #df_one.to_sql(name="xlsx_files",con=create_database(), if_exists='replace')
    print("uploads to database  completed")
    os.chdir(str(FOLDER_PATH))
