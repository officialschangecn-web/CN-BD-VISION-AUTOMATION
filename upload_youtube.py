
import os
from datetime import datetime, timezone
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

CLIENT_ID = os.environ["YOUTUBE_CLIENT_ID"]
CLIENT_SECRET = os.environ["YOUTUBE_CLIENT_SECRET"]
REFRESH_TOKEN = os.environ["YOUTUBE_REFRESH_TOKEN"]
TARGET_CHANNEL_ID = os.environ["YOUTUBE_CHANNEL_ID"]

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

credentials = Credentials(
    token=None,
    refresh_token=REFRESH_TOKEN,
    token_uri="https://oauth2.googleapis.com/token",
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    scopes=SCOPES,
)

youtube = build("youtube", "v3", credentials=credentials)

# নিশ্চিত করো সঠিক চ্যানেলেই আপলোড হচ্ছে
channel_result = youtube.channels().list(
    part="id",
    mine=True
).execute()

channels = channel_result.get("items", [])

if not channels or channels[0]["id"] != TARGET_CHANNEL_ID:
    raise RuntimeError(
        "YouTube account does not match the target channel ID."
    )

if not Path("video.mp4").is_file():
    raise FileNotFoundError("video.mp4 was not generated.")

today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
title = f"CN BD Vision | বাংলা ভিডিও | {today}"

script_path = Path("script.txt")
description = (
    script_path.read_text(encoding="utf-8")[:4500]
    if script_path.exists()
    else "CN BD Vision-এর নতুন বাংলা ভিডিও।"
)

description += "\n\nSubscribe to CN BD Vision for more videos."

video = youtube.videos().insert(
    part="snippet,status",
    body={
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "22",
            "defaultLanguage": "bn"
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False
        }
    },
    media_body=MediaFileUpload(
        "video.mp4",
        mimetype="video/mp4",
        resumable=True
    )
).execute()

video_id = video["id"]
print("YouTube upload successful!")
print("Video ID:", video_id)
print("Video URL: https://www.youtube.com/watch?v=" + video_id)

if Path("thumbnail.png").is_file():
    youtube.thumbnails().set(
        videoId=video_id,
        media_body=MediaFileUpload(
            "thumbnail.png",
            mimetype="image/png"
        )
    ).execute()
    print("Thumbnail uploaded successfully.")
