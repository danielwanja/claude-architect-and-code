# Chapter 5. Ground Answers in the Right Data

*A model can only be as right as the evidence in front of it. Every retrieval design is a bet about where the answer lives and how people will ask for it. Lose that bet and Claude writes fluent, confident answers from the wrong evidence, and no prompt can repair that. This chapter is about placing the bet well.*

A commercial property manager with forty buildings wanted an assistant for its leasing and accounting staff. The pilot team did what the tutorials said. They exported every lease, every tenant ledger and the maintenance log into one vector database, and connected Claude to it.

The demo went well. Asked what the renewal option said in a dental clinic's lease, the assistant quoted the right clause. Then the controller asked which tenants were more than sixty days past due. The assistant named four. There were eleven. A leasing agent asked whether a tenant's March payment had cleared. The assistant said no, citing a ledger snapshot from the week before. The payment had posted that morning.

Nothing was wrong with the model. The leases were prose, and searching them by meaning worked. The ledger was a table, and similarity search cannot count. Payment status changed hourly, and an index is a photograph taken at one moment. The team had used one tool for three different kinds of data.

The fix was not a better prompt. It was sending each question to the place where its answer actually lived: the leases to a search index, the ledger to a query, and payment status to the accounting system itself.

## Ask where the answer lives before you build an index

Retrieval-augmented generation, or RAG, means fetching relevant material at question time and placing it in the prompt so Claude answers from it. It is a means, not a requirement. Before anyone sets up a vector database, ask three questions. Each one can remove the index or shrink it.

**Does the whole corpus fit in the prompt?** The context window is the amount of text Claude can consider at once, measured in tokens (word fragments). Anthropic's guidance suggests that a knowledge base of up to roughly 500 pages can simply go into the prompt. Prompt caching, which reuses an unchanged prompt prefix across calls, makes this fast and affordable. No chunking means no chunking errors.

**Is the data structured?** Rows with typed columns belong in a query engine. Search returns the handful of items most similar to the question, not every item that matches. It cannot sum, count or join. "How many" and "what total" are database questions.

**Does the data change faster than you can re-index it?** Balances, stock levels and claim status are live state. An index holds what was true when it was built. Live state should come from the system of record, at the moment of the question.

| Data shape | Example | Where the answer should come from |
| --- | --- | --- |
| Small, stable reference text | A 300-page product manual | The whole document in a cached prompt |
| Large unstructured corpus | Contracts, policy wordings, a wiki | A chunked, enriched search index |
| Structured records | Orders, claims, lab results | A read-only query tool over the database |
| Live operational state | Balance, inventory, shipment status | A live call to the owning system |
| Code and file trees | A large code repository | Agentic search with file tools |
| Mixed | A claim record plus its policy wording | Route: a tool for the record, the index for the wording |

The last row is the common case in real systems. A retail assistant asked whether a blue rain jacket in medium is in stock in Denver should call the inventory system with the product and store. A nightly feed is stale by noon. The same assistant can keep a search index for product descriptions and sizing guides, where language really is the data.

When the data is a table, give Claude a read-only query tool with fixed parameters, scoped to the signed-in user. It returns exact totals, filtered lists and joins. Open-ended generation of database queries is possible, but it needs strict limits: read-only views, row caps, timeouts and validation. For live state, calling the owning system has a second benefit. Authorization stays where it already lives.

## Treat retrieval as two pipelines that must agree

A RAG system is really two pipelines. The ingest pipeline runs offline: it gathers documents, parses them, splits them into chunks, enriches them and builds the index. The query pipeline runs live: it takes a question, searches, ranks and assembles the prompt.

The two pipelines share a contract. They must use the same parser, the same text cleanup, the same embedding model and the same metadata schema. An embedding is a list of numbers that represents a passage's meaning, so similar passages sit near each other. Most production retrieval failures are breaches of this contract, not failures of the model.

Picture confident but wrong answers that begin right after a document refresh, while the model and latency are unchanged. The cause is almost always on the ingest side. A re-index broke, a parser changed, or the documents and the queries were embedded by different models. Record on every chunk which index version and embedding model produced it, and when it was ingested. Log which chunks each answer used.

