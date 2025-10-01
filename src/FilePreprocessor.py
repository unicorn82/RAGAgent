# install package
# %pip install -U langchain-ollama
import os
import argparse
from os import listdir
from os.path import isfile, join
import sys
from dotenv import load_dotenv
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_ollama.llms import OllamaLLM
from get_embedding_function import get_embedding_function
from vectorDBService import VectorDBService
import shutil




class FilesCategorizer:
    def __init__(self):
        load_dotenv() 
        self.populateDB = VectorDBService()
        self.filenameList = ''  # Move to instance variable
        self.data_folder = 'data'
        

        
        
        

    def clear_database(self, folder):
        self.populateDB.clear_database(folder)

    def indexDataByFolder(self, directory):
        self.populateDB.setFolderPath(directory)
        files = listdir(self.data_folder + "/" + directory)
        
        
        for f in files:
            if isfile(join(self.data_folder + "/" + directory, f)):
                self.indexDataByFileName(join(self.data_folder + "/" + directory, f))
            else:
                self.indexDataByFolder(join(self.data_folder + "/" + directory, f))

    def indexDataByPdf(self, fileName):
        if fileName.endswith('.pdf'):
            self.populateDB.pdf_content_into_documents(fileName)
    
    def indexDataByHtml(self, fileName):
        if fileName.endswith('.html'):
            self.populateDB.html_content_into_documents(fileName)
    def indexDataByTxt(self, fileName):
        if fileName.endswith('.txt'):
            self.populateDB.txt_content_into_documents(fileName)    

    def indexDataByMd(self, fileName):  
        if fileName.endswith('.md'):
            self.populateDB.md_content_into_documents(fileName) 

    def indexDataByFileName(self, fileName):
        print(fileName)
        if fileName.endswith('.pdf'):
            self.indexDataByPdf(fileName)
        elif fileName.endswith('.html'):
            self.indexDataByHtml(fileName)
        elif fileName.endswith('.txt'):
            self.indexDataByTxt(fileName)
        elif fileName.endswith('.md'):
            self.indexDataByMd(fileName)
        else:
            print("Unknown file type: " + fileName)



if __name__ == '__main__':

    
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Reset the database.")
    parser.add_argument('--index', action="store_true", help="Index the data.")
    parser.add_argument('--categorize', action="store_true", help="Categorize the data.")
    parser.add_argument('--filter', type=str, default="", help="keyword to categorize.")
    parser.add_argument('--folder', type=str, default="", help="Folder to preprocess.")
    args = parser.parse_args()
    helper = FilesCategorizer()


    if args.reset:
        print("✨ Clearing Database")
        if args.folder != "":
            helper.clear_database(args.folder)
        else:
            print("Please specify a folder to reset.")
            exit(1)
    if args.index:
        print("✨ Indexing Data")
        if args.folder == "":
            print("Please specify a folder to index.")
            exit(1)
        helper.indexDataByFolder(args.folder)
    if args.categorize:
        print("✨ Categorizing Data") 
        if args.folder == "":
            print("Please input --folder to specify a folder to categorize")
            exit(1)
        if args.filter == "":
            print("Please input --filter to specify a filter to categorize")
            exit(1)
        helper.categorizeByFileName(args.folder, args.filter)

    
    # print(onlyfiles)
    
    