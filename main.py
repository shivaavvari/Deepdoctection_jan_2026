#import neccessary Libraries
import shutil
import pytesseract
import tabula
import io
import os
import cv2 as cv
import glob2 
import numpy as np
import pandas as pd
import img2pdf
import deepdoctection as dd
import win32com.client as win32


from typing import Any, Tuple, Union
from PIL import Image
from pydantic import BaseModel ,AnyUrl
from ocrmypdf import ocr
from fastapi import FastAPI ,Request
from fastapi.responses import  HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from typing import Any, Tuple, Union
from pydantic import BaseModel
from preprocess1 import process_pdf,preprocess_jpeg,preprocess_jpeg1,process_ocr_pdf
from IPython.core.display import HTML
from matplotlib import pyplot as plt
from more_itertools import batched
from dataclasses import asdict
from database import create_database ,upload_file
from download import download_process_upload , download_files
from check import check 

pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR"

#set up  Folder Path
FOLDER_PATH = Path(r"C:\Users\Dell\Downloads\Deepdoctection-main")
Stockist = FOLDER_PATH / "sec_statement NOV-25"
app = FastAPI()
app.mount("/static",StaticFiles(directory="static"),name='static')
templates = Jinja2Templates(directory="templates")
# set get route for "/"
@app.get("/")
async def read_root(request:Request):
    jpeg_files = glob2.glob(str(Stockist /"*.jpeg"))
    if not os.path.exists(str(FOLDER_PATH/"jpeg_file")):
        os.mkdir(str(FOLDER_PATH/"jpeg_file"))
        for file in jpeg_files:
            os.chdir(str(FOLDER_PATH/"jpeg_file"))
            shutil.copy(file,FOLDER_PATH/"jpeg_file")
           
    jpg_files = glob2.glob(str(Stockist / "*.jpg"))
    if not os.path.exists(str(FOLDER_PATH/"jpg_file")):
        os.mkdir(str(FOLDER_PATH/"jpg_file"))
        for file in jpg_files:
            os.chdir(str(FOLDER_PATH/"jpg_file"))
            shutil.copy(file,FOLDER_PATH/"jpg_file")
    
    png_files = glob2.glob(str(Stockist / "*.png"))
    if not os.path.exists(str(FOLDER_PATH/"png_file")):
        os.mkdir(str(FOLDER_PATH/"png_file"))
        for file in png_files:
            os.chdir(str(FOLDER_PATH/"png_file"))
            shutil.copy(file,FOLDER_PATH/"png_file")


    pdf_files = glob2.glob(str(Stockist / "*.pdf"))
    if not os.path.exists(str(FOLDER_PATH/"pdf_file")):
        os.mkdir(str(FOLDER_PATH/"pdf_file"))
        for file in pdf_files:
            os.chdir(str(FOLDER_PATH/"pdf_file"))
            shutil.copy(file,FOLDER_PATH/"pdf_file")
   

    xls_files = glob2.glob(str(Stockist / "*.xls"))
    if not os.path.exists(str(FOLDER_PATH/"xls_file")):
        os.mkdir(str(FOLDER_PATH/"xls_file"))
        for file in xls_files:
            os.chdir(str(FOLDER_PATH/"xls_file"))
            shutil.copy(file,FOLDER_PATH/"xls_file")
   
    xlsx_files = glob2.glob(str(Stockist / "*.xlsx"))
    if not os.path.exists(str(FOLDER_PATH/"xlsx_file")):
        os.mkdir(str(FOLDER_PATH/"xlsx_file"))
        for file in xlsx_files:
            os.chdir(str(FOLDER_PATH/"xlsx_file"))
            shutil.copy(file,FOLDER_PATH/"xlsx_file")
    
    csv_files = glob2.glob(str(Stockist / "*.csv"))
    if not os.path.exists(str(FOLDER_PATH/"csv_file")):
        os.mkdir(str(FOLDER_PATH/"csv_file"))
        for file in csv_files:
            os.chdir(str(FOLDER_PATH/"csv_file"))
            shutil.copy(file,FOLDER_PATH/"csv_file")
    create_database()   
    check()
    #upload_file()
    #download_process_upload()
    skipped_pdf_files = glob2.glob(str(FOLDER_PATH/"skipped_pdf_file"/"*.pdf")) 
    skipped_jpeg_files = glob2.glob(str(FOLDER_PATH/"skipped_jpeg_file"/"*.jpeg")) 
    skipped_jpg_files = glob2.glob(str(FOLDER_PATH/"skipped_jpg_file"/"*.jpg")) 
    skipped_png_files = glob2.glob(str(FOLDER_PATH/"skipped_png_file"/"*.png")) 
    skipped_xlsx_files = skipped_xls_files = skipped_csv_files = 0
    all_files = jpeg_files + jpg_files + pdf_files + xls_files + xlsx_files + csv_files + png_files
 	
    return templates.TemplateResponse(  request=request, 
                                        name="index.html",
                                        context={
                                      "total_files": len(all_files),
                                      "jpg_count": len(jpg_files),
                                      "png_count" : len(png_files),
                                      "pdf_count":len(pdf_files),
                                      "jpeg_count":len(jpeg_files),
                                      "xls_count":len(xls_files),
                                      "xlsx_count":len(xlsx_files),
                                      "skipped_pdf_count":len(skipped_pdf_files),
                                      "skipped_jpeg_count":len(skipped_jpeg_files),
                                      "skipped_jpg_count":len(skipped_jpg_files),
                                      "skipped_png_count":len(skipped_png_files),
                                      "skipped_xlsx_count":skipped_xlsx_files,
                                      "skipped_xls_count":skipped_xls_files,
                                      "skipped_csv_count":	skipped_csv_files } )
    
