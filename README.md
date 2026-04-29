# VibeFinder 2.0 - AI Music Recommendation Agent

VibeFinder 2.0 is a conversational music recommender powered by Gemini AI. You just describe what you want to hear in plain language and it gives you song picks with explanations. You can also follow up to refine the results.

![UI](assets/chat_interface.png)

---

## Original Project

This project is an upgrade of **VibeFinder 1.0** which I built in Modules 1 to 3 of this course. The original version used a scoring algorithm to match songs from a 20-song CSV catalog to a user profile based on genre, mood, energy level, and acoustic preference. It worked by giving points to each song based on how well it matched what the user wanted. The problem was it only did exact string matching so it could not understand natural language and it had a very small catalog.

---

## What VibeFinder 2.0 Does

VibeFinder 2.0 replaces the old scoring system with a Gemini AI agent that reads the full song catalog and reasons over it using natural language. You type something like "something chill for studying" or "high energy music for a workout" and the agent picks the best songs, explains why each one fits, and flags it if your request does not make sense like asking for sad music with very high energy. The chat is multi-turn so you can say things like "make it more acoustic" and it will update the picks based on what you said before.

The old system treated "chill" and "relaxed" as completely different words because it did exact string matching. The new system understands they mean the same thing.

---

## Architecture Overview

The system has five main components:

| Component | File | Role |
|---|---|---|
| RAG Retriever | `src/retriever.py` | Loads `songs.csv` and formats the full catalog as context that gets passed to the AI on every request |
| Gemini Agent | `src/agent.py` | Sends the catalog context and user message to Gemini 2.5 Flash and returns a structured response |
| Response Parser | `src/parser.py` | Pulls the JSON recommendations out of Gemini's reply and handles cases where the format is off |
| Conversation Memory | `src/memory.py` | Keeps track of the chat history so the agent can refine picks across multiple turns |
| Logger | `src/logger.py` | Logs all prompts, responses, and errors to `app.log` |


![mermaid_archi](image.png)

---

## Setup Instructions

**1. Clone the repository and go to the project folder**

```bash
git clone <your-repo-url>
cd ai110-applied-ai-system-project
```

**2. Create and activate a virtual environment (recommended)**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Mac or Linux
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Add your Gemini API key**

Copy the example env file:

```bash
copy .env.example .env
```

Open `.env` and replace the placeholder with your key:

```
GEMINI_API_KEY=your_api_key_here
```