Version the index like a database schema. Build the new index beside the old one, evaluate both, and switch traffic only when the new one passes. Changing the embedding model is a full migration. Re-embed the entire corpus into a new index version, because query vectors from one model compared with document vectors from another produce quiet, collapsing recall. No error is logged. The answers just get worse.

Freshness needs mechanics too. Key each document by a stable ID and a fingerprint of its content, so changes are detected. Propagate deletions. Mark superseded versions with effective dates and filter them out, or last year's price list will keep answering this year's questions.

Finally, decide who may see what before ranking, not after. Derive the user's tenant and group membership from the authenticated session and apply them as mandatory filters in the search itself. A prompt that says "ignore other customers' documents" is a wish, because the text is already in context. Chapter 4 covers identity in depth. The rule here is short: filter before you rank.

## Cut documents along their seams, then put the lost context back

Chunking decides two things at once: what the retriever can find, and what the model can cite. Chunks that are too large blend several topics into one embedding, which blurs matching and wastes context. Chunks that are too small lose the surrounding meaning and split answers across boundaries. Chunk size, boundaries and overlap are tunable settings. Test them against your own evaluation set rather than copying numbers from a tutorial.

The best boundaries are the ones the document already has. Contracts, policies, regulations and manuals have sections, clauses and articles. Split on those. FAQ entries, tickets and product records are naturally one chunk each. Code splits on functions and classes. Tables need special care: keep them whole, or make one chunk per row with the column headers repeated.

A health plan's drug formulary shows why. A coverage table runs across two pages, and a fixed-size splitter cuts it in half. Now the question "Is this drug covered at tier 2 with prior authorization?" needs a row from one chunk and the column headers from another. Chunking one row per drug, with the headers and plan name repeated, makes every chunk self-describing.

Three habits help almost any strategy. Store each chunk's heading path, such as "Section 4 > Water damage > Exclusions," both as metadata and as a text prefix. Never separate a table header from its rows. Treat overlap as a patch for bad boundaries, not a substitute for good ones. Parsing is part of chunking too: a scanned PDF with no extractable text cannot be searched or cited.

### Contextual retrieval restores what the cut removed

Even a well-cut chunk loses meaning once it leaves its document. A chunk that says "Revenue grew 3% over the previous quarter" does not say which company or which quarter. Anthropic's Contextual Retrieval technique fixes this at ingest time.

Claude writes a short, chunk-specific note that situates each chunk within its whole document, usually a sentence or two. The note is prepended to the chunk before indexing, in both the embedding index and the keyword index. Anthropic used its smallest, fastest model tier for this step. In its tests across several kinds of documents, the results were striking:

- Contextual embeddings alone cut retrieval failures by 35%.
- Adding contextual keyword search raised the reduction to 49%.
- Adding reranking on top raised it to 67%.

Two details matter. First, generic document summaries attached to every chunk gave very limited gains. The note must be specific to the chunk. Second, the cost is paid once at ingest, not on every query. Caching the full document as a prompt prefix makes it cheap, because only the chunk changes between calls. Re-run the enrichment when a source document changes, since each note depends on the whole document.

## Match the search method to how people ask

Two families of search fail in opposite places. Semantic search compares embeddings, so it finds paraphrases and concepts, but it blurs exact identifiers into their neighbours. Lexical search matches words; a standard algorithm called BM25 rewards exact terms. It handles part numbers, error codes, clause references and names, but misses paraphrases. Hybrid search runs both and merges the results.

| How people ask | Example | Lean toward |
| --- | --- | --- |
| Exact identifiers and codes | "Error E-4021 on model X200" | Lexical matching, inside a hybrid |
| Paraphrased concepts | "Can I cancel if I move abroad?" | Semantic search |
| Concept plus identifier | "Does policy HO-3 cover a burst pipe?" | Hybrid, then reranking |
| Scoped to an attribute | "Acme's 2025 filings on supply risk" | Metadata filter, then search |
| Totals and counts | "Total claims over $10,000 last quarter" | A query tool, never search |
| Current state | "What is my balance?" | A live call to the owning system |
| Multi-step exploration | "Why does this function return null?" | Agentic search |