#Set up Base Model for Pdf file
class pdf_file(BaseModel):
    name: str
    description: str | None = None
    url : AnyUrl
   
    tags: list[str] = []

#set up get route for fetching PDF files
@app.get("/pdf_file/", response_model=list[pdf_file])
async def pdf_list(request:Request) -> Any:
 
    pdf_files = glob2.glob(str(FOLDER_PATH/"pdf_file"/"*.pdf"))
    results=[]
    for pdf in pdf_files:
        file_name = os.path.basename(pdf)
        results.append(pdf_file(
            name=file_name,
            description="A pdf File",
            url = f' file:///{str(FOLDER_PATH/"pdf_file"/file_name)} ',
       
            tags=["pdf","file"]
        ))
        
    return results

@app.get("/pdfs_file/", response_model=list[pdf_file])
async def pdf_list(request:Request) -> Any:
 
    pdf_files = glob2.glob(str(FOLDER_PATH/"pdf_file"/"*.pdf"))
    results=[]
    for pdf in pdf_files:
        file_name = os.path.basename(pdf)
        results.append(pdf_file(
            name=file_name,
            description="A pdf File",
            url = f' file:///{str(FOLDER_PATH/"pdf_file"/file_name)} ',
       
            tags=["pdf","file"]
        ))
        
    return templates.TemplateResponse(request=request,name="pdf_file.html")


# set up basemodel for Jpg_File
class jpg_file(BaseModel):
    name: str
    description: str | None = None
    url : AnyUrl
    tags: list[str] = []

#set up get route for fetching Jpg files
@app.get("/jpg_file/", response_model=list[jpg_file])
async def jpg_list(request:Request) -> Any:
    jpg_files = glob2.glob(str(FOLDER_PATH/"jpg_file"/"*.jpg"))
    results=[]
    for jpg in jpg_files:
        file_name = os.path.basename(jpg)
        results.append(jpg_file(
            name=file_name,
            url = f' file:///{str(FOLDER_PATH/"jpg_file"/file_name)} ',
            description="Jpg file in the directory",
            tags=["jpg","file"]
        ))
        
    return results
#set up get route for fetching Jpg files
@app.get("/jpgs_file/", response_model=list[jpg_file])
async def jpg_list(request:Request) -> Any:
    jpg_files = glob2.glob(str(FOLDER_PATH/"jpg_file"/"*.jpg"))
    results=[]
    for jpg in jpg_files:
        file_name = os.path.basename(jpg)
        results.append(jpg_file(
            name=file_name,
            url = f' file:///{str(FOLDER_PATH/"jpg_file"/file_name)} ',
            description="Jpg file in the directory",
            tags=["jpg","file"]
        ))
        
    return templates.TemplateResponse(request=request,name="jpg_file.html")



#Set up Base model for Jpg_file
class jpeg_file(BaseModel):
    name: str
    url : AnyUrl
    description: str | None = None
    tags: list[str] = []

