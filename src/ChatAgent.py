import os
import datetime
import uuid
import argparse
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain.tools import Tool
from langchain_community.tools.tavily_search import TavilySearchResults
from dotenv import load_dotenv
from fpdf import FPDF
from langgraph.graph import MessagesState
from langchain.chat_models import init_chat_model
from Retriever import Retriever
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition
from IPython.display import Image, display
from typing import Literal
from pydantic import BaseModel, Field



REWRITE_PROMPT = (
    "Look at the input and try to reason about the underlying semantic intent / meaning.\n"
    "Here is the initial question:"
    "\n ------- \n"
    "{question}"
    "\n ------- \n"
    "Formulate an improved question:"
)

GENERATE_PROMPT = (
    "You are an assistant for question-answering tasks. "
    "Use the following pieces of retrieved context to answer the question. "
    "If you don't know the answer, just say that you don't know. "
    "Use three sentences maximum and keep the answer concise.\n"
    "Question: {question} \n"
    "Context: {context}"
)

GRADE_PROMPT = (
    "You are a grader assessing relevance of a retrieved document to a user question. \n "
    "Here is the retrieved document: \n\n {context} \n\n"
    "Here is the user question: {question} \n"
    "If the document contains keyword(s) or semantic meaning related to the user question, grade it as relevant. \n"
    "Give a binary score 'yes' or 'no' score to indicate whether the document is relevant to the question."
)

class GradeDocuments(BaseModel):
    """Grade documents using a binary score for relevance check."""

    binary_score: str = Field(
        description="Relevance score: 'yes' if relevant, or 'no' if not relevant"
    )

class ChatAgent:
    def __init__(self,  topic, temperature=0):

        load_dotenv()

        self.model_type = os.getenv("MODEL_TYPE")
        self.response_model = init_chat_model(self.model_type, temperature=temperature)

        # Create a retriever instance from src/Retriever.py
        self.retriever = Retriever(topic=topic, search_type="similarity")

        self.retriever_tool = Tool(
            name="Retriever",
            description="Useful when you want to search for information in the vector database.",
            func=self.retriever.retrieve_data
        )

        self.search_tool = Tool(
            name="Search",
            func=TavilySearchResults(max_results=2).invoke,
            description="Fetch additional relevant data from the web if the retrieve tool is insufficient."
        )


    def generate_workflow(self):
        self.workflow = StateGraph(MessagesState)
        self.workflow.add_node("generate_query", self.generate_query_or_respond)
        self.workflow.add_node("Retriever", ToolNode([self.retriever_tool]))
        self.workflow.add_node("Search", ToolNode([self.search_tool]))
        self.workflow.add_node("Response", self.generate_query_or_respond)
        self.workflow.add_node("rewrite_question", self.rewrite_question)
        self.workflow.add_node("generate_answer", self.generate_answer)

        self.workflow.add_edge(START, "generate_query")

        self.workflow.add_conditional_edges(
            "generate_query",
            tools_condition,
            {
                "tools": "Retriever",
                "end": END,
            },
        )

        self.workflow.add_conditional_edges(
            "Retriever",
            # Assess agent decision
            tools_condition,
            {
                "tools": "Search",
                "end": END,
            },
        )

        # Edges taken after the `action` node is called.
        self.workflow.add_conditional_edges(
            "Retriever",
            # Assess agent decision
            self.grade_documents,
        )

        # Compile
        self.graph = self.workflow.compile()

        display(Image(self.graph.get_graph().draw_mermaid_png()))


    def run_agent(self, question):
        for chunk in self.graph.stream(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": question,
                    }
                ]
            }
        ):
            for node, update in chunk.items():
                print("Update from node", node)
                update["messages"][-1].pretty_print()
                print("\n\n")
                if node == "Response":
                    self.save_summary_to_pdf(update["messages"][-1].content)

    def replace_unicode_chars(text: str) -> str:
        """Replace problematic Unicode characters with ASCII equivalents."""
        replacements = {
            "’": "'",
            "“": '"',
            "”": '"',
            "–": "-",
            "—": "-"
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text

    def save_summary_to_pdf(self, summary: str):
        """Save the summary to a PDF file."""
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        pdf.cell(200, 10, txt="Chatbot Conversation Summary", ln=True, align="C")
        pdf.ln(10)

        summary = replace_unicode_chars(summary)

        for line in summary.split("\n"):
            pdf.multi_cell(0, 10, line)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_filename = f"chat_summary_{timestamp}.pdf"
        pdf.output(pdf_filename)
        print(f"✅ Conversation summary saved as {pdf_filename}")

    def generate_query_or_respond(self, state: MessagesState):

        print("generate_query_or_respond ", state["messages"])
  
        response = (
            self.response_model 
            .bind_tools([self.retriever_tool]).invoke(state["messages"])
        )
        print(response.content)
        return {"messages": [response]}




    

    def rewrite_question(self, state: MessagesState):
        print("rewrite_question ", state["messages"])
        """Rewrite the original user question."""
        messages = state["messages"]
        question = messages[0].content
        prompt = REWRITE_PROMPT.format(question=question)
        response = self.response_model.invoke([{"role": "user", "content": prompt}])
        return {"messages": [{"role": "user", "content": response.content}]}

    def generate_answer(self, state: MessagesState):
        print("generate_answer ", state["messages"])
        """Generate an answer."""
        question = state["messages"][0].content
        context = state["messages"][-1].content
        prompt = GENERATE_PROMPT.format(question=question, context=context)
        response = self.response_model.invoke([{"role": "user", "content": prompt}])
        return {"messages": [response]}

    def grade_documents(self,
        state: MessagesState,
    ) -> Literal["generate_answer", "rewrite_question"]:
        print("grade_documents ", state["messages"])
        """Determine whether the retrieved documents are relevant to the question."""
        question = state["messages"][0].content
        context = state["messages"][-1].content

        print(question)
        print(context)

        prompt = GRADE_PROMPT.format(question=question, context=context)
        response = ( self.response_model.with_structured_output(GradeDocuments).invoke(
            [{"role": "user", "content": prompt}]
        )
        )
        score = response.binary_score

        if score == "yes":
            return "generate_answer"
        else:

            return "rewrite_question"

       


def main():
    
 
    parser = argparse.ArgumentParser(description="AI Chatbot with Retrieval & Web Search")
    parser.add_argument("--question", type=str, help="Question to ask the chatbot")

    args = parser.parse_args()
 

    question = args.question
 
    agent = ChatAgent(topic=question)
    agent.generate_workflow()
    agent.run_agent(question)
    # response = agent.generate_query_or_respond(input)["messages"][-1]
    # print(response)
    # response.pretty_print()

    # if args.mode == "chat":
    #     response_model = init_chat_model("openai:gpt-4.1", temperature=0)
    #     # chatbot_interaction()


if __name__ == "__main__":

    main()