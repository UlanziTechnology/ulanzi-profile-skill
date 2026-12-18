"""Assemble a tested profile, localized listing and device gallery."""
import argparse
import csv
import hashlib
from pathlib import Path
from profile import LANGS, LAYOUT, read, require
from banners import gallery, save_gallery


def publish(folder, copy, out, tested):
    report = read(folder / "review.json")
    filename = report["file"]
    require(filename == f"{report['model']}_{report['os']}.ulanziDeckProfile"
            and Path(filename).name == filename, "Check file name")
    package = (folder / filename).read_bytes()
    require(hashlib.sha256(package).hexdigest() == report["sha256"] == tested, "Retest this version")
    rows = copy["locales"]
    require(set(rows) == set(LANGS), "Need eight locales")
    for lang, row in rows.items():
        require(isinstance(row, list) and len(row) == 3 and
                all(t.strip() and t.lstrip()[0] not in "=+-@" for t in row), lang)
        require(row[0].endswith(" For " + report["model"]), row[0])
        if lang.startswith("zh"):
            require(len(row[1]) <= 30, row[1])
    items = copy["highlights"]
    valid = {(p, pos) for p, _, pos, _, binding in report["controls"]
             if binding not in ("page.prev", "page.next")}
    selected = {(p, pos) for p, pos, _ in items}
    require(1 <= len(items) <= 3 and len(items) == len(selected) and selected <= valid, "Check highlights")
    require(report["model"] in LAYOUT, "Unsupported device")
    images = gallery(package, copy, report["model"])
    out.mkdir(parents=True, exist_ok=False)
    with (out / "listing.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["字段", *LANGS])
        for i, field in enumerate(["名称", "简短介绍", "详细介绍"]):
            writer.writerow([field, *(rows[lang][i] for lang in LANGS)])
    save_gallery(images, out, copy, report["model"])
    (out / filename).write_bytes(package)
    print(out.resolve(), "https://ugc.ulanzistudio.cn/")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("copy", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--tested", required=True)
    args = p.parse_args()
    publish(args.folder, read(args.copy), args.out, args.tested)