#Set up get route for Jpeg File
@app.get("/jpeg_file/", response_model=list[jpeg_file])
async def jpeg_list(request:Request) -> Any:
    jpeg_files = glob2.glob(str(FOLDER_PATH/"jpeg_file"/"*.jpeg"))
    results=[]
    for jpeg in jpeg_files:
        file_name = os.path.basename(jpeg)
        results.append(jpeg_file(
            name=file_name,
            url = f' file:///{str(FOLDER_PATH/"jpeg_file"/file_name)} ',             
            description="Jpeg file in the directory",
            tags=["jpeg","file"]
        ))
        
    return results
@app.get("/jpegs_file/", response_model=list[jpeg_file])
async def jpeg_list(request:Request) -> Any:
    jpeg_files = glob2.glob(str(FOLDER_PATH/"jpeg_file"/"*.jpeg"))
    results=[]
    for jpeg in jpeg_files:
        file_name = os.path.basename(jpeg)
        results.append(jpeg_file(
            name=file_name,
            url = f' file:///{str(FOLDER_PATH/"jpeg_file"/file_name)} ',             
            description="Jpeg file in the directory",
            tags=["jpeg","file"]
        ))
        
    return templates.TemplateResponse(request=request,name="jpeg_file.html")

    

#Set up Base model for png_file
class png_file(BaseModel):
    name: str
    url : AnyUrl
    description: str | None = None
    tags: list[str] = []

#Set up get route for Jpeg File
@app.get("/png_file/", response_model=list[png_file])
async def png_list(request:Request) -> Any:
    png_files = glob2.glob(str(FOLDER_PATH/"png_file"/"*.png"))
    results=[]
    for png in png_files:
        file_name = os.path.basename(png)
        results.append(png_file(
            name=file_name,
            description="Png file in the directory",
            url = f' file:///{str(FOLDER_PATH/"png_file"/file_name)} ',
            tags=["Png","file"]
        ))
        
    return results
@app.get("/pngs_file/", response_model=list[png_file])
async def png_list(request:Request) -> Any:
    png_files = glob2.glob(str(FOLDER_PATH/"png_file"/"*.png"))
    results=[]
    for png in png_files:
        file_name = os.path.basename(png)
        results.append(png_file(
            name=file_name,
            description="Png file in the directory",
            url = f' file:///{str(FOLDER_PATH/"png_file"/file_name)} ',
            tags=["Png","file"]
        ))
        
    return templates.TemplateResponse(request=request,name="png_file.html")

#set up BaseModel for Xls_file
class xls_file(BaseModel):
    name: str
    description: str | None = None
    url : AnyUrl
    tags: list[str] = []

#set up get route for Xls_file
@app.get("/xls_file/", response_model=list[xls_file])
async def xls_list(request:Request) -> Any:
    xls_files = glob2.glob(str(FOLDER_PATH/"xls_file"/"*.xls"))
    results=[]
    for xls in xls_files:
        file_name = os.path.basename(xls)
        results.append(xls_file(
            name=file_name,
            description="xls file in the directory",
            url = f' file:///{str(FOLDER_PATH/"xls_file"/file_name)} ',
            tags=["xls","file"]
        ))
        
    return results

@app.get("/xls_x_file/", response_model=list[xls_file])
async def xls_list(request:Request) -> Any:
    xls_files = glob2.glob(str(FOLDER_PATH/"xls_file"/"*.xls"))
    results=[]
    for xls in xls_files:
        file_name = os.path.basename(xls)
        results.append(xls_file(
            name=file_name,
            description="xls file in the directory",
            url = f' file:///{str(FOLDER_PATH/"xls_file"/file_name)} ',
            tags=["xls","file"]
        ))
        
    return templates.TemplateResponse(request=request,name="xls_file.html")




#set up get route for Xls_file
@app.get("/converted_xls_file/", response_model=list[xls_file])
async def converted_xls_list() -> Any:
    xls_files = glob2.glob(str(FOLDER_PATH/"xls_file"/"*.xls"))

    results=[]
    for xls in xls_files:
        file_name = os.path.basename(xls)
        try:       
            excel = win32.Dispatch("Excel.application")
            wb =excel.Workbooks.Open(xls)
            wb.SaveAs(xls,FileFormat=51)
            wb.Close(False)
            excel.Application.Quit()
        except Exception as e:
            print("error occured")
            shutil.move(xls,str(FOLDER_PATH))
    xls_files = glob2.glob(str(FOLDER_PATH/"xls_file"/"*.xls"))
    os.chdir(str(FOLDER_PATH))
    for xls in xls_files:
        df=pd.read_excel(xls,engine="openpyxl",header=None)
        df_cols = list(df.columns)
        df_cols.insert(0, 'StockistCode')
        df['StockistCode'] = Path(xls).stem.split('_')[1]
        df = pd.DataFrame(df, columns=df_cols)    
        df.to_sql(name="xls_files",con=create_database(), if_exists='append')
        results.append(xls_file(
            name=xls,
            description="xls file in the directory",
            url = f' file:///{str(FOLDER_PATH/"xls_file"/file_name)} ',
            tags=["xls","file"]
        ))
        
    return results


