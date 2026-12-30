from pathlib import Path
import math
import subprocess

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1280
HEIGHT = 720
FPS = 24
DURATION = 32
BACKGROUND = (9, 15, 35)
PANEL = (18, 29, 56)
WHITE = (245, 248, 255)
MUTED = (174, 188, 214)
CYAN = (54, 211, 235)
YELLOW = (255, 205, 92)
GREEN = (92, 230, 163)


def load_font(size, bold=False):
    filename = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu") / filename,
        Path("/usr/share/fonts/dejavu") / filename,
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size=size)


def center_text(draw, text, y, font, fill=WHITE):
    draw.text((WIDTH // 2, y), text, font=font, fill=fill, anchor="mm")


def panel(draw, box, outline=(45, 65, 105)):
    draw.rounded_rectangle(box, radius=28, fill=PANEL, outline=outline, width=2)


def background(t):
    image = Image.new("RGBA", (WIDTH, HEIGHT), BACKGROUND + (255,))
    draw = ImageDraw.Draw(image)
    for x in range(0, WIDTH, 80):
        draw.line((x, 0, x, HEIGHT), fill=(15, 24, 48, 255), width=1)
    for y in range(0, HEIGHT, 80):
        draw.line((0, y, WIDTH, y), fill=(15, 24, 48, 255), width=1)
    drift = 25 * math.sin(t * 0.35)
    draw.ellipse((WIDTH - 360 + drift, -220, WIDTH + 180 + drift, 320), fill=(13, 48, 73, 255))
    draw.ellipse((-220 - drift, HEIGHT - 260, 300 - drift, HEIGHT + 220), fill=(28, 35, 75, 255))
    return image


def title_scene(draw, local):
    rise = 24 * (1 - min(1, local * 2))
    center_text(draw, "1089", 245 + rise, load_font(150, True), CYAN)
    center_text(draw, "The Math Trick That Always Works", 405 + rise, load_font(48, True))
    center_text(draw, "Pick a number. Reverse it. Subtract. Reverse again. Add.", 485 + rise, load_font(28), MUTED)
    center_text(draw, "No magic-just algebra.", 555 + rise, load_font(28), YELLOW)


def pick_scene(draw, local):
    center_text(draw, "1. Pick a 3-digit number", 155, load_font(42, True), CYAN)
    panel(draw, (340, 215, 940, 405))
    center_text(draw, "732", 310, load_font(112, True), WHITE)
    center_text(draw, "The first and last digits differ by at least 2.", 485, load_font(30), MUTED)
    center_text(draw, "Example: 7 and 2 differ by 5.", 540, load_font(28), YELLOW)


def reverse_scene(draw, local):
    center_text(draw, "2. Reverse the digits", 155, load_font(42, True), CYAN)
    panel(draw, (190, 215, 1090, 405))
    center_text(draw, "732  ->  237", 310, load_font(96, True), WHITE)
    center_text(draw, "Keep the middle digit in place.", 485, load_font(30), MUTED)


def subtract_scene(draw, local):
    center_text(draw, "3. Subtract smaller from larger", 155, load_font(42, True), CYAN)
    panel(draw, (150, 215, 1130, 405))
    center_text(draw, "732 - 237 = 495", 310, load_font(82, True), WHITE)
    center_text(draw, "The result is a multiple of 99.", 485, load_font(30), MUTED)


def reverse_again_scene(draw, local):
    center_text(draw, "4. Reverse the result", 155, load_font(42, True), CYAN)
    panel(draw, (190, 215, 1090, 405))
    center_text(draw, "495  ->  594", 310, load_font(96, True), WHITE)
    center_text(draw, "Now add the two three-digit numbers.", 485, load_font(30), MUTED)


def add_scene(draw, local):
    center_text(draw, "5. Add them", 155, load_font(42, True), CYAN)
    panel(draw, (120, 205, 1160, 425), outline=CYAN)
    center_text(draw, "495 + 594 = 1089", 315, load_font(82, True), GREEN)
    center_text(draw, "The surprising result: 1089.", 505, load_font(34), YELLOW)


def why_scene(draw, local):
    center_text(draw, "Why does it always work?", 135, load_font(42, True), CYAN)
    center_text(draw, "The subtraction always produces a multiple of 99.", 235, load_font(34), WHITE)
    panel(draw, (110, 290, 1170, 405))
    center_text(draw, "198  297  396  495  594  693  792  891", 348, load_font(34, True), YELLOW)
    center_text(draw, "Each reversed pair adds up to 1089.", 485, load_font(32), MUTED)
    center_text(draw, "That is the algebra behind the trick.", 545, load_font(28), MUTED)


def outro_scene(draw, local):
    center_text(draw, "Try it yourself!", 155, load_font(48, True), CYAN)
    center_text(draw, "853  ->  358  ->  495  ->  594  ->  1089", 275, load_font(48, True), WHITE)
    panel(draw, (250, 355, 1030, 500), outline=GREEN)
    center_text(draw, "The answer is always 1089.", 428, load_font(44, True), GREEN)
    center_text(draw, "Now explain why it works.", 575, load_font(28), MUTED)


SCENES = [
    (0, 4, title_scene),
    (4, 8, pick_scene),
    (8, 12, reverse_scene),
    (12, 16, subtract_scene),
    (16, 20, reverse_again_scene),
    (20, 24, add_scene),
    (24, 28, why_scene),
    (28, 32, outro_scene),
]


def render(t):
    frame = background(t)
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for start, end, scene in SCENES:
        if start <= t < end:
            local = (t - start) / (end - start)
            scene(draw, local)
            fade = max(0.0, min(1.0, local * 5, (1 - local) * 5))
            if fade < 1:
                overlay.putalpha(overlay.getchannel("A").point(lambda value: int(value * fade)))
            break
    draw = ImageDraw.Draw(overlay)
    center_text(draw, "MATH TRICK EXPLAINER", 55, load_font(22, True), MUTED)
    draw.rounded_rectangle((80, 674, 1200, 690), radius=8, fill=(30, 43, 75, 255))
    progress = min(1.0, t / DURATION)
    draw.rounded_rectangle((80, 674, 80 + 1120 * progress, 690), radius=8, fill=CYAN + (255,))
    return Image.alpha_composite(frame, overlay).convert("RGB")


def main():
    output = Path(__file__).resolve().with_name("1089_math_trick.mp4")
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=The 1089 Math Trick",
        str(output),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    for frame_index in range(DURATION * FPS):
        process.stdin.write(render(frame_index / FPS).tobytes())
    process.stdin.close()
    return_code = process.wait()
    if return_code:
        raise RuntimeError(f"ffmpeg exited with status {return_code}")
    print(output)


if __name__ == "__main__":
    main()
