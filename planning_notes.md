# Planning Notes: LangChain RAG API

## 1. System Goal

- User or role: Internal engineers and on-call responders dealing with incidents.
- Business problem: During incidents engineers need fast answers about what to do (rollbacks, status page updates, API key exposure, etc.), and generic model advice could be wrong or not match company process.
- Approved knowledge source: The reliability team's approved runbooks in `data/runbook_chunks.json`, stored in a Chroma collection.
- Endpoint route: `POST /api/ask`

## 2. Manual RAG Workflow Map

- Receive question: Flask route reads the JSON body and `validate_question_payload()` checks and strips the question.
- Retrieve context: `retrieve_context()` searches Chroma for the top k runbook chunks with distance scores.
- Build prompt: The retrieved chunks get formatted into a context block and put into the prompt with the question.
- Call model: Send the filled prompt to the local llama3.2 model through Ollama.
- Parse or format output: Turn the model message into a plain string and reject it if it's empty.
- Return sources: Return the source metadata (source_id, title, category, section, chunk_id, distance) for each chunk used, without the full text.
- Verify quality: Run pytest with fakes, then check real answers locally to make sure they match the runbooks and the sources make sense.

## 3. LangChain Component Mapping

- Prompt string maps to: `ChatPromptTemplate` with `{context}` and `{question}` placeholders.
- Chroma search logic maps to: the `Chroma` vector store from `langchain_chroma` using `similarity_search_with_score` with `OllamaEmbeddings`.
- Direct model call maps to: `ChatOllama`.
- Function-to-function workflow maps to: the runnable sequence `prompt_template | llm | StrOutputParser()`.
- Manual output cleanup maps to: `StrOutputParser` (plus stripping and the empty answer check).
- Manual testing maps to: pytest with fake vector stores and fake chains, plus the `langchain` debug metadata in the response.

## 4. Response Contract

- `answer` - the model's answer based on the runbook context (or the fallback message)
- `sources` - list of source metadata for each retrieved chunk, including distance
- `langchain` - debug metadata: chain expression, components, retrieved count, chunk IDs, top_k, context characters, fallback flag, and score type

## 5. Fallback Behavior

If retrieval returns nothing or all the chunks are blank, the service does not call the model. It returns a safe answer saying there isn't enough approved runbook context, an empty `sources` list, and `fallback: true` in the debug metadata. This keeps the model from making up incident steps when there's nothing approved to go on.

## 6. Verification Plan

- Invalid requests (missing, blank, too short, too long, non-string question) return HTTP 400 with an `error` and `message`.
- The chain gets invoked with both `context` and `question`, and the context includes the retrieved runbook metadata and text.
- When nothing is retrieved, the fallback response is returned and the chain is never called.
- Empty model output and vector store/model failures turn into a `LangChainServiceError` and the route returns HTTP 502.
- Sources only contain metadata and distance, not the full document text.
- The Flask route doesn't build prompts, search Chroma, or call the model directly.

## 7. Reflection

LangChain made it easier to organize the workflow because the prompt, model, and parser are separate pieces that get connected with `|`, and swapping the real chain for a fake one in tests was simple. Chroma and Ollama also have ready-made wrappers so I didn't have to write the embedding and search calls by hand. The harder part is that the chain hides some of what's happening, like the exact prompt that gets sent to the model, so it can be harder to debug. That's why the response includes the `langchain` debug metadata (chunk IDs, context length, fallback flag) so you can still see what the system retrieved and whether the answer was backed by sources.
