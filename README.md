# Yan Ayi AI Video Pipeline

Checklist-as-code for consistent short vertical videos for older viewers.

一个给老年人看的短竖视频检查流水线：标题 / 标签 / 脚本三者要一致、要清楚、要好读。

## What it does

`checklist.py` checks one video before you publish it:

- **Title** — short, clear, no clickbait, one topic only
- **Tags** — 3–5 tags, no duplicates, relevant to the script
- **Script** — short sentences, plain words, title keyword appears in the script, estimated duration fits a short video

It prints a pass / fail report. Nothing is uploaded anywhere.

## Quick start

```bash
python3 checklist.py examples/input_example.json
```

Example output:

```
Title: PASS
Tags: PASS
Script: FAIL — 2 issues
  - script is too long for a 60s video (est. 84s)
  - title keyword '血压' does not appear in the script
Overall: FAIL
```

## Use Grok to review the script (optional)

If you have a Grok API key, the pipeline can ask Grok to review the script
for clarity for older viewers:

```bash
export GROK_API_KEY="xai-..."
python3 checklist.py examples/input_example.json --grok
```

Without a key, only the local checklist runs. The key is never saved in
this repo. See `grok_review.py`.

## Files

- `checklist.py` — the checklist: title / tag / script checks
- `grok_review.py` — optional Grok API review (needs `GROK_API_KEY`)
- `examples/input_example.json` — one sample video to check
- `examples/output_example.md` — what a passing report looks like
- `requirements.txt` — only `requests`, only needed for `--grok`

## Rules (v1)

Title:
- 6–20 Chinese characters, or 10–60 characters in total
- one topic, no more than 1 emoji, no clickbait words like 震惊 / 必看 / 不看后悔

Tags:
- 3–5 tags, each 2–10 characters, no duplicates

Script:
- each sentence under 25 characters where possible
- title keyword must appear in the script
- at least one tag keyword must appear in the script
- estimated speaking time under 60 seconds (about 200 Chinese characters per minute)

These rules are for older viewers: big, clear, slow, one idea per video.