#Set up Basemodel for XLsx_file
class xlsx_file(BaseModel):
    name: str
    description: str | None = None
    url : AnyUrl
    tags: list[str] = []

#set up get route for Xlsx_file
@app.get("/xlsx_file/", response_model=list[xls_file])
async def xlsx_list(request:Request) -> Any:
    xlsx_files = glob2.glob(str(FOLDER_PATH/"xlsx_file"/"*.xls"))
    results=[]
    for xls in xlsx_files:
        file_name = os.path.basename(xls)
        results.append(xlsx_file(
            name=file_name,
            description="xlsx file in the directory",
            url = f' file:///{str(FOLDER_PATH/"xlsx_file"/file_name)} ',
            tags=["xlsx","file"]
        ))
        
    return results
#set up get route for Xlsx_file
@app.get("/xlsx_x_file/", response_model=list[xls_file])
async def xlsx_list(request:Request) -> Any:
    xlsx_files = glob2.glob(str(FOLDER_PATH/"xlsx_file"/"*.xls"))
    results=[]
    for xls in xlsx_files:
        file_name = os.path.basename(xls)
        results.append(xlsx_file(
            name=file_name,
            description="xlsx file in the directory",
            url = f' file:///{str(FOLDER_PATH/"xlsx_file"/file_name)} ',
            tags=["xlsx","file"]
        ))
        
    return templates.TemplateResponse(request=request,name="xlsx_file.html")

#set up get route for xlsx files
@app.get("/converted_xlsx_file/", response_model=list[xlsx_file])
async def converted_xlsx_list() -> Any:
    xlsx_files = glob2.glob(str(FOLDER_PATH/"xlsx_file"/"*.xlsx"))
    results=[]
    os.chdir(str(FOLDER_PATH))
    for xlsx in xlsx_files:
        file_name = os.path.basename(xlsx)
        df=pd.read_excel(xlsx,engine="openpyxl",header=None)
        df_cols = list(df.columns)
        df_cols.insert(0, 'StockistCode')
        df['StockistCode'] = Path(xlsx).stem.split('_')[1]
        df = pd.DataFrame(df, columns=df_cols)    
        df.to_sql(name="xls_files",con=create_database(), if_exists='append')
        results.append(xlsx_file(
            name=file_name,
            description="xls xfile in the directory",
            url = f' file:///{str(FOLDER_PATH/"xlsx_file"/file_name)} ',

            tags=["xlsx","file"]
        ))
        
    return results

# Set up Base model for Converting Pdf files 
class converted_pdf_file(BaseModel):
    name: str
    description: str | None = None
    tags: list[str] = []

#set up get route for Converting Pdf Files
@app.get("/converted_pdf_file/", response_model=list[converted_pdf_file])
async def converted_pdf_list() -> Any:
 
    pdf_files = glob2.glob(str(FOLDER_PATH/"pdf_file"/"*.pdf"))
    if not os.path.exists(str(FOLDER_PATH/"converted_pdf_file")):
        file_name = str(FOLDER_PATH/"converted_pdf_file")
        os.mkdir(str(file_name))
        os.chdir(str(file_name))
    
    return process_pdf(pdf_files=pdf_files)

@app.get("/converted_ocr_pdf_file/", response_model=list[converted_pdf_file])
async def converted_ocr_pdf_list() -> Any:
 
    pdf_files = glob2.glob(str(FOLDER_PATH/"pdf_file"/"*.pdf"))
    if not os.path.exists(str(FOLDER_PATH/"converted_pdf_file")):
        file_name = str(FOLDER_PATH/"converted_pdf_file")
        os.mkdir(str(file_name))
        os.chdir(str(file_name))
    
    return process_ocr_pdf(pdf_files=pdf_files)





