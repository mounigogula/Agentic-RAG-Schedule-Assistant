import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


# Paths
BASE_DIR = Path(__file__).resolve().parent
SCHEDULE_FILE = BASE_DIR / "data" / "schedule.json"
CHROMA_DIR = BASE_DIR / "chroma_db"


def load_schedule():
    """Load schedule events from JSON."""
    with open(SCHEDULE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def create_documents():
    """Convert schedule events into LangChain documents."""
    schedule = load_schedule()

    documents = []

    for event in schedule:
        text = f"""
Title: {event.get('title', '')}
Type: {event.get('type', '')}
Date: {event.get('date', '')}
Start Time: {event.get('start', event.get('start_time', ''))}
End Time: {event.get('end', event.get('end_time', ''))}
Location: {event.get('location', '')}
Description: {event.get('description', '')}
"""

        document = Document(
            page_content=text.strip(),
            metadata={
                "id": event.get("id", ""),
                "title": event.get("title", ""),
                "type": event.get("type", ""),
                "date": event.get("date", "")
            }
        )

        documents.append(document)

    return documents


def get_vectorstore():
    """Create or load the ChromaDB vector store."""

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    vectorstore = Chroma(
        collection_name="schedule_collection",
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    return vectorstore


def initialize_vectorstore():
    """Add schedule documents to ChromaDB."""
    
    vectorstore = get_vectorstore()
    documents = create_documents()

    existing_ids = set(
        vectorstore.get()["ids"]
    )

    new_documents = []
    new_ids = []

    for document in documents:
        event_id = document.metadata["id"]

        if event_id not in existing_ids:
            new_documents.append(document)
            new_ids.append(event_id)

    if new_documents:
        vectorstore.add_documents(
            documents=new_documents,
            ids=new_ids
        )

    return vectorstore


def search_schedule(query, k=5):
    """Retrieve relevant schedule events."""

    vectorstore = initialize_vectorstore()

    results = vectorstore.similarity_search(
        query,
        k=k
    )

    return results