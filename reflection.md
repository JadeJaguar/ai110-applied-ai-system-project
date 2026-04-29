# Reflection: VibeFinder 2.0

---

## From VibeFinder 1.0 to 2.0

VibeFinder 1.0 used a scoring formula. Every song got points based on how well it matched a structured user profile with fields for genre, mood, energy level, and acoustic preference. Genre matched exactly or it did not. Mood matched exactly or it did not. The system was transparent and easy to audit but it could not understand language. If you typed "relaxed" and the song was tagged "chill" it scored zero even though those mean basically the same thing.

VibeFinder 2.0 replaces that formula with a Gemini AI agent that reads the full catalog and reasons over it using natural language. The scoring logic is gone. Instead the AI decides which songs fit based on what you describe and it explains its choices in plain language. This fixed the biggest weakness of 1.0 and introduced new ones.

---

## What Changed and What Got Better

The most obvious improvement is semantic understanding. In testing the system correctly treated "chill" and "relaxed" as the same, matched "dreamy" to ambient and lofi songs, and understood that "something for a workout" meant high energy and high danceability even without the user specifying those fields. That was not possible in the old system at all.

Conflict detection also works well. When a user asked for sad melancholic music with very high energy the system flagged it and explained that those preferences do not go together in the catalog. The old system would have just returned confusing results with no warning.

The multi-turn refinement is the other big addition. In 1.0 every query started fresh. In 2.0 you can say "make it more acoustic" and the system adjusts based on what it already recommended. That makes the experience feel much more like a real conversation.

---

## What Was Harder Than Expected

Getting the API to connect took longer than expected. Before the first successful call the system hit three separate error types. A 429 quota error where the limit was set to 0, a 404 model not found error, and a 400 invalid argument error for a field called system_instruction that was not supported on the model version being used.

None of those errors were about the AI reasoning badly. They were all infrastructure problems. The fix came from comparing the broken code to a working project and noticing that the working version embedded the system prompt directly in the message content instead of using a separate system instruction field. That one change fixed everything.

The free tier rate limit was also a real constraint during evaluation. The Gemini 2.5 Flash free tier allows 20 requests per day. Between testing the app manually and running the evaluation harness twice, the daily quota ran out before all 6 profiles could complete. The harness has retry logic and delays built in now but it still means you have to be careful about how many requests you use during testing.

---

## Evaluation Results

The automated harness runs 6 test profiles and scores each one out of 100. The most recent full run completed all 6 profiles and got an overall score of 74.7 out of 100.

High-Energy Pop scored 94 out of 100 with 5 out of 5 genre hits and 4 out of 5 mood hits. Chill Lofi scored 94 out of 100 with the same breakdown. Deep Intense Rock scored 90 out of 100 with 4 out of 5 genre hits and 5 out of 5 mood hits. Blues scored 100 out of 100 with perfect genre and mood hits across all 5 picks. The Conflicting Preferences profile scored 20 out of 100 which is the maximum possible for that profile because the only points available are for correctly detecting the conflict, and it did. The EDM plus Acoustic conflict profile scored 50 out of 100 with the conflict correctly flagged and 3 out of 5 genre hits.

Earlier runs scored lower because they hit the free tier API rate limit or a 503 server overload error before all 6 profiles could finish. The retry logic in the harness handles most of these but not every run completes cleanly.

---

## What the Catalog Size Taught Me

One of the clearest lessons came from expanding the catalog. The original system had 20 songs. After adding 80 more songs the High-Energy Pop and Chill Lofi eval scores went from failing with empty results to 94 out of 100. The AI model did not change at all. The data did.

This showed something important about RAG systems. If the catalog does not have good coverage of the genres and moods users ask about then even a smart model will give thin results. The model is only as good as what you give it to work with.

---

## Final Thoughts

The biggest thing this project changed about how I think about AI systems is that the model is rarely the bottleneck. In every problem that came up during this project the AI reasoning was fine. The issues were API version mismatches, deprecated SDKs, rate limits, and a JSON parsing edge case. Those are regular software engineering problems. Building this made it clear that working with AI does not replace software engineering skills.
