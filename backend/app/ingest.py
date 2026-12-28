from app.services.vector_store import KnowledgeStore

def main():
    store = KnowledgeStore()
    print(f"Indexed {len(store.documents)} unique chunks from six sample PDFs.")
if __name__ == "__main__":
    main()

