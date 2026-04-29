# VibeFinder 2.0 System Architecture

## Component Overview

| Component | Role |
|---|---|
| **Streamlit UI** | User-facing interface. Natural language input, recommendation display, refinement chat |
| **RAG Retriever** | Loads `songs.csv` and formats the full 100-song catalog as text context to pass to Gemini |
| **Gemini Agent** | Core reasoning engine. Interprets preferences, picks songs from the catalog, generates explanations, detects conflicts |
| **Conversation Memory** | Stores chat history so Gemini can refine recommendations across multiple turns |
| **Response Parser** | Extracts structured output (title, artist, genre, mood, reason) from Gemini's reply and handles format errors |
| **Evaluation Harness** | Runs 6 test profiles automatically, scores outputs against expected results, produces a reliability report |
| **Logger** | Logs all prompts, responses, and errors to `app.log` for observability |

---

## System Diagram

![diagram](mermaid_arc.png)

```mermaid
flowchart TD
    subgraph INPUT["User Input"]
        A["User\nNatural language request\ne.g. 'something chill and dreamy'"]
    end

    subgraph UI["Streamlit UI"]
        B["Chat Interface\nInput box and recommendation display"]
    end

    subgraph RAG["RAG Retriever"]
        C["Load songs.csv\nFormat full 100-song catalog\nas text context for Gemini"]
    end

    subgraph AGENT["Gemini Agent (gemini-2.5-flash)"]
        D["System Prompt and\nFull catalog as context\n\nReason over preferences\nPick 5 songs\nExplain each pick\nDetect conflicting inputs"]
    end

    subgraph MEMORY["Conversation Memory"]
        E["Chat history\nPrevious picks and user feedback"]
    end

    subgraph PARSER["Response Parser"]
        F["Extract structured JSON\nValidate format\nFallback on parse error"]
    end

    subgraph OUTPUT["Output"]
        G["Top 5 recommendations\nPer-song explanations\nConflict warnings if any"]
    end

    subgraph REFINEMENT["Refinement Loop"]
        H{"User satisfied?"}
        I["Append feedback\nto memory"]
    end

    subgraph EVAL["Evaluation Harness (automated, not user-triggered)"]
        J["6 test profiles"]
        K["Expected vs Actual Scorer\nGenre hit rate\nMood alignment\nConflict detection"]
        L["Reliability Report\nPass or fail per profile\nOverall score"]
    end

    subgraph LOG["Logger (cross-cutting)"]
        M["Log prompts, responses\nand errors to app.log"]
    end

    A --> B
    B --> C
    C --> D
    E --> D
    D --> F
    F --> G
    G --> H
    H -- "yes" --> OUTPUT
    H -- "no: refine" --> I
    I --> E

    J --> C
    C --> D
    D --> F
    F --> K
    K --> L

    D --> M
    K --> M
```

---

## Data Flow (Step by Step)

### Happy Path
1. User types a natural language request into the Streamlit chat box
2. **RAG Retriever** loads `songs.csv` and formats the full 100-song catalog as a text table
3. **Gemini Agent** receives the system prompt, the full catalog, and the user message and reasons over them to pick 5 songs with explanations
4. **Response Parser** extracts the structured JSON and falls back gracefully if Gemini's format is off
5. Streamlit displays recommendations with per-song explanations and any conflict warnings

### Refinement Turn
6. User says "more upbeat" or "something sadder" and this gets appended to **Conversation Memory**
7. Gemini receives the updated history and revises its picks without starting over

### Evaluation Path (automated, not triggered by user)
8. **Evaluation Harness** feeds all 6 test profiles through the full pipeline automatically
9. Output is scored against expected genre and mood outcomes
10. Results saved to a **Reliability Report** in `eval/report.json`

**Note:** `eval/report.json` reflects the most recent run of the harness. Results vary across runs because the free-tier Gemini API has a daily request limit, profiles that hit a 503 (server overload) or 429 (rate limit) error score 0 for that run even if the system logic is correct.

---

## Where Humans Are Involved

| Checkpoint | Human Role |
|---|---|
| Input | User describes preferences in their own words. No rigid form or dropdowns |
| Refinement | User judges whether results feel right and follows up to adjust |
| Conflict warnings | Gemini flags contradictory inputs and the human decides whether to continue |
| Evaluation sign-off | Developer reviews the reliability report before shipping changes |
