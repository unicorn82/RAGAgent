import argparse
import os
import shutil
from typing import List

from langchain_community.document_loaders import BSHTMLLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter, CharacterTextSplitter
from langchain.schema.document import Document
from pydantic.v1.fields import Undefined
from get_embedding_function import get_embedding_function
from langchain_chroma import Chroma
from PyPDF2 import PdfReader
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from dotenv import load_dotenv




class VectorDBService:

    def __init__(self):
        load_dotenv() 
        self.FOLDER_PATH = "chroma_data"
        self.model_type = os.getenv('EMBEDDING_MODEL_TYPE')
        

    def setFolderPath(self, folder_path):
     
        self.CHROMA_PATH = self.FOLDER_PATH +"/"+ folder_path
        


    def html_content_into_documents(self, FILE_NAME):
        loader = BSHTMLLoader(FILE_NAME)
        documents = loader.load()
        docs = self.split_documents(documents)
        self.add_to_chroma(docs)
        return docs
 
    def pdf_content_into_documents(self, FILE_NAME):
        
        loader = PyPDFLoader(FILE_NAME)
        documents = loader.load_and_split()
        docs = self.split_documents(documents)
        self.add_to_chroma(docs)
        return docs

    def txt_content_into_documents(self, FILE_NAME):
        with open(FILE_NAME, 'r', encoding='utf-8') as file:
            text = file.read()
        document = Document(page_content=text)
        docs = self.split_documents([document])
        self.add_to_chroma(docs)
        return docs

    def md_content_into_documents(self, FILE_NAME):
        loader = UnstructuredMarkdownLoader(FILE_NAME)
        documents = loader.load()
        
        docs = self.split_documents(documents)
        self.add_to_chroma(docs)
        return docs

   


    def split_documents(self, documents: list[Document]):
        # text_splitter = RecursiveCharacterTextSplitter(
        #     chunk_size=800,
        #     chunk_overlap=80,
        #     length_function=len,
        #     is_separator_regex=False,
        # )
        text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
            chunk_size=800,
            chunk_overlap=80

        )
        return text_splitter.split_documents(documents)

    def get_chroma(self):
        
        db = Chroma(
            persist_directory=self.CHROMA_PATH, embedding_function=get_embedding_function(self.model_type)
        )
        return db



    def add_to_chroma(self, chunks: list[Document]):
        # Load the existing database.
        db = self.get_chroma()

        # Calculate Page IDs.
        chunks_with_ids = self.calculate_chunk_ids(chunks)

        # Add or Update the documents.
        existing_items = db.get(include=[])  # IDs are always included by default
        existing_ids = set(existing_items["ids"])
        print(f"Number of existing documents in DB: {len(existing_ids)}")

        # Only add documents that don't exist in the DB.
        new_chunks = []
        for chunk in chunks_with_ids:
            if chunk.metadata["id"] not in existing_ids:
                new_chunks.append(chunk)

        if len(new_chunks):
            print(f"👉 Adding new documents: {len(new_chunks)}")
            new_chunk_ids = [chunk.metadata["id"] for chunk in new_chunks]
            db.add_documents(new_chunks, ids=new_chunk_ids)

        else:
            print("✅ No new documents to add")




    def calculate_chunk_ids(self, chunks):

        # This will create IDs like "data/monopoly.pdf:6:2"
        # Page Source : Page Number : Chunk Index

        last_page_id = None
        current_chunk_index = 0

        for chunk in chunks:
            source = chunk.metadata.get("source")
            page = chunk.metadata.get("page")
            current_page_id = f"{source}:{page}"

            print("find chuck "+current_page_id)



            # If the page ID is the same as the last one, increment the index.
            if current_page_id == last_page_id:
                current_chunk_index += 1
            else:
                current_chunk_index = 0

            # Calculate the chunk ID.
            chunk_id = f"{current_page_id}:{current_chunk_index}"
            last_page_id = current_page_id

            # Add it to the page meta-data.
            chunk.metadata["id"] = chunk_id

        return chunks


    def clear_database(self, folder):
        self.CHROMA_PATH = self.FOLDER_PATH +"/"+ folder
        if os.path.exists(self.CHROMA_PATH):
            shutil.rmtree(self.CHROMA_PATH)

    
   


if __name__ == "__main__":
    dirPath = 'data/PDF/2025_slsl_all_450_words_only_3401498895 (1).pdf'
    service = PopulateDB()
    parser = argparse.ArgumentParser()

    parser.add_argument("--reset", action="store_true", help="Reset the database.")
    parser.add_argument('--filename')
    parser.add_argument('--type')
    parser.add_argument('--parse', action="store_true", )
    args = parser.parse_args()

    print(args.filename)
    if args.reset:
        print("✨ Clearing Database")
        service.clear_database()
    # service.main()
    if args.type == 'PDF':
        print('index folder ' + args.filename)
        service.load_document(args.filename)
    elif args.type == 'HTML':
        print('index folder '+args.filename)
        service.load_folder(args.filename, args.type)
    