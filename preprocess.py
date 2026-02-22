# import the required modules
from more_itertools import batched
import deepdoctection as dd
from deepdoctection import analyzer
from ocrmypdf import ocr
import pandas as pd 
import cv2 as cv
import numpy as np
import pytesseract
import deskew
from more_itertools import batched
from dataclasses import asdict
import shutil
import os
from pydantic import BaseModel ,AnyUrl
from pathlib import Path
import img2pdf
from database import create_database
from logger.logger import logger
import time
#setup the logs 
logs =logger()
#set up Environment Variables
os.environ["USE_DD_PILLOW"] = "True"
os.environ["USE_DD_OPENCV"]= "False"

#set up the analyzer
#dd.ModelCatalog.register("deepdoctection/tatr_tab_struct_v2/pytorch_model.bin", dd.ModelProfile(
#    name="deepdoctection/tatr_tab_struct_v2/pytorch_model.bin",
#    description="Table Transformer (DETR) model trained on PubTables1M. It was introduced in the paper "
#                "Aligning benchmark datasets for table structure recognition by Smock et "
#                "al. This model is devoted to table structure recognition and assumes to receive a slightly cropped"
#                "table as input. It will predict rows, column and spanning cells. Use a padding of around 5 pixels",
#    size=[115511753],
#    tp_model=False,
#    config="deepdoctection/tatr_tab_struct_v2/config.json",
#    preprocessor_config="deepdoctection/tatr_tab_struct_v2/preprocessor_config.json",
#    hf_repo_id="deepdoctection/tatr_tab_struct_v2",
#    hf_model_name="pytorch_model.bin",
#    hf_config_file=["config.json", "preprocessor_config.json"],
#     categories={
#        "1": dd.LayoutType.TABLE,
#
#        "2": dd.LayoutType.COLUMN,
#        "3": dd.LayoutType.ROW,
#        "4": dd.CellType.COLUMN_HEADER,
#       "5": dd.CellType.PROJECTED_ROW_HEADER,
#        "6": dd.CellType.SPANNING,
#    },
#    dl_library="PT",
#    model_wrapper="HFDetrDerivedDetector",
#))

#deepdoctection/tatr_tab_struct_v2/pytorch_model.bin
#Aryn/deformable-detr-DocLayNet/model.safetensors
#microsoft/table-transformer-structure-recognition/pytorch_model.bin
#Start the Analyzer for Document Recognition
analyzer = dd.get_dd_analyzer( reset_config_file=True,config_overwrite=["PT.ITEM.WEIGHTS=deepdoctection/tatr_tab_struct_v2/pytorch_model.bin",
                                                                        "PT.LAYOUT.WEIGHTS=Aryn/deformable-detr-DocLayNet/model.safetensors",
                                                                            "PT.ITEM.FILTER=['table','spanning']",
                                                                            "PT.ITEM.PAD.TOP=115",
                                                                            "PT.ITEM.PAD.RIGHT=115",
                                                                            "PT.ITEM.PAD.BOTTOM=115",
                                                                            "PT.ITEM.PAD.LEFT=115",
                                                                            "SEGMENTATION.THRESHOLD_ROWS=0.9",
                                                                            "SEGMENTATION.THRESHOLD_COLS=0.9",
                                                                            "SEGMENTATION.REMOVE_IOU_THRESHOLD_ROWS=0.4",
                                                                            "SEGMENTATION.REMOVE_IOU_THRESHOLD_COLS=0.4",
                                                                            "WORD_MATCHING.MAX_PARENT_ONLY=True",
                                                 "USE_ROTATOR=True",
                                                 "USE_PDF_MINER=False",
                                                 "USE_OCR= True",
                                                 "USE_LAYOUT_LINK=True",
                                                 "TEXT_ORDERING.INCLUDE_RESIDUAL_TEXT_CONTAINER=False",
                                                 # Deactivating line detection. Only table content
                                                 "TEXT_ORDERING.PARAGRAPH_BREAK=0.01"
                                                 ])
#set config for Table-transformer-detection
#analyzer.pipe_component_list[0].predictor.config.threshold = 0.8  # default threshold is at 0.1

