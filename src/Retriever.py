from ast import arg
import argparse
import os
from vectorDBService import VectorDBService
from langchain.tools.retriever import create_retriever_tool


class Retriever:

    def __init__(self, topic, search_type="similarity"):

        self.vectorDBService = VectorDBService()
        self.topic = topic
        self.vectorDBService.setFolderPath(topic)
        self.search_type = search_type

    def init_vector_db(self):
        
        if not os.path.exists(self.vectorDBService.CHROMA_PATH):
            print("Topic folder is not found")
            return None
            
        db = self.vectorDBService.get_chroma()
        search_kwargs = {"k": 2}
        # retriever = db.as_retriever()
        if self.search_type == "similarity":
            vector_retriever = db.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
        elif self.search_type == "mmr":
            vector_retriever = db.as_retriever(search_type="mmr", search_kwargs=search_kwargs)
        else:
            raise ValueError(f"❌ Error: Unsupported search_type '{self.search_type}'. Use 'similarity' or 'mmr'.")

     

        return db, vector_retriever
        # retriever_tool = create_retriever_tool(
        #     retriever,
        #     "retrieve_blog_posts",
        #     f"Search and return information about {self.topic} blog posts.",
     
           

        # )
        
        # # results = db.similarity_search_with_relevance_scores(question, k=5)
        # return retriever_tool.invoke({"query": question})
    

    def retrieve_data(self, query):
        db, vector_retriever = self.init_vector_db()
        if not db:
            return None
        docs = vector_retriever.invoke(query)
        
        return [{"text": doc.page_content, "metadata": doc.metadata} for doc in docs]
       
        # results = vector_retriever.get_relevant_documents(query)
        # return results
    
    def main(self, query):
        results = self.retrieve_data(query)
        if not results:
            return None
        print(results)


        print("\n🔍 Search Results:")
        for i, item in enumerate(results, start=1):
            print(item)
            print(f"{i}. {item['text']}")
            print(f"   📌 Metadata: {item['metadata']}")
            print()

        return results


    

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Retrieve information from vector database")
    parser.add_argument("--topic", type=str, required=True, help="Topic folder name")
    parser.add_argument("--search_type", type=str, choices=["similarity", "mmr"], default="similarity", help="Search type")
    parser.add_argument("--query", type=str, required=True, help="Query string to search for")
    

    args = parser.parse_args()

    retriever =  Retriever(args.topic)
    retriever.main(args.query)


# python src/Retriever.py --topic "interview" --query "how to prepare a interview"
