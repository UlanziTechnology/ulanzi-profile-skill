"""Render a three-frame preset gallery at 2x, then export both catalog sizes."""
import io
import json
import re
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from profile import HEADER, LAYOUT, require

MINT = "#67f3cf"
WHITE = "#f4f9ff"
NAVY = "#0a1930"
RESAMPLE = Image.Resampling.LANCZOS
DEVICE_IMAGES = {
    "D200X": "D200X_A045.png",
    "D200H": "_A044.png",
    "D100H": "Dial_D100H.png",
    "Dial": "Dial_D100H.png",
    "D100N": "Dialmini_D100N__I019.png",
    "AU05": "Vibe Key_AU05_I018A.png",
}


def hardware(model, spec):
    custom = spec.get("device")
    if custom:
        path = Path(custom["path"])
        points = custom["points"]
    else:
        path = Path(__file__).resolve().parents[1] / "assets" / "devices" / DEVICE_IMAGES[model]
        require(path.is_file(), f"Supply a clean {model} PNG and device.points")
        if model == "AU05":
            points = {"0_0": (.5,.53), "0_1": (.5,.70), "0_2": (.5,.87), "0_3": (.5,.30)}
        elif model == "D100N":
            points = {"0_0": (.135,.865), "0_1": (.5,.5)}
        elif model in ("D100H", "Dial"):
            points = {"0_0": (.18,.13), "1_0": (.5,.13), "2_0": (.82,.13), "0_2": (.5,.63)}
        else:
            points = {}
            for pos in LAYOUT[model][0].split():
                x, y = map(int, pos.split("_"))
                if model == "D200X":
                    points[pos] = [(132+116*x)/730, (78+82*y)/465] if y < 3 else [(131+x*118)/730, .76]
                else:
                    points[pos] = [(60+x*55)/340, (52+y*54)/203]
            if model == "D200X":
                points.update({f"{i+2}_3": [(371+i*127)/730, .65] for i in range(3)})
    photo = Image.open(path).convert("RGBA")
    return photo.crop(photo.getbbox()), points


def label(draw, x, y, text, size, width, color=WHITE, bold=True):
    require(text.isascii() and text.isprintable() and text.strip(), text)
    fonts = ("segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf") if bold else (
        "segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf")
    for pt in range(size, 21, -1):
        for face in fonts:
            try:
                font = ImageFont.truetype(face, 2*pt)
                break
            except OSError:
                continue
        else:
            font = ImageFont.load_default(size=2*pt)
        if draw.textlength(text, font=font) <= 2*width:
            draw.text((2*x, 2*y), text, font=font, fill=color, anchor="lt")
            return
    raise ValueError("Shorten banner text: " + text)


def canvas():
    gradient = Image.radial_gradient("L").resize((2400, 1800)).crop((120, 140, 2040, 1420))
    return ImageOps.colorize(gradient, "#315c82", "#071127", mid="#173555")


def place(im, photo, box):
    x, y, w, h = box
    scaled = ImageOps.contain(photo, (2*w, 2*h), RESAMPLE)
    x = 2*x + (2*w-scaled.width)//2
    y = 2*y + (2*h-scaled.height)//2
    mask = Image.new("L", im.size)
    mask.paste(scaled.getchannel("A"), (x, y+34))
    im.paste("#030919", (0, 0, *im.size), mask.filter(ImageFilter.GaussianBlur(35)))
    im.paste(scaled, (x,y), scaled)
    return x, y, *scaled.size


