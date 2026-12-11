# Psych Check (@didyouknow7623)

Slide engine and post images for the Psych Check TikTok account.

- `engine/psychcheck.py`: makes a 6-slide Psych Check post (1080×1920) from a JSON file. See `engine/README.md`.
- `posts/`: one JSON file per post (the copy and facts).
- `media/`: the JPEG slides Metricool posts from. This repo is public because Metricool needs a public link to each image.

Run: `python3 engine/psychcheck.py posts/pc08.json media/pc08 --jpg`
