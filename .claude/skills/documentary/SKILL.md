---
name: documentary
description: Turn a PDF, a photo of a study sheet, or a topic into a finished Arabic documentary MP4 (narration, archive footage, music, SFX, subtitles). Use when the user uploads a source and asks for a documentary or educational video, or types /documentary.
---
# Source → documentary video

Work in `video-pipeline/`. Finished example to copy from: `projects/balfour-181/`.
If `.venv/` is missing, run `bash setup.sh` first. `PY=.venv/bin/python`.

1. **Read the source.** `$PY extract.py FILE projects/NAME`. Read all of `source/text.txt`; for pages without text (scans, photos) read the `page_NN` images. List every fact, name, date and term. For a topic without a file, collect facts from sources you can cite.
2. **Write the script** as `projects/NAME/make_project.py` → `project.json` (format below). One connected story in easy Fusha, short sentences, 80-90 narrated words per minute of film including pauses. Finish with a recap scene. Do not leave out an essential fact; do not add facts that are not in the source. Tick each fact off against the script.
3. **Choose pictures** in `projects/NAME/sources.json` (`clips`: url, start, seconds, crop `[top, height]`, caption; `photos`: url, box, caption; `captions` for generated images). `get_assets.py projects/NAME` downloads and cuts them.
   - Use real archive footage with a stated origin, e.g. US National Archives (catalog.archives.gov). Look at the frames before using a shot and check the rights note.
   - Captions give the real place and year of the footage, even when it differs from the narrated year. Never label a person or place that the archive does not identify.
   - Re-created documents and maps are drawn in `make_graphics.py` (`doc_*`, `map_*`) and captioned as re-creations / approximate.
4. **Check** before rendering: `$PY build.py projects/NAME --frames 5,60,120` and look at `work/check/`.
   A missing picture stops the build and is named; `--draft` uses blurred placeholders instead.
5. **Render** in the background: `$PY build.py projects/NAME` (a 7-minute film takes several minutes).
6. **Verify** `output/documentary.mp4`: length, 1920x1080, sound, sampled frames, subtitles; then send it to the user with the SRT.

## project.json
`{title, voice, rate, scenes:[{id, title, lines:[…]}]}`. Each line:
| key | meaning |
|---|---|
| `say` | narration, with harakat where pronunciation is unclear and years written as words |
| `sub` | subtitle text when it should differ (years in digits) |
| `visual` | list of asset names; the line's time is split between them |
| `card` | `{kind: title/year/name/term/quote/list, text, sub, items}` |
| `pause` | seconds of silence after the line (the music rises there) |
| `sfx` | `boom`, `whoosh` or `paper` |

Voices: `ar-SA-HamedNeural` (default), `ar-AE-HamdanNeural`, … or `--tts files` with your own recordings as `narration/001.wav`, `002.wav`, … in line order.
Own music: put `assets/music.mp3` in the project; otherwise a score is synthesised.
Ducking is automatic: narration 100 %, music 13 % under speech and 28 % in pauses.