def gallery(package, spec, model):
    require(model in LAYOUT and package.startswith(HEADER), "Unsupported profile")
    items = spec["highlights"]
    page = items[0][0]
    require(len(items) <= 3 and all(p == page and p >= 1 for p,_,_ in items), "Use one page")
    photo, points = hardware(model, spec)
    with zipfile.ZipFile(io.BytesIO(package[len(HEADER):])) as z:
        root = next(p.split("/")[0] for p in z.namelist())
        meta = json.loads(z.read(root + "/manifest.json"))
        require(meta["Device"]["Model"] == model, "Wrong device")
        base = root + "/Profiles/" + meta["Pages"]["Pages"][page-1] + "/"
        controls = json.loads(z.read(base+"manifest.json"))["Controllers"]
        actions = {k:v for c in controls for k,v in c["Actions"].items()}
        for _, pos, _ in items:
            require(pos in actions, "Unknown control " + pos)
            if model in ("D100H", "Dial") and not spec.get("device") and pos not in points:
                continue
            require(pos in points and len(points[pos]) == 2 and
                    all(0 < v < 1 for v in points[pos]), "Check device anchor " + pos)
        if not spec.get("device") and model in ("D200X", "D200H"):
            for pos, action in actions.items():
                if pos not in points or pos.endswith("_3"):
                    continue
                u,v = points[pos]
                icon = Image.open(io.BytesIO(z.read(base+action["ViewParam"][0]["IconRel"])))
                side = round(photo.width*.077)
                photo.paste(icon.resize((side,side), RESAMPLE),
                            (round(u*photo.width-side/2),round(v*photo.height-side/2)))

    brand = spec["locales"]["en_US"][0].removesuffix(" For "+model)
    main = canvas()
    d = ImageDraw.Draw(main)
    label(d, 52, 43, brand, 76, 605)
    label(d, 55, 143, spec["subtitle"], 33, 855, MINT, False)
    d.rounded_rectangle((1390,86,1810,222), 68, MINT)
    label(d, 738, 59, model, 40, 155, NAVY)
    # Abstract application panel. No third-party screen capture or logo.
    d.rounded_rectangle((937,433,1812,1006), 36, "#e3f0fb")
    for x in (1204,1240,1276):
        d.ellipse((x,473,x+18,491), "#69849f")
    label(d, 665, 232, brand, 25, 218, NAVY)
    for i, (_,_,caption) in enumerate(items):
        top = 541+i*137
        d.rounded_rectangle((1198,top,1764,top+105), 22, "#acdfe6" if not i else "#f9fcff")
        label(d, 621, top//2+12, caption, 30, 239, NAVY)
    place(main,photo,(45,208,526,329))

    detail = canvas()
    d = ImageDraw.Draw(detail)
    label(d, 54, 42, model, 49, 245, MINT)
    label(d, 314, 51, "  /  ".join(item[2] for item in items), 34, 600)
    place(detail,photo,(50,110,860,548 if photo.width > photo.height*1.4 else 430))

    mapping = canvas()
    d = ImageDraw.Draw(mapping)
    label(d, 46, 53, brand + "  /  " + model, 49, 870)
    x,y,w,h = place(mapping,photo,(43,156,560,365))
    for i, (_,pos,caption) in enumerate(items):
        row = 675+(2*i-len(items)+1)*104
        if pos not in points:
            label(d,605,row//2-14,pos,28,70,MINT)
            label(d,680,row//2-14,caption,34,250)
            continue
        u,v = points[pos]
        for cx,cy in [(x+round(w*u),y+round(h*v)), (1300,row)]:
            d.ellipse((cx-34,cy-34,cx+34,cy+34), MINT, NAVY, 4)
            label(d,cx//2-7,cy//2-9,str(i+1),24,26,NAVY)
        label(d,680,cy//2-14,caption,34,250)
    return [main,detail,mapping]


def save_gallery(images, out, spec, model):
    brand = spec["locales"]["en_US"][0].removesuffix(" For "+model)
    slug = re.sub("[^a-z0-9]+", "_", brand.lower()).strip("_")
    for size in ((366,244),(960,640)):
        folder = out / "banners" / f"{size[0]}x{size[1]}"
        folder.mkdir(parents=True, exist_ok=True)
        for i,im in enumerate(images,1):
            im.resize(size, RESAMPLE).save(folder / f"{slug}_{model.lower()}_banner_{i:02}.png")
