# Example 3: RAG over your own documents

Turn a folder of PDFs, Word files and Markdown into a **knowledge project**: Genai4E gives it a
private vector database, runs its search service, and shares it as a standard `search` tool that
chatbots, agents and Claude Code can use. Then ask questions and get answers with sources.

What you'll see:
- a knowledge project with its own database that no other project can open;
- your documents indexed from Git or uploaded from your machine;
- `search` tried in the Portal, then used by a small script that answers with sources;
- every search and every model call recorded and costed under its project.

> **Runs on Kubernetes installs with apps switched on** ([quickstart](../../quickstart/kubernetes/)).
> The laptop trial doesn't run apps.

## Before you start

- An admin has switched on a **search & embeddings model** (for example `text-embedding-3-small`)
  and a chat model. A knowledge project can't be created without an embeddings model.
- Python 3.10 or later, and Git.

## 1. Create the knowledge project

1. **Projects → New project.** Under *Kind of project*, pick **Knowledge search (RAG)**.
2. Pick the embeddings model, and name it, for example *Company docs* (short name `company-docs`).
3. Leave **Deploy the starter knowledge base now** ticked. Genai4E creates the project's Git
   repository with a working search service, its private database, and runs it.

The project's **Knowledge** page shows the endpoint, the database's size and the deployments. Wait
until the first deployment says **Running** (a few minutes the first time).

## 2. Add your documents

Pick one way:

**A. Commit them** (best for a small, stable set). Get a Git token under **Profile menu → API keys &
Git → Git access → Create token** (it's yours, like your keys), then:

```bash
git clone <the Clone command from the project page> company-docs
cd company-docs
cp /path/to/genai4e/examples/03-rag/sample-docs/*.md corpus/     # or your own PDFs, .docx, .md
git add corpus
git commit -m "Add policies"
git push
```

Every deployment indexes `corpus/`: new and changed files are added, deleted files are forgotten.

**B. Upload them** (best for many files, or files that change often). From the project's repository:

```bash
pip install -r requirements.txt
GENAI4E_KEY=gk_... python scripts/upload.py ./my-documents --url https://<your-host>/apps/company-docs/mcp
```

Supported: `.pdf`, `.docx`, `.md`, `.txt`, `.html`, up to 15 MB each. Unchanged files are skipped.

## 3. Try it in the Portal

On the **Knowledge** page, search for *"How many leave days carry over?"*. You get the best
passages, each with its score and source document.

## 4. Ask questions from code

`ask_docs.py` in this folder does retrieval-augmented generation in about 60 lines: it calls the
project's `search` tool through Genai4E, then asks a chat model to answer from those passages only,
with numbered sources.

```bash
cd examples/03-rag
pip install -r requirements.txt
export GENAI4E_URL=https://ai.example.com
export GENAI4E_KEY=gk_...                                       # Profile menu -> API keys & Git
export GENAI4E_SEARCH_URL=$GENAI4E_URL/apps/company-docs/mcp    # from the Knowledge page
export GENAI4E_PROJECT=support-bot                              # a project with a chat model
export GENAI4E_MODEL=gpt-4o-mini
python ask_docs.py "How many days of leave carry over, and when do they lapse?"
```

On Windows PowerShell, set the same variables with `$env:`:

```powershell
$env:GENAI4E_URL="https://ai.example.com"
$env:GENAI4E_KEY="gk_..."
$env:GENAI4E_SEARCH_URL="$env:GENAI4E_URL/apps/company-docs/mcp"
$env:GENAI4E_PROJECT="support-bot"
$env:GENAI4E_MODEL="gpt-4o-mini"
python ask_docs.py "How many days of leave carry over, and when do they lapse?"
```

With the sample documents, the answer looks something like this:

```
Up to 10 unused days carry over to the next year; days beyond that lapse on 31 March [1].

Sources:
[1] Leave policy (score 0.83)
```

Your key works for both projects as long as you're an owner or developer of each: keys belong to
people, and what a key may do follows your roles.

## 5. Share it with other teams

The project's owner can **publish it to the catalog**. Once an admin approves, any project can add
*Company docs* on its **Tools** tab like any other MCP server, and call `search` with its own key.

- Only the read-only tools (`search`, `get_document`, `list_documents`) are on for other teams.
  The tools that change the knowledge (`ingest`, `delete_document`, `reset_knowledge`) stay with the
  project's own people.
- The project's page shows calls by calling project, so you know who depends on your documents.
- Agents and Claude Code use it the same way: see [example 2](../02-mcp-server/#path-a-run-it-yourself-register-it-in-the-catalog), steps 6 and 7.

## Make it yours

The search service is ordinary Python in the project's repository, so change what you need:

| Want to | Change |
|---|---|
| Different chunk sizes | `rag/chunking.py` |
| Another file type | `rag/readers.py` |
| Metadata to filter on (team, country) | `rag/ingest.py`, then `search(filters={"team": "hr"})` |
| A bigger service for large document sets | `size: M` in `genai4e.yaml` |

Changing the embeddings model means indexing everything again: vectors from different models don't
mix. Run `reset_knowledge`, then upload again.

## Troubleshooting

| Problem | Fix |
|---|---|
| *Knowledge search (RAG)* isn't offered | Apps are off on this install, or no embeddings model is switched on. Ask your admin. |
| The deployment failed | Open it on the Knowledge page: it shows the test or build output. A failed rollout is rolled back. |
| `search` finds nothing | The documents aren't indexed yet: check the deployment finished, or the upload script's output. |
| `401` from `ask_docs.py` | Your key is wrong, or you're not an owner or developer of the knowledge project. |
| The database is getting full | The Knowledge page shows its size against the soft limit. Remove old documents or ask your admin. |