You can get a free key at [aistudio.google.com](https://aistudio.google.com). The free tier gives you 20 requests per day on `gemini-2.5-flash`.

**5. Run the app**

```bash
streamlit run src/app.py
```

**6. Run the evaluation harness (optional)**

```bash
python -m eval.harness
```

Results get saved to `eval/report.json`.

---

## Sample Interactions

### 1. Chill Studying Session

**User:** something chill and acoustic for studying, low energy

**VibeFinder:**
> 1. **Library Rain** by Paper Lanterns - lofi - chill
> Perfect for calm acoustic studying. Very low energy (0.35) and high acousticness (0.86).
>
> 2. **Whisper Mode** by Paper Lanterns - lofi - chill
> A very quiet lofi track made for focus. Minimal and acoustic throughout.
>
> 3. **Focus Flow** by LoRoom - lofi - focused
> Made for concentration. Low energy lofi with a clear acoustic feel.
>
> 4. **Dreamwave** by LoRoom - lofi - dreamy
> Gentle dreamy lofi that stays in the background without being distracting.
>
> 5. **Spacewalk Thoughts** by Orbit Bloom - ambient - chill
> Very low energy ambient track with high acousticness. Good for quiet work.

---

### 2. High Energy Workout

**User:** I need something super high energy for a workout, hype me up

**VibeFinder:**
> 1. **Gym Hero** by Max Pulse - pop - intense
> Energy at 0.93 with a driving electronic beat. Made for pushing through hard sets.
>
> 2. **Peak Hour** by Static Drop - edm - euphoric
> EDM at 0.95 energy with maximum danceability. Good for sprints or cardio.
>
> 3. **Crown Moves** by DJ Apex - hip-hop - hyped
> High energy hip-hop at 0.88 with strong danceability.
>
> 4. **Iron Circuit** by Fault Line - metal - angry
> Extreme energy at 0.97. For when you need something aggressive to push harder.
>
> 5. **Ultraviolet** by Pulse Wave - pop - euphoric
> Euphoric pop at 0.85 energy. Uplifting and fast but lighter than metal.

---

### 3. Conflict Detection and Refinement

**User:** I want sad, melancholic music but with very high energy, above 0.90

**VibeFinder:**
> Warning: The catalog does not have songs that are both sad or melancholic and above 0.90 energy. Sad moods tend to go with lower energy in this collection. Showing the closest options available.
>
> 1. **Iron Circuit** by Fault Line - metal - angry
> Highest energy available at 0.97. The mood is angry not sad but the intensity is there.
> ...

**User:** ok forget the energy, just give me sad and melancholic

**VibeFinder:**
> 1. **Empty Bottle Blues** by Ray Morrow - blues - sad
> A slow acoustic blues track. The most directly sad song in the catalog.
>
> 2. **Hollow Sunday** by Vera Lane - soul - melancholic
> Deep melancholic soul with low energy and a reflective feel.
> ...

---

## Design Decisions

**Why RAG instead of keeping the scoring formula?**
The old scoring system needed exact string matches. "Chill" scored zero against "relaxed" even though they mean basically the same thing. With RAG the full catalog gets passed to Gemini as context and the model can reason about what words mean. A song tagged "melancholic" now shows up when someone asks for something sad.

**Why embed the system prompt in the message instead of using the system_instruction field?**
The `system_instruction` field is not supported consistently across all Gemini model versions and API tiers. Putting the system prompt directly into the message content is more reliable and it is how the working reference project I compared against was set up.

**Why keep songs.csv as the retrieval source?**
It is the simplest option for this scope. The full 100-song catalog fits easily in one Gemini context window so there is no need for vector search or chunking. Every request gets the full catalog with nothing left out.

**Why Streamlit instead of Flask or FastAPI?**
Streamlit gives you a chat interface, session state, and hot-reloading without having to build a frontend from scratch. For a single-user demo it was the fastest way to get something that looks good and actually works.

**Trade-off with the free tier rate limits**
The free tier allows 20 requests per day on `gemini-2.5-flash`. That is enough for personal use and demos but would need a paid plan for anything bigger. The eval harness has delays and retry logic built in to handle this.

---

## Testing Summary

### Unit Tests

18 automated unit tests cover the three core offline components. No API key needed to run them.

```bash
pytest tests/test_components.py -v
```

| Area | Tests | What is verified |
|---|---|---|
| Retriever | 6 | Catalog loads 100 songs, all fields are present, energy and acousticness values are between 0.0 and 1.0 |
| Parser | 6 | Handles clean JSON, markdown wrapped JSON, JSON inside regular text, conflict warnings, and garbage input. Always returns a dict |
| Memory | 6 | Turn order is preserved, get_history returns a copy not a reference, clear resets everything |

Writing these tests caught a real bug. The parser was returning a Python list instead of a dict when Gemini responded with `[]` instead of `{}`. That would have crashed the app silently. The test caught it before any user ran into it.

### AI Evaluation Harness

```bash
python -m eval.harness
```

The evaluation harness runs 6 test profiles automatically and scores each one on genre accuracy, mood alignment, and conflict detection.

| Profile | Score | Notes |
|---|---|---|
| High-Energy Pop | **94/100** | 5/5 genre hits, 4/5 mood hits |
| Chill Lofi | **94/100** | 5/5 genre hits, 4/5 mood hits |
| Deep Intense Rock | **90/100** | 4/5 genre hits, 5/5 mood hits |
| Conflicting Preferences | **20/100** | conflict correctly flagged, 0/5 genre and mood hits expected |
| Blues | **100/100** | 5/5 genre hits, 5/5 mood hits |
| EDM + Acoustic conflict | **50/100** | conflict correctly flagged, 3/5 genre hits |

Overall score: **74.7/100**

All 6 profiles completed in the most recent run. The retry logic and delays between profiles handled the occasional 503 server overload without failing the whole batch.

The Conflicting Preferences profile scored 20/100 by design. The 20 points come from the conflict being correctly flagged. The genre and mood hits are 0 because when two preferences cancel each other out there is no correct song to return, so the system shows the closest available options instead.

The report.json file may show different numbers than the table above because the harness has been run multiple times and some earlier runs hit the free tier rate limit before all profiles could finish.

**What worked:** The AI handles language way better than the old scoring system did. It correctly treats "chill" and "focused" as compatible, finds related genres when the exact one has few matches, and flags contradictions without being told to.

**What did not work:** Some runs still hit the 503 server overload error on the last profile. The retry logic catches most of these but it is not 100 percent reliable on the free tier.

**What I learned:** AI systems can fail at the infrastructure level just as much as the logic level. The model reasoning was correct the whole time. The problems were rate limits, API version mismatches, and a deprecated SDK. Having logging and retry logic made those problems diagnosable instead of just mysterious crashes.

---

## Reflection and Ethics

### What are the limitations or biases in your system?

VibeFinder 2.0 has biases that come from the catalog. The 100 songs were created by one person so the data reflects one person's idea of what genres and moods are. Genres like pop, lofi, and rock have more songs than reggae or bossa nova so users asking for those get thinner results. The model tries to reason across related genres to compensate but it cannot create songs that are not in the catalog.

There is also a language bias. The system works well when you describe things in English with standard genre and mood words. If you use slang or describe things in another language the results will be worse. The system also has no real cultural awareness. It treats "bossa nova" and "samba" as just genre labels without understanding what they actually mean culturally or how different they are from each other.

The model is also a black box. When it recommends a song and explains why, the explanation is generated at the same time as the recommendation. It is not actually derived from checking the song attributes. So the model could technically give a reason that sounds right but does not actually match the song data.

### Could your AI be misused and how would you prevent that?

For a music recommender the risk is pretty low. The worst that happens is someone gets bad song recommendations. But the architecture itself (an LLM reading from a knowledge base) could be a problem if the catalog file was swapped out for something sensitive like personal data or private documents. The same pipeline that retrieves songs could retrieve private information and pass it to the model without the user knowing.

The guardrails I have in place are that the catalog is read-only and only points at `data/songs.csv`, the system prompt tells the model to only recommend songs from the catalog and not make things up, and all API calls get logged. If this were a real production app I would also add input sanitization to block prompt injection (where a user tries to override the system prompt through the chat), add per-user rate limiting, and keep a proper audit log of who asked what.

### What surprised you while testing your AI's reliability?

The biggest surprise was that the infrastructure kept failing before the AI logic ever got a chance to run. Before the first successful API call the system hit three different error types. A 429 quota error with limit 0, a 404 model not found, and a 400 invalid argument for an unsupported field. None of those were about the model reasoning badly. They were all about API version differences, a deprecated SDK, and quota configuration. I expected the hard part to be getting the AI to give good answers. The hard part was actually just connecting to it.

The second surprise was how much the catalog size affected the scores. Going from 20 songs to 100 songs changed the High-Energy Pop and Chill Lofi eval scores from 0 to 94/100. The AI did not change at all. The data did. That showed me that in a RAG system the quality and coverage of your data matters just as much as the model you pick.

The third surprise came from the unit tests. One test I wrote called `test_parser_never_raises` found a real bug where the parser returned a Python list instead of a dict when Gemini sent back `[]`. That would have crashed the app for the user with no helpful error message. Writing the test caught it before anyone saw it.

### AI Collaboration

I built this project with Claude from Anthropic as a coding and architecture assistant.

**One instance where the AI gave a helpful suggestion:**
At the start when I asked how to turn VibeFinder 1.0 into a final project, Claude pointed out that the core problem with the original system was exact string matching and that passing the catalog as context to an LLM would fix that in a more fundamental way than any amount of patching the scoring formula. That suggestion shaped the whole architecture and turned out to be right.

**One instance where the AI's suggestion was wrong:**
When the API errors started appearing Claude suggested switching to the older `google-generativeai` SDK and trying `gemini-1.5-flash`. Both of those failed. The older SDK printed a warning saying it was no longer supported and `gemini-1.5-flash` returned a 404 because it was not available for my API key.
