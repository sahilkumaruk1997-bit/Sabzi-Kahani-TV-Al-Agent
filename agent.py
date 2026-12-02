import os
import json
import smtplib
import ssl
import urllib.request
import urllib.parse
from email.message import EmailMessage
from datetime import datetime
from zoneinfo import ZoneInfo

CHANNEL_HANDLE = "@SabziKahaniTV12"
CHANNEL_NAME = "Sabzi Kahani TV"


def get_channel_stats():
    params = urllib.parse.urlencode({
        "part": "snippet,statistics",
        "forHandle": CHANNEL_HANDLE,
        "key": os.environ["YOUTUBE_API_KEY"]
    })

    url = (
        "https://www.googleapis.com/youtube/v3/channels?"
        + params
    )

    with urllib.request.urlopen(url, timeout=30) as response:
        data = json.load(response)

    if not data.get("items"):
        raise RuntimeError("YouTube channel not found")

    return data["items"][0]["statistics"]


def generate_content(stats):
    prompt = f"""
    You are an expert Hindi animated story creator
    and YouTube content assistant for Sabzi Kahani TV.

    Channel statistics: {json.dumps(stats)}

    Create a complete daily content package:

    1. Five original vegetable cartoon story ideas.
    2. One complete Hindi story for a 10-minute video.
    3. Engaging opening hook.
    4. Character names and descriptions.
    5. Hindi narration and character dialogue.
    6. Scene-by-scene animation prompts in English.
    7. Consistent 3D cartoon character designs.
    8. Three attractive thumbnail concepts.
    9. Three SEO-friendly YouTube titles.
    10. YouTube description in Hindi and English.
    11. Relevant hashtags and tags.
    12. Two community post drafts, if eligible.
    13. Available channel statistics summary.
    14. Practical channel growth suggestions.
    15. Intended audience and made-for-kids review.

    Use colourful vegetable characters,
    village adventures, comedy, emotions,
    interesting twists and moral lessons.

    Thumbnail size: 1280 x 720 pixels.

    Every story must be original.
    Avoid copying other YouTube channels.
    Do not invent analytics.
    Do not promise guaranteed views.
    All content requires owner review.
    Never publish automatically.
    """

    payload = {
        "model": "gpt-4.1-mini",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_completion_tokens": 10000
    }

    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": (
                "Bearer " + os.environ["OPENAI_API_KEY"]
            ),
            "Content-Type": "application/json"
        }
    )

    with urllib.request.urlopen(
        request, timeout=300
    ) as response:
        result = json.load(response)

    return result["choices"][0]["message"]["content"]


def send_email(content):
    sender = os.environ["GMAIL_ADDRESS"]
    recipient = os.environ["APPROVAL_EMAIL"]

    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = (
        "Sabzi Kahani TV - Daily AI Content Package"
    )
    message.set_content(content)

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        timeout=60,
        context=ssl.create_default_context()
    ) as server:
        server.login(
            sender,
            os.environ["GMAIL_APP_PASSWORD"]
        )
        server.send_message(message)


def main():
    today = datetime.now(ZoneInfo("Europe/London"))
    stats = get_channel_stats()
    content = generate_content(stats)

    report = (
        f"{CHANNEL_NAME}\n"
        f"Date: {today:%d %B %Y}\n\n"
        f"{content}\n\n"
        "FOR OWNER REVIEW ONLY.\n"
        "Nothing has been published."
    )

    send_email(report)
    print("Daily content email sent successfully.")


if __name__ == "__main__":
    main()
