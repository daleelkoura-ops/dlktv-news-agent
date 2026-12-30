"""Builds the DLKTV stock image library with OpenAI's image model.

New images land in output/image_review/ first. Only images that pass the check are copied to
assets/categories/<folder>/ and listed in assets/categories/index.csv. Nothing is overwritten or deleted.

  python tools/make_images.py generate --test            scene 01 of each folder (8 images)
  python tools/make_images.py generate --all             every scene not made yet
  python tools/make_images.py generate --only weather/03 [--note "what to correct"]   another try
  python tools/make_images.py approve weather/03 [...]   copy the latest try into the library
  python tools/make_images.py status

Add --dry-run to generate to see the plan without calling OpenAI.
"""
import argparse
import base64
import csv
import io
import os
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv
from PIL import Image, ImageOps

import image_scenes

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "assets" / "categories"
REVIEW = ROOT / "output" / "image_review"
INDEX = LIBRARY / "index.csv"
FIELDS = ["filename", "folder", "description", "keywords_ar", "keywords_en"]

MODEL = "gpt-image-2.6-sunburst"
API_SIZE = "1920x1088"          # the API needs multiples of 16; cropped to FINAL_SIZE afterwards
FINAL_SIZE = (1920, 1080)
MAX_BYTES = 1_000_000
MAX_TRIES = 3                   # first image + 2 corrections
PRICE_IMAGE_OUT, PRICE_TEXT_IN = 30 / 1e6, 5 / 1e6      # USD per token


def final_path(scene):
    return LIBRARY / scene["folder"] / (scene["stem"] + ".jpg")


def tries(scene):
    return sorted((REVIEW / scene["folder"]).glob(scene["stem"] + "_try*.jpg"))


def to_jpg(data):
    img = ImageOps.fit(Image.open(io.BytesIO(data)).convert("RGB"), FINAL_SIZE, Image.LANCZOS)
    for quality in range(92, 40, -4):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        if buf.tell() < MAX_BYTES:
            break
    return buf.getvalue()


def pick(scenes, ids):
    by_id = {s["id"]: s for s in scenes}
    unknown = [i for i in ids if i not in by_id]
    if unknown:
        sys.exit("Unknown scene: " + ", ".join(unknown) + "  (use e.g. weather/03)")
    return [by_id[i] for i in ids]


def generate(args, scenes):
    if args.only:
        todo = pick(scenes, args.only)
    else:
        todo = [s for s in scenes if (args.all or s["number"] == "01") and not tries(s)]
    skipped = [s["id"] for s in todo if final_path(s).exists() or len(tries(s)) >= MAX_TRIES]
    todo = [s for s in todo if s["id"] not in skipped]
    if skipped:
        print("Skipped (already in the library, or 3 tries used):", ", ".join(skipped))
    print(f"{len(todo)} image(s) to make with {MODEL}, quality {args.quality}")
    if args.dry_run:
        for s in todo:
            print(f"  {s['id']:12} -> {final_path(s).relative_to(ROOT)}")
        if todo:
            print("\nExample prompt:\n" + image_scenes.prompt_for(todo[0], args.note))
        return 0
    if not todo:
        return 0

    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY", "").strip():
        sys.exit("OPENAI_API_KEY is empty. Add the DLKTV key to the .env file, save it, then run this again.")
    import openai
    client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"].strip(), timeout=300)

    total, failed = 0.0, []
    for s in todo:
        try:
            r = client.images.generate(model=MODEL, prompt=image_scenes.prompt_for(s, args.note), n=1,
                                       size=API_SIZE, quality=args.quality, output_format="png")
        except (openai.AuthenticationError, openai.PermissionDeniedError, openai.RateLimitError) as e:
            # Wrong key, unverified organization, no credit or rate limit: the next scenes would fail too.
            print(f"STOPPED at {s['id']}: {type(e).__name__} ({getattr(e, 'code', None)})")
            failed.append(s["id"])
            break
        except openai.OpenAIError as e:
            print(f"FAILED {s['id']}: {e}")
            failed.append(s["id"])
            continue
        cost = r.usage.output_tokens * PRICE_IMAGE_OUT + r.usage.input_tokens * PRICE_TEXT_IN if r.usage else 0
        total += cost
        out = REVIEW / s["folder"] / f"{s['stem']}_try{len(tries(s)) + 1}.jpg"
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "xb") as f:
            f.write(to_jpg(base64.b64decode(r.data[0].b64_json)))
        print(f"saved {out.relative_to(ROOT)}  (${cost:.3f})", flush=True)
    print(f"Cost of this run: about ${total:.2f}. Failed: {', '.join(failed) or 'none'}")
    return 1 if failed else 0


def approve(args, scenes):
    for s in pick(scenes, args.ids):
        made, dest = tries(s), final_path(s)
        if dest.exists():
            print(f"{s['id']}: already in the library, left as it is")
            continue
        if not made:
            print(f"{s['id']}: nothing to approve yet")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(made[-1], dest)
        new = not INDEX.exists()
        with open(INDEX, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
            w = csv.DictWriter(f, FIELDS)
            if new:
                w.writeheader()
            w.writerow({"filename": dest.name, **{k: s[k] for k in FIELDS[1:]}})
        print(f"{s['id']}: added {dest.relative_to(ROOT)}")
    return 0


def status(args, scenes):
    for folder in dict.fromkeys(s["folder"] for s in scenes):
        group = [s for s in scenes if s["folder"] == folder]
        waiting = [s["id"] for s in group if tries(s) and not final_path(s).exists()]
        print(f"{folder:9} {sum(final_path(s).exists() for s in group):2}/10 in library"
              + (f", waiting for review: {', '.join(waiting)}" if waiting else ""))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    g = sub.add_parser("generate")
    which = g.add_mutually_exclusive_group(required=True)
    which.add_argument("--test", action="store_true")
    which.add_argument("--all", action="store_true")
    which.add_argument("--only", nargs="+", metavar="FOLDER/NN")
    g.add_argument("--note", default="", help="correction added to the prompt")
    g.add_argument("--quality", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    g.add_argument("--dry-run", action="store_true")
    g.set_defaults(run=generate)
    a = sub.add_parser("approve")
    a.add_argument("ids", nargs="+", metavar="FOLDER/NN")
    a.set_defaults(run=approve)
    sub.add_parser("status").set_defaults(run=status)
    args = p.parse_args()
    return args.run(args, image_scenes.load())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
