#!/usr/bin/env python3
"""
Sound Bound Souls — Instagram automation
Run locally: python main.py
Run once:    python main.py --now
"""
import argparse
import datetime
import os
import sys

import schedule
import time
from dotenv import load_dotenv

load_dotenv()

from modules.content_generator import generate_carousel_content
from modules.image_creator import create_carousel_images
from modules.image_uploader import upload_images
from modules.instagram_poster import post_carousel


def _require_env(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if not val or val.startswith("your_"):
        print(f"ERROR: {key} is not set in .env")
        sys.exit(1)
    return val


def run_daily_post(topic: str | None = None) -> None:
    now = datetime.datetime.now()
    print(f"\n{'='*55}")
    print(f"  Sound Bound Souls — {now.strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*55}")

    user_id   = _require_env("INSTAGRAM_USER_ID")
    token     = _require_env("INSTAGRAM_ACCESS_TOKEN")
    imgbb_key = _require_env("IMGBB_API_KEY")

    print("\n[1/4] Generating content with Claude...")
    content = generate_carousel_content(topic)
    print(f"  Topic : {content['topic']}")
    print(f"  Hook  : {content['hook']}")

    output_dir = f"output/{now.strftime('%Y-%m-%d')}"
    print(f"\n[2/4] Creating carousel images → {output_dir}/")
    image_paths = create_carousel_images(content, output_dir)
    print(f"  {len(image_paths)} slides created")

    print("\n[3/4] Uploading images to imgBB...")
    image_urls = upload_images(image_paths, imgbb_key)

    print("\n[4/4] Posting to Instagram...")
    post_id = post_carousel(user_id, token, image_urls, content["caption"])

    print(f"\n  ✓ Posted! Instagram media ID: {post_id}")
    print(f"  Caption: {content['caption'][:80]}...")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Sound Bound Souls Instagram bot")
    parser.add_argument("--now", action="store_true", help="Post immediately then exit")
    parser.add_argument("--topic", type=str, default=None, help="Override today's topic")
    args = parser.parse_args()

    if args.now:
        run_daily_post(args.topic)
        return

    post_time = os.environ.get("POST_TIME", "09:00")
    print(f"Scheduler running — will post daily at {post_time}.")
    print("Press Ctrl+C to stop.\n")

    schedule.every().day.at(post_time).do(run_daily_post)

    # Run once immediately on first start so you can verify it works
    run_daily_post(args.topic)

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()