#set up get route for Converting skipped Pdf Files
@app.get("/skipped_pdf_file/", response_model=list[converted_pdf_file])
async def skipped_pdf_list() -> Any:
 
    skipped_pdf_files = glob2.glob(str(FOLDER_PATH/"skipped_pdf_file"/"*.pdf"))
    os.chdir(str(FOLDER_PATH/"skipped_pdf_file"))
    
    return process_pdf(pdf_files=skipped_pdf_files)


@app.get("/Snapjpeg_file/", response_model=list[converted_pdf_file])
async def Snapjpeg_file_list() -> Any:
        jpeg_files = glob2.glob(str(FOLDER_PATH / "jpeg_file" / "*.jpg"))
        if not os.path.exists(str(FOLDER_PATH / "jpeg_file_snaps")):
            os.mkdir(str(FOLDER_PATH / "jpeg_file_snaps"))
            os.chdir(str(FOLDER_PATH / "jpeg_file_snaps"))
        os.chdir(str(FOLDER_PATH / "jpeg_file_snaps"))
        for file in jpeg_files:
            try:
                img2 = cv.imread(file)
                height  = img2.shape[0]
                width = img2.shape[1]
                scaling_factor = 2
                img2 = cv.resize(img2, (height*2, width*2), interpolation=cv.INTER_CUBIC)
                cv.imwrite(file,img2)

                file1 = os.path.basename(file).replace(".jpeg", ".pdf")
                ocr(file, file1, force_ocr=True, image_dpi=300)
            except Exception as e:
                print("ocr exception {file}:{e}")
                continue
        pdf_files = glob2.glob(str(FOLDER_PATH / "jpeg_file_snaps" / "*.pdf"))
        if not os.path.exists(str(FOLDER_PATH / "jpeg_file_snaps_1")):
            os.mkdir(str(FOLDER_PATH / "jpeg_file_snaps_1"))
            os.chdir(str(FOLDER_PATH / "jpeg_file_snaps_1"))
        os.chdir(str(FOLDER_PATH / "jpeg_file_snaps_1"))
        return process_pdf(pdf_files)



@app.get("/Snapjpg_file/", response_model=list[converted_pdf_file])
async def Snapjpg_file_list() -> Any:
        jpg_files = glob2.glob(str(FOLDER_PATH / "jpg_file" / "*.jpg"))
        if not os.path.exists(str(FOLDER_PATH / "jpg_file_snaps")):
            os.mkdir(str(FOLDER_PATH / "jpg_file_snaps"))
            os.chdir(str(FOLDER_PATH / "jpg_file_snaps"))
        
        os.chdir(str(FOLDER_PATH / "jpg_file_snaps"))

        for file in jpg_files:
            try:
                img2 = cv.imread(file)
                height  = img2.shape[0]
                width = img2.shape[1]
                scaling_factor = 2
                img2 = cv.resize(img2, (height*2, width*2), interpolation=cv.INTER_CUBIC)
                cv.imwrite(file,img2)
                
                file1 = os.path.basename(file).lower().replace(".jpg", ".pdf")
                ocr(file, file1, force_ocr=True, image_dpi=300)
            except Exception as e:
                print("ocr exception {file}:{e}")
                continue
        pdf_files = glob2.glob(str(FOLDER_PATH / "jpg_file_snaps" / "*.pdf"))
        if not os.path.exists(str(FOLDER_PATH / "jpg_file_snaps_1")):
            os.mkdir(str(FOLDER_PATH / "jpg_file_snaps_1"))
            os.chdir(str(FOLDER_PATH / "jpg_file_snaps_1"))
        os.chdir(str(FOLDER_PATH / "jpg_file_snaps_1"))
        return process_pdf(pdf_files)