#Check if all the Model Weights have been downloaded.
asdict(dd.ModelCatalog.get_profile("cell/d2_model_1849999_cell_inf_only.pt"))
dd.ModelDownloadManager.maybe_download_weights_and_configs("cell/d2_model_1849999_cell_inf_only.pt")
asdict(dd.ModelCatalog.get_profile("microsoft/table-transformer-detection/pytorch_model.bin"))
dd.ModelDownloadManager.maybe_download_weights_and_configs("microsoft/table-transformer-detection/pytorch_model.bin")
asdict(dd.ModelCatalog.get_profile("microsoft/table-transformer-structure-recognition/pytorch_model.bin"))
dd.ModelDownloadManager.maybe_download_weights_and_configs("microsoft/table-transformer-structure-recognition/pytorch_model.bin")
dd.ModelCatalog.get_full_path_weights("microsoft/table-transformer-structure-recognition/pytorch_model.bin")
dd.ModelCatalog.get_full_path_configs("microsoft/table-transformer-structure-recognition/pytorch_model.bin")
dd.ModelCatalog.get_profile("microsoft/table-transformer-structure-recognition/pytorch_model.bin")
asdict(dd.ModelCatalog.get_profile("deepdoctection/tatr_tab_struct_v2/pytorch_model.bin"))
dd.ModelDownloadManager.maybe_download_weights_and_configs("deepdoctection/tatr_tab_struct_v2/pytorch_model.bin")
asdict(dd.ModelCatalog.get_profile("Aryn/deformable-detr-DocLayNet/model.safetensors"))
dd.ModelDownloadManager.maybe_download_weights_and_configs("Aryn/deformable-detr-DocLayNet/model.safetensors")
asdict(dd.ModelCatalog.get_profile("item/d2_model_1639999_item_inf_only.pt"))
dd.ModelDownloadManager.maybe_download_weights_and_configs("item/d2_model_1639999_item_inf_only.pt")


#set config for Table-transformer-detection
#analyzer.pipe_component_list[0].predictor.config.threshold = 0.8  # default threshold is at 0.1
# Set up Base model for Converting Pdf files 
class converted_pdf_file(BaseModel):
    name: str
    description: str | None = None
    tags: list[str] = []

#preprocess pdf files into Excel files.
def process_pdf(pdf_files):
    # set the Batch size to 50    
    batchsize = 50
    unflattened = list(batched(pdf_files,batchsize))
    results = []
    #Iterate through Each individual Batches and perform Document Recognition on individual Files.
    for batch in  unflattened:
      for file in batch: 
        try:
            # OCR the pdf to remove any skews
            #To make PDF readable in PDF/A format.
            #ocr(file,file,force_ocr=True)
            #Run the Analyzer
            df = analyzer.analyze(path=file)
            #Reset State
            df.reset_state()
            #doc = iter(df)
            #page= next(doc)
            # Iterate through all pages of the PDF and perform Table detection and Table Structure Recognition
            all_results = [dp for dp in df ]
            #if not any(doc):
            count=0
            #all Pages

            #Concat all the table recognition data into a single DataFrame
            df_table = pd.concat([pd.DataFrame(table.csv,dtype=None) for page in all_results for table in page.tables],axis=0,ignore_index=True)
            #Find the list of Columns in the DataFrame
            df_cols = list(df_table.columns)
            #Insert the StockistCode column in to the DataFrame 
            df_cols.insert(0, 'StockistCode')
            #Fill the column from filename of the individual File by splitting it.
            df_table['StockistCode'] = Path(file).stem.split('_')[1]
            #Create the Dataframe thus modified.
            df_table = pd.DataFrame(df_table, columns=df_cols)  
            #print the table   
            print(df_table)
            # df_table.loc[1,'Description'] = page.text.replace('\n','')
            # file_name = os.path.basename(file).replace(".pdf",".xlsx")
            #Parse the Excel file_name from File
            file_name = Path(file).stem + ".xlsx"
            # Save the DataFrame to a Excel File
            df_table.to_excel(file_name, index=True)
            # Save the DataFrame to the Database
            df_table.to_sql(name="pdf_files",con=create_database(), if_exists='append') 
            #Save the results to the Base Model           
            results.append(converted_pdf_file(
                    name=file_name,
                    description=file_name))
            #Save the logs
            logs.save(f'{time.ctime()} Performed PDF OCR Recognition on {file_name} Successful') 
        except Exception as e:
            print(f"No tables found in {file}: {e}")
            #Save the logs
            logs.save(f'{time.ctime()} Failed PDF OCR Recognition on {file_name} as {e}')
            continue
      print("Batch completed")

    return results

