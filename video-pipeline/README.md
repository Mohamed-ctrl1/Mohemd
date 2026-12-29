# PDF → documentary video

In Claude Code: attach a PDF or a photo and type `/documentary` (or: "اعمل فيلم وثائقي من هذا الملف").

By hand:

```bash
bash setup.sh
.venv/bin/python projects/balfour-181/make_project.py      # script   -> project.json
.venv/bin/python projects/balfour-181/make_graphics.py     # letter and maps
.venv/bin/python get_assets.py projects/balfour-181        # archive footage (1.7 GB download)
.venv/bin/python build.py projects/balfour-181             # finished film
```

Result in `projects/NAME/output/`: `documentary.mp4`, `documentary_multitrack.mp4` (mix, narration, music and SFX as separate audio tracks), `stems/*.wav`, `subtitles.ar.srt`.

Reading a source and writing the script is done by Claude through the skill in `.claude/skills/documentary/`; the rest is ordinary Python and ffmpeg. The narration uses Microsoft's online voices through `edge-tts` and needs internet.

The archive footage comes from the US National Archives; each item's id and address is in `sources.json`. Its catalogue entries say "Restricted - Possibly", so check rights before publishing or selling a video.
