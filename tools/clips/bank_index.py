"""Index a folder of downloaded videos (yt-dlp: ID.mp4 + ID.info.json) into a searchable clip bank.

Usage: python bank_index.py BANK_DIR
Writes BANK_DIR/index.json (id, title, views, duration, date, size, tags) and
BANK_DIR/sheets/ID.jpg (8 frames with their timestamps) to pick shots by eye.
Tags come from the title keywords (grave-cleaning vocabulary for now).
"""
import glob, json, os, subprocess, sys

import cv2
import numpy as np

TAGS = {
    "marbre_blanc": ["white marble"], "granit_noir": ["black granite", "granite"], "kerbset": ["kerb"],
    "plaque": ["plaque"], "stele": ["headstone"], "coeur": ["heart"], "livre": ["booklet", "book"],
    "croix": ["cross"], "enfant": ["child", "baby"], "lettres": ["letter"], "gravier": ["stones", "chippings", "gravel"],
    "terre": ["soil"], "niveau": ["level", "lift", "re-build", "rebuild"], "bordure": ["edging"],
    "ardoise": ["slate"], "avant_apres": ["before & after", "before and after"], "chimique": ["chemical"],
    "vieux": ["year old", "old"],
}


def tags_of(title):
    t = title.lower()
    return sorted(k for k, words in TAGS.items() if any(w in t for w in words))


def sheet(path, out, n=8, w=180, h=320):
    cap = cv2.VideoCapture(path)
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / max(1.0, cap.get(cv2.CAP_PROP_FPS))
    ims = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = cap.read()
        f = cv2.resize(f, (w, h)) if ok else np.zeros((h, w, 3), np.uint8)
        cv2.putText(f, f"{t:.1f}", (4, 22), 0, 0.7, (0, 255, 255), 2)
        ims.append(f)
    cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 80])
    return dur


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return r.stdout.strip()


def main(bank):
    os.makedirs(os.path.join(bank, "sheets"), exist_ok=True)
    rows = []
    for mp4 in sorted(glob.glob(os.path.join(bank, "vid", "*.mp4"))):
        vid = os.path.splitext(os.path.basename(mp4))[0]
        info_p = os.path.join(bank, "vid", vid + ".info.json")
        info = json.load(open(info_p)) if os.path.exists(info_p) else {}
        title = (info.get("description") or info.get("title") or "").split("#")[0].strip()
        sp = os.path.join(bank, "sheets", vid + ".jpg")
        dur = sheet(mp4, sp) if not os.path.exists(sp) else info.get("duration")
        rows.append({"id": vid, "title": title, "views": info.get("view_count"), "duration": dur,
                     "date": info.get("upload_date"), "size": probe(mp4), "tags": tags_of(title)})
    rows.sort(key=lambda r: -(r["views"] or 0))
    json.dump(rows, open(os.path.join(bank, "index.json"), "w"), ensure_ascii=False, indent=1)
    print(len(rows), "videos indexed")


if __name__ == "__main__":
    main(sys.argv[1])