@app.get("/Snappng_file/", response_model=list[converted_pdf_file])
async def Snappng_file_list() -> Any:
        png_files = glob2.glob(str(FOLDER_PATH / "png_file" / "*.png"))
        if not os.path.exists(str(FOLDER_PATH / "png_file_snaps")):
            os.mkdir(str(FOLDER_PATH / "png_file_snaps"))
            os.chdir(str(FOLDER_PATH / "png_file_snaps"))
        os.chdir(str(FOLDER_PATH / "png_file_snaps"))
        for file in png_files:
            try:
                img2 = cv.imread(file)
                height  = img2.shape[0]
                width = img2.shape[1]
                scaling_factor = 2
                img2 = cv.resize(img2, (height*2, width*2), interpolation=cv.INTER_CUBIC)
                #blur = cv.GaussianBlur(img2, (5, 5), 0)
                #ret, thres = cv.threshold(blur, 0, 255, cv.THRESH_BINARY)
                cv.imwrite(file,img2)
                file1 = os.path.basename(file).lower()+ ".pdf"
                file1 = file1.replace('.png','')
                with open(file1, "wb") as f:
                      f.write(img2pdf.convert(file)) 
                
                #ocr(file, file, force_ocr=True, image_dpi=300)
            except Exception as e:
                print("ocr exception {file}:{e}")
                continue
        pdf_files = glob2.glob(str(FOLDER_PATH / "png_file_snaps" / "*.pdf"))
        if not os.path.exists(str(FOLDER_PATH / "png_file_snaps_1")):
            os.mkdir(str(FOLDER_PATH / "png_file_snaps_1"))
            os.chdir(str(FOLDER_PATH / "png_file_snaps_1"))
        os.chdir(str(FOLDER_PATH / "png_file_snaps_1"))
        return process_pdf(pdf_files)

@app.get("/Snaptest_file/", response_model=list[converted_pdf_file])
async def Snaptest_file_list() -> Any:
        jpg_files = glob2.glob(str(FOLDER_PATH / "jpg_file"/ "*.jpg"))
        jpg_files_path = str(FOLDER_PATH/"jpg_file")
        if not os.path.exists(str(FOLDER_PATH / "jpg_file_snaps_test")):
            os.mkdir(str(FOLDER_PATH / "jpg_file_snaps_test"))
            os.chdir(str(FOLDER_PATH / "jpg_file_snaps_test"))
        os.chdir(str(FOLDER_PATH / "jpg_file_snaps_test"))
        return preprocess_jpeg1(jpg_files,jpg_files_path)

#set up Base model for serving Excel files.
class converted_jpeg_file(BaseModel):
    name: str
    description: str | None = None
    tags: list[str] = []

#set up get route for Converting jpeg_files.
@app.get("/converted_jpeg_file/", response_model=list[converted_jpeg_file])
async def converted_jpeg_list() -> Any:
    #list all jpeg files in Folder     
    jpeg_files = str(FOLDER_PATH/"jpeg_file")
    #Create if  not exists requisite folders
    if not os.path.exists(str(FOLDER_PATH/"converted_jpeg_file")):
        new_path =FOLDER_PATH/"converted_jpeg_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    return preprocess_jpeg(jpeg_files=jpeg_files)

#set up get route for Converting png files to Excel.
@app.get("/converted_png_file/", response_model=list[converted_jpeg_file])
async def converted_png_list() -> Any:
    #list all png files in Folder  
    png_files = str(FOLDER_PATH/"png_file")
    #Create if  not exists requisite folders
    if not os.path.exists(str(FOLDER_PATH/"converted_png_file")):
        new_path =FOLDER_PATH/"converted_png_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    return preprocess_jpeg(jpeg_files=png_files)


#convert jpg files into excel 
@app.get("/converted_jpg_file/", response_model=list[converted_jpeg_file])
async def converted_jpg_list() -> Any:
    #list all jpg files in Folder 
    jpg_files = str(FOLDER_PATH/"jpg_file")
    #Create if  not exists requisite folders
    if not os.path.exists(str(FOLDER_PATH/"converted_jpg_file")):
        new_path =FOLDER_PATH/"converted_jpg_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    return preprocess_jpeg(jpeg_files=jpg_files)


#create a basemodel for serving excel files.
class converted_tabula_file(BaseModel):
    name: str
    description: str | None = None
    url : AnyUrl
    tags: list[str] = []


