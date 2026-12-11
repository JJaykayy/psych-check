# Psych Check slide engine

Rebuilt 11 Dec 2026 (the original was lost with Claude's cloud workspace). Output matches the posted Psych Check #1 slides.

## Make a post
1. Write a post file like `posts/pc01.json` (num, title, task, 4 items with "you" + "found", send, next).
2. Run: `python3 engine/psychcheck.py posts/pc08.json media/pc08 --jpg`
3. You get `slide_01`–`slide_06` as PNG (and JPEG with `--jpg`, which TikTok's posting API needs).

## Rules (from the FacelessHQ vault)
- Title ≤6 words about the viewer. "You" lines ≤10 words, an experience, never a diagnosis.
- Research line ≤25 words with the number and sample size. Two sources per fact.
- Comment ask = a number. Share ask = a named person.

Fonts in `fonts/` are Lora and Poppins (SIL Open Font License, free to share).
