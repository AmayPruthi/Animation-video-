# 1089 Math Trick Explainer

This repository contains a silent 32-second animated explainer for the 1089 math trick.

## Files

- `1089_math_trick.mp4`: 1280x720 H.264 video at 24 fps
- `generate_1089_video.py`: programmatic animation and MP4 generator

## Regenerate the video

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python generate_1089_video.py
```

The script overwrites `1089_math_trick.mp4` in the repository root. It uses the FFmpeg binary bundled with `imageio-ffmpeg`.
