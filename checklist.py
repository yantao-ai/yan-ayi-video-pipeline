#!/usr/bin/env python3
"""Checklist-as-code for short vertical videos for older viewers.

Usage:
    python3 checklist.py examples/input_example.json
    python3 checklist.py examples/input_example.json --grok

Input JSON:
    {
      "title": "每天走路，血压更稳",
      "tags": ["健康", "走路", "血压"],
      "script": "每天饭后走一走...",
      "max_seconds": 60
    }

Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import json
import re
import sys

CLICKBAIT = ["震惊", "必看", "不看后悔", "吓人", "赶紧看", "惊天"]


def check_title(title):
    issues = []
    if not title:
        return ["title is empty"]
    length = len(title)
    if length < 6:
        issues.append(f"title too short ({length} chars, need at least 6)")
    if length > 20:
        issues.append(f"title too long ({length} chars, keep under 20)")
    emojis = len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", title))
    if emojis > 1:
        issues.append(f"too many emojis ({emojis}, keep at most 1)")
    for word in CLICKBAIT:
        if word in title:
            issues.append(f"clickbait word in title: {word}")
    return issues


def check_tags(tags, script):
    issues = []
    if not tags:
        return ["no tags"]
    if len(tags) < 3:
        issues.append(f"too few tags ({len(tags)}, need 3-5)")
    if len(tags) > 5:
        issues.append(f"too many tags ({len(tags)}, need 3-5)")
    if len(set(tags)) != len(tags):
        issues.append("duplicate tags")
    for tag in tags:
        if len(tag) < 2 or len(tag) > 10:
            issues.append(f"tag length out of range: {tag}")
    if script and not any(tag in script for tag in tags):
        issues.append("no tag keyword appears in the script")
    return issues


def check_script(title, script, max_seconds=60):
    issues = []
    if not script:
        return ["script is empty"]
    # Rough speaking rate: ~200 Chinese characters per minute.
    chars = len(re.sub(r"\s+", "", script))
    est_seconds = chars / 200 * 60
    if est_seconds > max_seconds:
        issues.append(
            f"script too long for a {max_seconds}s video "
            f"(est. {est_seconds:.0f}s, {chars} chars)"
        )
    sentences = [s for s in re.split(r"[。！？!?\n]", script) if s.strip()]
    long = [s for s in sentences if len(s) > 25]
    if long:
        issues.append(
            f"{len(long)} sentence(s) over 25 chars — "
            "short sentences are easier for older viewers"
        )
    if title:
        # Topic keyword: any 2-char chunk of the title (other than
        # generic words like 每天) that appears in the script.
        generic = {"每天", "我们", "大家", "这样", "这个"}
        chunks = [
            title[i : i + 2]
            for i in range(len(title) - 1)
            if title[i : i + 2] not in generic
            and title[i] not in "，,、 "
            and title[i + 1] not in "，,、 "
        ]
        if chunks and not any(chunk in script for chunk in chunks):
            issues.append(
                f"no title keyword appears in the script "
                f"(tried: {', '.join(chunks[:3])})"
            )
    return issues


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="input JSON file")
    parser.add_argument("--grok", action="store_true",
                        help="also ask Grok to review the script")
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as f:
        data = json.load(f)

    title = data.get("title", "")
    tags = data.get("tags", [])
    script = data.get("script", "")
    max_seconds = data.get("max_seconds", 60)

    results = {
        "Title": check_title(title),
        "Tags": check_tags(tags, script),
        "Script": check_script(title, script, max_seconds),
    }

    failed = False
    for name, issues in results.items():
        if issues:
            failed = True
            print(f"{name}: FAIL — {len(issues)} issue(s)")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"{name}: PASS")

    if args.grok:
        try:
            from grok_review import review_with_grok
            print("\nGrok review:")
            print(review_with_grok(title, tags, script))
        except Exception as e:  # noqa: BLE001 - show the error, don't crash the checklist
            print(f"\nGrok review skipped: {e}")

    print(f"\nOverall: {'FAIL' if failed else 'PASS'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
