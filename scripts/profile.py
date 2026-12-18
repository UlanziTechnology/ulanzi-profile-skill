"""Build a Studio v2 preset from a local plan. Python 3.10+, Pillow."""
import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import uuid
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HEADER = b"#Version: 2\n"
LANGS = "zh_CN zh_HK en_US ja_JP de_DE pt_PT es_ES ko_KR".split()
GRID = "0_0 1_0 2_0 3_0 4_0 0_1 1_1 2_1 3_1 4_1 0_2 1_2 2_2"
LAYOUT = {
    "D200X": (GRID + " 0_3 1_3", "2_3 3_3 4_3"),
    "D200H": (GRID, ""),
    "D100H": ("0_0 1_0 2_0 0_1 1_1 2_1 1_2 2_2", "0_2"),
    "AU05": ("0_0 0_1 0_2", "0_3"),
    "D100N": ("0_0", "0_1"),
    "Dial": ("0_0 1_0 2_0 0_1 1_1 2_1 1_2", "0_2"),
}


def uid():
    return str(uuid.uuid4())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def icon(label, dial=False):
    require(re.fullmatch(r"[!-~]{1,4}", label), f"Bad icon label {label}")
    im = Image.new("RGB", (196, 196), "#101728")
    d = ImageDraw.Draw(im)
    accent = "#ffb778" if dial else "#63e4ca"
    if dial:
        d.arc((28, 8, 168, 148), 130, 410, accent, 7)
    else:
        d.rounded_rectangle((14, 12, 182, 144), 30, "#183345")
        d.rounded_rectangle((76, 21, 120, 27), 3, accent)
    font = ImageFont.load_default(size=min(74, 120 // len(label)))
    d.text((98, 80), label, font=font, fill=accent, anchor="mm")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def build(plan, out):
    model, os, name = plan["model"], plan["os"], plan["name"]
    require(model in LAYOUT and os in ("win", "mac") and name.strip(), "Check model/os/name")
    keys, knobs = [s.split() for s in LAYOUT[model]]
    pages = plan["pages"]
    require(pages and (len(pages) == 1 or model == "D200X"), "Check page count")
    if len(pages) > 1:
        keys = keys[:-2]
    maps = Path(__file__).resolve().parents[1] / "assets" / "hotkey" / os
    locales = {lang: read(maps / (lang + ".json")) for lang in LANGS}
    sep = "+" if os == "win" else " "
    hotkeys = {}
    texts = {name}
    report = []
    ids = [uid() for _ in pages]
    root = uid() + ".ulanziProfile/"
    files = {"profile.png": icon(plan["badge"])}
    manifest = dict(Device=dict(Model=model, UUID="02c47a045u3670019"), Name=name,
                    Icon="profile.png", Pages=dict(Current=ids[0], Pages=ids), Version="1.0.0")

    def put(path, obj):
        files[path] = json.dumps(obj, ensure_ascii=False, indent=2).encode()

    def shortcut(value):
        require(isinstance(value, str) and value.strip() == value and value, "Empty hotkey")
        prefix, pad, suffix = value.partition("NumPad ")
        parts = (prefix[:-1].split(sep) if prefix else []) + [pad + suffix] if pad else value.split(sep)
        require(all(parts) and not any(c in value for c in "\r\n\t"), f"Bad hotkey {value}")
        hotkeys[value] = {lang: sep.join(table.get(p, p) for p in parts)
                          for lang, table in locales.items()}
        return value

    put("manifest.json", manifest)
    for i, page in enumerate(pages):
        base = f"Profiles/{ids[i]}/"
        title = page["name"]
        texts.add(title)
        actions = {"Keypad": {}, "Encoder": {}}
        require(title.strip() and page["controls"], "Empty page")
        controls = list(page["controls"])
        if i:
            controls.append(["0_3", "上一页", "PREV", None])
        if i < len(ids) - 1:
            controls.append(["1_3", "下一页", "NEXT", None])
        for n, (pos, label, badge, binding) in enumerate(controls):
            nav = n >= len(page["controls"])
            dial = pos in knobs
            group = actions["Encoder" if dial else "Keypad"]
            require((nav or dial or pos in keys) and pos not in group and label.strip(),
                    f"Invalid or occupied slot {title} {pos}")
            texts.add(label)
            action = "system.hotkey"
            if nav:
                action = "page.prev" if pos == "0_3" else "page.next"
                param = {}
            elif dial:
                require(isinstance(binding, dict) and binding and
                        binding.keys() <= {"rotate_left", "rotate_right", "press"}, pos)
                param = {"knob_" + k: {"Hotkey": shortcut(v)} for k, v in binding.items()}
            else:
                param = {"Hotkey": shortcut(binding)}
            img = f"Images/{pos}.png"
            files[base + img] = icon(badge, dial)
            group[pos] = dict(Action="com.ulanzi.ulanzideck." + action, ActionID=uid(),
                              ActionParam=param, LinkedTitle=True, Name=label, State=0,
                              Plugin={} if nav else dict(Name="系统", UUID="", Version="1.0"),
                              ViewParam=[dict(Icon="", IconRel=img, Text=label)])
            report.append([i+1, title, pos, label, binding or action])
        put(base + "manifest.json", dict(Name=title, Icon="", Controllers=[
            dict(Type=k, Actions=v) for k, v in actions.items() if v]))
    tr = {t: {lang: t if lang == "zh_CN" else plan.get("translations", {}).get(t, {}).get(lang, "")
              for lang in LANGS} for t in sorted(texts)}
    put("translator.json", dict(source="zh_CN", tr=tr, hotkey=hotkeys))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for path, data in files.items():
            z.writestr(root + path, data)
    data = HEADER + buf.getvalue()
    with zipfile.ZipFile(io.BytesIO(data[len(HEADER):])) as z:
        require(z.testzip() is None and all(z.read(root+p) == v for p,v in files.items()), "ZIP error")
    out.mkdir(parents=True, exist_ok=False)
    target = out / f"{model}_{os}.ulanziDeckProfile"
    target.write_bytes(data)
    receipt = dict(name=name, model=model, os=os, file=target.name,
                   sha256=hashlib.sha256(data).hexdigest(), controls=report)
    (out / "review.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf8")
    print(target.resolve())
    return target


def launch(target):
    if sys.platform == "win32":
        import winreg
        cmd = winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, r"UlanziDeck\shell\open\command")
        match = re.fullmatch(r'"?([^"]+\\UlanziDeck\.exe)"?\s+"?%1"?', cmd, re.I)
        require(match and Path(match[1]).is_file(), "Studio executable not found")
        subprocess.Popen([match[1], str(target.resolve())])
    elif sys.platform == "darwin":
        subprocess.run(["open", "-a", "Ulanzi Studio", str(target.resolve())], check=True)
    else:
        raise RuntimeError("Open the package in Ulanzi Studio on the target computer")
    print("Open request sent. Verify import in Studio.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--studio", action="store_true")
    args = parser.parse_args()
    target = build(read(args.plan), args.out)
    if args.studio:
        launch(target)
