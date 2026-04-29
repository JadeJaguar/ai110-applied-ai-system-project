# Model Card: VibeFinder 2.0

## 1. Model Name

VibeFinder 2.0
![UI](assets/chat_interface.png)

---

## 2. Intended Use

This system is built as a final project for an AI engineering course. It is a conversational music recommender that takes a natural language description of what someone wants to hear and returns 5 song recommendations from a catalog of 100 songs. It is designed to show how RAG (Retrieval Augmented Generation) and an agentic workflow can be combined to build something more useful than a hardcoded rule-based system. It is not meant for real-world deployment or large-scale use.

---

## 3. How It Works

The user types what they want in plain language. The system loads the full 100-song catalog from a CSV file and formats it as a text table. That table gets passed to Gemini 2.5 Flash along with the user's message and a set of instructions. Gemini reads the catalog and picks the 5 best matching songs, writes a reason for each one, and flags it if the request has conflicting preferences. The response comes back as JSON and gets parsed and displayed in the Streamlit interface.

The conversation is multi-turn. Each message and response gets stored in memory and sent along with the next request so the AI can refine its picks based on follow-up feedback.

---

## 4. Data

The catalog has 100 songs stored in `data/songs.csv`. Each song has 10 fields: id, title, artist, genre, mood, energy, tempo bpm, valence, danceability, and acousticness. Energy and acousticness are numbers between 0.0 and 1.0. The catalog covers 24 genres including pop, lofi, rock, jazz, hip-hop, metal, edm, blues, folk, soul, reggae, punk, bossa nova, gospel, house, trap, flamenco, and more. Most genres have 3 to 5 songs. The catalog was created manually for this project by one person which means the genre and mood labels reflect one person's perspective on what those words mean.

---

## 5. Strengths

The biggest improvement over VibeFinder 1.0 is that the system understands language. The old system scored zero if you typed "relaxed" when the song was tagged "chill". This system correctly treats them as the same. The model also detects when a request does not make sense, for example asking for sad music with very high energy, and warns the user instead of just returning confusing results. The multi-turn chat means users can refine results without starting over which feels much more natural than filling out a form.

The eval harness showed genre accuracy of 94 out of 100 on the pop and lofi profiles, with all 5 recommendations matching the expected genre in both cases.

---

## 6. Limitations and Bias

The catalog was written by one person so it reflects one person's taste and labeling choices. Genres like pop and lofi have more songs than reggae or bossa nova so users who like underrepresented genres still get thinner results. The model tries to reason across related genres but it cannot recommend songs that are not in the catalog.

The system only works well in English. If you describe your preferences using slang or in another language the results will be worse. There is also no cultural awareness so the model treats all genres as just labels without understanding their history or meaning.

The model is also a black box. When it gives a reason for recommending a song, that reason is generated at the same time as the pick. It is possible the reason sounds right but does not actually reflect the song's attributes. The original VibeFinder 1.0 was fully auditable because every score came from visible math. This system is not.

The free tier of Gemini 2.5 Flash allows 20 requests per day. Running the full 6-profile evaluation harness in one session used up most of that quota which meant some profiles could not be tested.

---

## 7. Evaluation

The automated evaluation harness runs 6 test profiles and scores each one out of 100. Genre accuracy is worth 50 points, mood alignment is worth 30 points, and correct handling of conflict detection is worth 20 points.

Results vary across runs because the free-tier Gemini API has a daily request limit, profiles that hit a 503 (server overload) or 429 (rate limit) error score 0 for that run even if the system logic is correct. The table below reflects the most recent run:

| Profile | Score | Notes |
|---|---|---|
| High-Energy Pop | 94/100 | 5/5 genre hits, 4/5 mood hits |
| Chill Lofi | 94/100 | 5/5 genre hits, 4/5 mood hits |
| Deep Intense Rock | 90/100 | 4/5 genre hits, 5/5 mood hits |
| Conflicting Preferences | 20/100 | conflict correctly flagged, 0 genre and mood hits expected |
| Blues | 100/100 | 5/5 genre hits, 5/5 mood hits |
| EDM and Acoustic conflict | 50/100 | conflict correctly flagged, 3/5 genre hits |

Overall score: 74.7/100

All 6 profiles completed in the most recent run. The Conflicting Preferences profile scored 20/100 by design because the 20 points come from the conflict being correctly detected. When preferences cancel each other out there are no correct songs to return so the score for genre and mood hits is expected to be 0. The report.json file may show different scores across runs because earlier runs hit the free tier rate limit before all profiles could finish.

---

## 8. Future Work

The most useful next step would be expanding the catalog. 100 songs is a big improvement over 20 but most genres still only have 3 to 5 songs. Getting to 10 or more per genre would make the recommendations feel much more varied and surprising.

The system could also support other languages. Right now it is English only. Adding a translation step before the query gets sent to Gemini would make it accessible to more people.

A paid API tier would remove the 20 requests per day limit and make the evaluation harness able to run all 6 profiles in a single session.

---

## 9. Personal Reflection

Building VibeFinder 2.0 showed me that the AI reasoning part is often not the hardest part. The model understood music preferences well from the very first successful call. The hard part was getting that first successful call to happen. Three different error types came up before the system connected properly. A quota error with limit 0, a model not found error, and an invalid argument error for an unsupported field. None of those were about the model being wrong. They were all infrastructure problems.

The part that surprised me most was how much the catalog size affected the scores. Going from 20 songs to 100 songs changed the evaluation scores from 0 to 94 out of 100 for two profiles. The AI did not change. The data did. That showed me that in a RAG system the data you give the model matters just as much as which model you pick.

Writing the unit tests also caught a real bug before any user saw it. The parser was returning a list instead of a dict in one edge case which would have crashed the app silently. That made testing feel useful instead of just being a checkbox item.
