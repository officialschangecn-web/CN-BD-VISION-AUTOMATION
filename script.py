import os
import asyncio
import textwrap
from google import genai
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip, AudioFileClip

API_KEY = os.environ["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

topic = os.getenv(
    "VIDEO_TOPIC",
    "বাংলাদেশের ইতিহাস ও শিক্ষামূলক তথ্য"
)

prompt = f"""
বাংলা ভাষায় {topic} বিষয়ে একটি
৫ দৃশ্যের শিক্ষামূলক ভিডিওর স্ক্রিপ্ট লেখো।
প্রতিটি দৃশ্যের জন্য ছোট শিরোনাম ও বর্ণনা দাও।
ভুল তথ্য দেবে না।
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt
)

script = response.text

with open("script.txt", "w", encoding="utf-8") as f:
    f.write(script)

async def make_voice():
    voice = edge_tts.Communicate(
        script,
        voice="bn-BD-PradeepNeural"
    )
    await voice.save("voice.mp3")

asyncio.run(make_voice())

font_path = (
    "/usr/share/fonts/truetype/noto/"
    "NotoSansBengali-Regular.ttf"
)

font = ImageFont.truetype(font_path, 48)

img = Image.new("RGB", (1280, 720), "#172554")
draw = ImageDraw.Draw(img)

draw.text(
    (640, 250),
    "CN BD VISION",
    font=font,
    fill="white",
    anchor="mm"
)

draw.text(
    (640, 380),
    topic,
    font=ImageFont.truetype(font_path, 35),
    fill="#FDE68A",
    anchor="mm"
)

img.save("thumbnail.png")

audio = AudioFileClip("voice.mp3")

video = (
    ImageClip("thumbnail.png")
    .set_duration(audio.duration)
    .set_audio(audio)
)

video.write_videofile(
    "video.mp4",
    fps=24,
    codec="libx264",
    audio_codec="aac"
)

audio.close()
video.close()

print("VIDEO_CREATED: video.mp4")