#Process pdf files that have been OCRed from image files.
def process_ocr_pdf(pdf_files):
    # set the Batch size to 50        
    batchsize = 50
    #Iterate through Each individual Batches and perform Document Recognition on individual Files.
    unflattened = list(batched(pdf_files,batchsize))
    results = []
    for batch in  unflattened:
      for file in batch: 
        try:
            # OCR the pdf to remove any skews
            #To make PDF readable in PDF/A format.
            ocr(file,file,force_ocr=True)
            #Run the Analyzer
            df = analyzer.analyze(path=file)
            #Reset State
            df.reset_state()
            #doc = iter(df)
            #page= next(doc)
            # Iterate through all pages of the PDF and perform Table detection and Table Structure Recognition
            all_results = [dp for dp in df ]
            #if not any(doc):
            count=0
            #all Pages

            #Concat all the table recognition data into a single DataFrame
            df_table = pd.concat([pd.DataFrame(table.csv,dtype=None) for page in all_results for table in page.tables],axis=0,ignore_index=True)
            #Find the list of Columns in the DataFrame
            df_cols = list(df_table.columns)
            #Insert the StockistCode column in to the DataFrame             
            df_cols.insert(0, 'StockistCode')
            #Fill the column from filename of the individual File by splitting it.
            df_table['StockistCode'] = Path(file).stem.split('_')[1]
            #Create the Dataframe thus modified.
            df_table = pd.DataFrame(df_table, columns=df_cols)   
            #Print Table 
            print(df_table)
            # df_table.loc[1,'Description'] = page.text.replace('\n','')
            # file_name = os.path.basename(file).replace(".pdf",".xlsx")
            #Parse the Excel file_name from File
            file_name = Path(file).stem + ".xlsx"
            # Save the DataFrame to a Excel File
            df_table.to_excel(file_name, index=True)
            # Save the DataFrame to the Database
            df_table.to_sql(name="pdf_files",con=create_database(), if_exists='append')
            #Save the results to the Base Model                       
            results.append(converted_pdf_file(
                    name=file_name,
                    description=file_name))
            #Save the logs
            logs.save(f'{time.ctime()} Performed PDF OCR Recognition on {file_name} Successful') 
             
        except Exception as e:
            print(f"No tables found in {file}: {e}")
            #Save the logs
            logs.save(f'{time.ctime()} Failed PDF OCR Recognition on {file_name} as {e}')

            continue
      print("Batch completed")

    return results


#set up Base model for serving Excel files.
class converted_jpeg_file(BaseModel):
    name: str
    description: str | None = None
    tags: list[str] = []


#Function to preprocess jpeg , jpg images in general
def preprocess_jpeg(jpeg_files):
    
     try:

        # initialize the deepdoctection Analyzer
    
        df = analyzer.analyze(path=jpeg_files)
        #Reset State
        df.reset_state()
                # An iterable of the Analyzer object
                # doc = iter(df)
                # Each page in the Document or the Image
                # page = next(doc)
        results = []
        # Iterate through all pages of the PDF and perform Table detection and Table Structure Recognition
        all_pages = [[dp,dp.file_name] for dp in df]
        #file_names = [dp.file_name for dp in df]
        for i in range(len(all_pages)):
            df_table = pd.concat([pd.DataFrame(table.csv) for table in all_pages[i][0].tables], axis=0)
              
            if all_pages[i][1].endswith(".jpeg"):
                all_pages[i][1] = all_pages[i][1].lower().replace(".jpeg", ".xlsx")
            elif all_pages[i][1].endswith(".jpg"):
                all_pages[i][1] = all_pages[i][1].lower().replace(".jpg", ".xlsx")
            else:
                all_pages[i][1] = all_pages[i][1].lower().replace(".png", ".xlsx")
            
            #Find the list of Columns in the DataFrame
            df_cols = list(df_table.columns)
            #Insert the StockistCode column in to the DataFrame             
            df_cols.insert(0, 'StockistCode')
            #Fill the column from filename of the individual File by splitting it.
            df_table['StockistCode'] = Path(all_pages[i][1]).stem.split('_')[1]
            # Save the DataFrame
            df_table = pd.DataFrame(df_table, columns=df_cols)

                    # df_table['Description'] = ''
                    # df_table.loc[1, 'Description'] = all_pages[i].text.replace('\n', '')
            # Save the DataFrame to a Excel File
            df_table.to_excel(all_pages[i][1])
            # Save the DataFrame to the Database
            df_table.to_sql(name="jpeg_files",con=create_database(), if_exists='append') 
            #Save the results to the Base Model                       
            results.append(converted_jpeg_file(name=all_pages[i][1], description=all_pages[i][1]))
            #Save the logs
            logs.save(f'{time.ctime()} Failed PDF OCR Recognition on {file_name} as {e}')

                                                      
     except Exception as e:
            print(f"No tables found in  {e}")
            #Save the logs
            logs.save(f'{time.ctime()} Failed PDF OCR Recognition on {file_name} as {e}')
             
            print("Batch completed")

     return results