#convert pdf files into excel using py-tabula library
@app.get("/converted_tabula_file/", response_model=list[converted_tabula_file])
async def converted_tabula_list() -> Any:
    #list all pdf files in Folder
    pdf_files = glob2.glob(str(FOLDER_PATH/"pdf_file"/"*.pdf"))
    #Create if  not exists requisite folders
    if not os.path.exists(str(FOLDER_PATH/"converted_tabula_file")):
        new_path =FOLDER_PATH/"converted_tabula_file"
        os.mkdir(str(new_path))
        os.chdir(str(new_path))
    
    results =[]
    for file in pdf_files:
        try:
            file_name =os.path.basename(file).lower().replace(".pdf",".csv")
            tabula.io.convert_into(file,file_name,output_format="csv",pages="all",stream=True)
            results.append(converted_tabula_file(
            name = file,
            description= file_name,
            url = f' file:///{str(FOLDER_PATH/"converted_tabula_file"/file_name)} ',
))
            
        except Exception as e:
            print(f"No tables found in {file}: {e}")
            continue
    csv_files = glob2.glob(str(FOLDER_PATH / "converted_tabula_file" / "*.csv"))
    for file in csv_files:
       
      try:
       
         file_name = os.path.basename(file)
         df=pd.read_csv(file,header=None)
         df_cols = list(df.columns)
         df_cols.insert(0, 'StockistCode')
         df['StockistCode'] = Path(file).stem.split('_')[1]
         df = pd.DataFrame(df, columns=df_cols)    
         df.to_sql(name="csv_files",con=create_database(), if_exists='append')
      except Exception as e:
         print(f"No columns found in {file}: {e}")
         continue
    
    return results
#create a basemodel for serving Download  options.
class converted_tabula_file(BaseModel):
    name: str
    description: str | None = None
    url : AnyUrl
    tags: list[str] = []

@app.get("/downloads/")
async def downloads_list(request:Request)-> Any:
    
    return templates.TemplateResponse(request=request,
                                      name="download.html"
                                      )

#set up get route for fetching Download files
@app.get("/download_process_upload/")
async def download_list(request:Request)-> Any:
    download_process_upload()
    return templates.TemplateResponse(request=request,
                                      name="download2.html",
                                     
                                      )

@app.get("/downloads_file/")
async def downloads_list(request:Request)-> Any:
    download_files()
    return templates.TemplateResponse(request=request,
                                      name="download3.html"
                                
                                      )
  
@app.get("/upload_file/")
async def upload_list(request:Request)-> Any:
    upload_file()
    return templates.TemplateResponse(request=request,
                                      name="download4.html"
                                    
                                      )
  

@app.get("/create_database/")
async def upload_list(request:Request)-> Any:
     create_database()
     return templates.TemplateResponse(request=request,
                                      name="download5.html"
                                      
                                      )
  
#Set up Basemodel for csv_file
class csv_file(BaseModel):
    name: str
    description: str | None = None
    url : AnyUrl
    tags: list[str] = []


#set up get route for csv_file
@app.get("/csv_file/", response_model=list[csv_file])
async def csv_list(request:Request) -> Any:
    csv_files = glob2.glob(str(FOLDER_PATH/"csv_file"/"*.csv"))
    results=[]
    for csv in csv_files:
        file_name = os.path.basename(csv)
        results.append(csv_file(
            name=file_name,
            description="CSv file in the directory",
            url = f' file:///{str(FOLDER_PATH/"csv_file"/file_name)} ',
            tags=["csv","file"]
        ))
        
    return results
#set up get route for csv_file
@app.get("/csv_x_file/", response_model=list[xls_file])
async def csv_list(request:Request) -> Any:
    csv_files = glob2.glob(str(FOLDER_PATH/"csv_file"/"*.csv"))
    results=[]
    for csv in csv_files:
        file_name = os.path.basename(csv)
        results.append(csv_file(
            name=file_name,
            description="csv file in the directory",
            url = f' file:///{str(FOLDER_PATH/"csv_file"/file_name)} ',
            tags=["csv","file"]
        ))
        
    return templates.TemplateResponse(request=request,name="csv_file.html")
#set up get route for csv files
@app.get("/converted_csv_file/", response_model=list[csv_file])
async def converted_csv_list() -> Any:
    csv_files = glob2.glob(str(FOLDER_PATH/"csv_file"/"*.csv"))
    results=[]
    os.chdir(str(FOLDER_PATH))
    for csv in csv_files:
        file_name = os.path.basename(csv)
        df=pd.read_csv(csv,header=None)
        df_cols = list(df.columns)
        df_cols.insert(0, 'StockistCode')
        df['StockistCode'] = Path(csv).stem.split('_')[1]
        df = pd.DataFrame(df, columns=df_cols)    
        df.to_sql(name="csv_files",con=create_database(), if_exists='append')
        results.append(csv_file(
            name=file_name,
            description="csv file in the directory",
            url = f' file:///{str(FOLDER_PATH/"csv_file"/file_name)} ',

            tags=["csv","file"]
        ))
        
    return results
