"""Optional Grok review for the video script.

Only runs when GROK_API_KEY is set. The key is read from the
environment and never written to disk or committed.
"""
import os

import requests


def review_with_grok(title, tags, script):
    api_key = os.environ.get("GROK_API_KEY")
    if not api_key:
        return "GROK_API_KEY is not set, skipping Grok review."

    prompt = (
        "You are reviewing a short vertical video script for older viewers. "
        "Be direct and specific.\n\n"
        f"Title: {title}\nTags: {', '.join(tags)}\nScript: {script}\n\n"
        "Answer in Chinese, in 3 short bullet points:\n"
        "1. Is the script clear and easy to follow for an older viewer?\n"
        "2. Does the title match the script?\n"
        "3. One concrete change to make it better."
    )
    resp = requests.post(
        "https://api.x.ai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": "grok-4-latest",
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()