#Function to preprocess jpeg , jpg images in general
def preprocess_jpeg1(jpeg_files,jpeg_files_path):

    
    for img in jpeg_files:
        #read the image
        image = cv.imread(img)
        #grayscale
        gray_scale = cv.cvtColor(image,cv.COLOR_BGR2GRAY)
        #otsu thresholding
        _,thres = cv.threshold(gray_scale,0,255,cv.THRESH_BINARY + cv.THRESH_OTSU)
        thres2 = thres.copy()
        #find contours
        contours,hierarchy =cv.findContours(thres2,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
        #Sort contours by area
        sorted_contours =sorted(contours,key=cv.contourArea, reverse=True)
        #perform Perspective Transform on the image
        for cnt in sorted_contours:
            perimeter = cv.arcLength(cnt,True)
            approx = cv.approxPolyDP(cnt,0.05*perimeter,True)
            if len(approx)==4:
                  inputPts =np.float32(approx)
                  outputPts =np.float32([[0,0],[0,800],[500,800],[500,0]])
                  M = cv.getPerspectiveTransform(inputPts,outputPts)
                  dst= cv.warpPerspective(image,M,(500,800))
                  cv.imwrite(img,dst)
    try:

        # initialize the deepdoctection Analyzer
    
        df = analyzer.analyze(path=jpeg_files)
        #Reset State
        df.reset_state()
                # An iterable of the Analyzer object
                # doc = iter(df)
                # Each page in the Document or the Image
                # page = next(doc)
        results = []
   
        # Iterate through all pages of the PDF and perform Table detection and Table Structure Recognition
        all_pages = [[dp,dp.file_name] for dp in df]
        #file_names = [dp.file_name for dp in df]
        for i in range(len(all_pages)):
            df_table = pd.concat([pd.DataFrame(table.csv) for table in all_pages[i][0].tables], axis=0)

            if all_pages[i][1].endswith(".jpeg"):
                all_pages[i][1] = all_pages[i][1].lower().replace(".jpeg", ".xlsx")
            elif all_pages[i][1].endswith(".jpg"):
                all_pages[i][1] = all_pages[i][1].lower().replace(".jpg", ".xlsx")
            else:
                all_pages[i][1] = all_pages[i][1].lower().replace(".png", ".xlsx")

            #Find the list of Columns in the DataFrame
            df_cols = list(df_table.columns)
            #Insert the StockistCode column in to the DataFrame   
            df_cols.insert(0, 'StockistCode')
            #Fill the column from filename of the individual File by splitting it.
            df_table['StockistCode'] = Path(all_pages[i][1]).stem.split('_')[1]
            # Save the DataFrame
            df_table = pd.DataFrame(df_table, columns=df_cols)

                    # df_table['Description'] = ''
                    # df_table.loc[1, 'Description'] = all_pages[i].text.replace('\n', '')
            # Save the DataFrame to a Excel File
            df_table.to_excel(all_pages[i][1])
            # Save the DataFrame to the Database
            df_table.to_sql(name="jpeg_files",con=create_database(), if_exists='append') 
            #Save the results to the Base Model  
            results.append(converted_jpeg_file(name=all_pages[i][1], description=all_pages[i][1]))
            #Save the logs
            logs.save(f'{time.ctime()} Failed PDF OCR Recognition on {file_name} as {e}')

    except Exception as e:
            print(f"No tables found in  {e}")
            #Save the logs
            logs.save(f'{time.ctime()} Failed PDF OCR Recognition on {file_name} as {e}')            
            print("Batch completed")

    return results