To merge two ranked lists, combine their positions rather than their raw scores. Rank-based fusion avoids trying to compare two scoring scales that were never meant to match.

### Retrieve wide, then rerank narrow

First-stage search is fast because it scores the question and each chunk separately. A reranker scores each question-and-chunk pair together. It is slower but more precise. The standard design retrieves a wide set of candidates cheaply, then reranks them into a short list for the model. In Anthropic's experiments, the first stage pulled 150 chunks and the reranker chose the 20 passed to Claude.

More is not always better. Anthropic found 20 chunks beat 5 or 10 in its tests, but it also warned that extra chunks can distract the model. Choose the depth by measuring answer accuracy, not just whether the right chunk was somewhere in the list.

### Rewrite follow-ups before you search

"And for dependents?" is not searchable on its own. A fast model step can rewrite follow-ups into standalone questions, pull out filters such as plan or region, and split compound questions. Embedding the whole conversation as the query mixes old topics into the search and usually makes results worse.

### Let the agent navigate when the data is a tree

Agentic search means Claude drives retrieval itself, using tools such as file listing, text search and file reads, and choosing each next step from what it found. Anthropic's guidance on building agents sums up the trade. Semantic search is usually faster. Agentic search is more accurate, easier to maintain and more transparent, because every step is a visible tool call. It also reads the current state, which suits code and other fast-changing files.

The suggested path is to start with agentic search and add a semantic index only when you need more speed. Claude Code works this way: it loads a few project instruction files up front and explores the rest on demand. The cost is latency and the risk of a poorly guided agent wasting context.

## Make every answer traceable to its source

Retrieval helps only if you can show which evidence an answer used. In regulated work, auditors will ask. In every domain, users trust answers they can check.

Claude's citations feature does this at the platform level. You pass documents or search results with citations enabled, and the response comes back with each claim linked to the exact passage that supports it. Because the platform parses the citations itself, they are guaranteed to point to real locations in the material you supplied. Asking the model to "quote its sources" in the prompt carries no such guarantee. Anthropic also reports that the feature was significantly more likely to cite the most relevant quotes than prompt-based approaches.

Design for it early. Give every chunk a stable source identifier and a human-readable title, such as a regulation section and version, so each citation resolves to the authoritative text. Note that the citations feature does not combine with strict structured outputs. If you need both fields and citations, plan the output format around that limit. And how you pass material is itself a chunking choice: plain text is split by sentence, while your own content blocks keep your boundaries.

When your own search tool finds nothing, return a plain "no results" message rather than an error. The conversation can then continue, and Claude can say it found nothing.

### Assemble the prompt so the evidence wins

The order of the prompt matters. Anthropic's long-context guidance puts long documents near the top and the question at the end. In tests with complex, multi-document inputs, that ordering improved response quality by up to 30%.

Three further habits reduce hallucination, meaning claims the evidence does not support. Ask Claude to extract word-for-word quotes before answering. Restrict it to the provided material. Give it explicit permission to say it does not know. These reduce invented answers. They do not eliminate them, which is why Chapter 6 measures groundedness directly.

## In practice

- For each question type your users ask, write down where its answer actually lives.
- Check whether your reference corpus would fit in a cached prompt before building an index.
- Move any "how many" or "what total" question to a read-only query tool.
- Stamp every chunk with its index version, embedding model and ingestion date.
- Pull ten real failed answers and check whether the right passage was retrieved at all.
- Add lexical search beside semantic search if users type codes, SKUs or clause numbers.
- Turn on platform citations wherever someone must verify a quote.

## Remember

> **Send each question to the place its answer lives, and make every answer show its evidence.**
>
> - Text goes to an index, tables to a query, live state to the owning system.
> - Cut documents on their own seams, then restore the context the cut removed.
> - Retrieve wide, rerank narrow, and filter by permission before you rank.
> - Most retrieval failures are ingest failures, not model failures.
