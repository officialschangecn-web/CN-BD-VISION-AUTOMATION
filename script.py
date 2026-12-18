import os
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY পাওয়া যায়নি")

client = genai.Client(api_key=api_key)

topic = os.getenv(
    "VIDEO_TOPIC",
    "বাংলাদেশের ইতিহাস ও শিক্ষামূলক তথ্য"
)

prompt = f"""
বাংলা ভাষায় একটি মৌলিক YouTube ভিডিও স্ক্রিপ্ট লেখো।

বিষয়: {topic}

শর্ত:
- আকর্ষণীয় শিরোনাম
- সহজ বাংলা ভাষা
- তথ্যভিত্তিক ও মৌলিক লেখা
- শুরু, মূল আলোচনা ও সমাপ্তি
- দর্শকদের জন্য উপকারী তথ্য
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt
)

with open("script.txt", "w", encoding="utf-8") as f:
    f.write(response.text)

print("Script saved successfully!")
