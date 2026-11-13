# Example 3: RAG over your own documents

> **Coming soon.** This example is being written. Follow the repository to hear when it lands.

What it will show (Kubernetes installs with apps switched on):

1. **Projects → New project**, *Kind of project*: **Knowledge search (RAG)**. Genai4E gives the
   project its own private vector database and a starter that reads, chunks and embeds documents.
2. Drop your PDFs into the repository's corpus folder and push. Genai4E builds and runs the search
   service.
3. The project shares a standard `search` tool. Add it to a chatbot project, or connect Claude
   Code, and ask questions about your documents.
4. See who searched what (numbers only for viewers), the database's size, and the cost of every
   embedding.
