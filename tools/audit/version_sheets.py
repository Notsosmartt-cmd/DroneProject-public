"""Stills and crops of two data versions side by side, drawn at random with a fixed seed (the owner's question, 2026-12-17).
    python -I tools/audit/version_sheets.py            writes sim/shirt_render/runs/audit/compare_3.2_3.6.2/*.jpg (git-ignored)
Rendered pictures only: no real footage is read."""
import csv, os, random
from PIL import Image, ImageDraw, ImageFont

R = os.path.join(os.path.dirname(__file__), '..', '..', 'sim', 'shirt_render')
A = ('Version 3.2', R + '/synthetic_data/v3.2_2026-12-08_camera_grid/batches/a')
B = ('Version 3.6 (rendered again)', R + '/synthetic_data/v3.6.2_2026-12-16_one_job_a_still/batches/first')
OUT = R + '/runs/audit/compare_3.2_3.6.2'
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(1217)
F = lambda s: ImageFont.truetype('arial.ttf', s)
rows = {n: [r for r in csv.DictReader(open(p + '/crops/index.csv')) if r['split'] == 'train'] for n, p in (A, B)}


def square(im, side, fill=(114, 114, 114)):
    """Padded with grey to a square, as training and the Pi cut it."""
    w, h = im.size; s = max(w, h); sq = Image.new('RGB', (s, s), fill); sq.paste(im, ((s - w) // 2, (s - h) // 2))
    return sq.resize((side, side), Image.LANCZOS)


def stills():
    """Four whole stills a side, one from each scene both versions have, each holding a wearer with a firm label."""
    scenes = ['city_day', 'grass_trees', 'woodland', 'yard']
    W, H, pad, top = 760, 570, 14, 64
    sheet = Image.new('RGB', (2 * W + 3 * pad, top + len(scenes) * (H + 40 + pad)), 'white'); d = ImageDraw.Draw(sheet)
    for c, (name, p) in enumerate((A, B)):
        d.text((pad + c * (W + pad), 16), name + ': whole stills', fill='black', font=F(30))
        for i, sc in enumerate(scenes):
            ok = sorted({r['still'] for r in rows[name] if r['scene'] == sc and r['label'] == 'target'})
            st = rnd.choice(ok); im = Image.open(f'{p}/frames/{sc}/{st}.png').convert('RGB')
            t = [r for r in rows[name] if r['scene'] == sc and r['still'] == st]; w = next(r for r in t if r['label'] == 'target')
            im.thumbnail((W, H)); x, y = pad + c * (W + pad) + (W - im.width) // 2, top + i * (H + 40 + pad); sheet.paste(im, (x, y))
            d.text((pad + c * (W + pad), y + H + 6), f"{sc.replace('_', ' ')}, {w['weather']}: wearer {float(w['distance_m']):.0f} m away, camera {float(w['camera_height_m']):.1f} m up, {len(t)} people" + (f", job: {w['job']}" if 'job' in w else ''), fill='black', font=F(19))
    sheet.save(OUT + '/1_whole_stills.jpg', quality=88)


def crops(label, fname, title, n=(6, 4)):
    """Random training crops with this label, as the shirt model gets them (grey-padded squares)."""
    S, pad, top = 150, 6, 64; cols, rws = n
    bw = cols * (S + pad) + pad
    sheet = Image.new('RGB', (2 * bw + 30, top + rws * (S + 22 + pad)), 'white'); d = ImageDraw.Draw(sheet)
    for c, (name, p) in enumerate((A, B)):
        d.text((c * (bw + 30) + pad, 16), f'{name}: {title}', fill='black', font=F(26))
        pick = rnd.sample([r for r in rows[name] if r['label'] == label and r['file']], cols * rws)
        for i, r in enumerate(pick):
            im = square(Image.open(f"{p}/crops/train/{label}/{r['file']}").convert('RGB'), S)
            x, y = c * (bw + 30) + pad + (i % cols) * (S + pad), top + (i // cols) * (S + 22 + pad); sheet.paste(im, (x, y))
            d.text((x, y + S + 2), f"{float(r['distance_m']):.0f} m, {r['side_px']} px", fill='black', font=F(15))
    sheet.save(f'{OUT}/{fname}.jpg', quality=90)


def jobs():
    """Version 3.6's six jobs, six wearer crops each."""
    S, pad, top, names = 150, 6, 60, ['core', 'close', 'back', 'beside', 'cover', 'pose']
    sheet = Image.new('RGB', (170 + 6 * (S + pad), top + 6 * (S + pad)), 'white'); d = ImageDraw.Draw(sheet)
    d.text((pad, 14), "Version 3.6: the wearer's crops by job (what each still was made to teach)", fill='black', font=F(24))
    for j, job in enumerate(names):
        t = [r for r in rows[B[0]] if r['label'] == 'target' and r['job'] == job and r['file']]
        d.text((pad, top + j * (S + pad) + 60), f'{job}\n{len(t)} crops', fill='black', font=F(22))
        for i, r in enumerate(rnd.sample(t, 6)):
            sheet.paste(square(Image.open(f"{B[1]}/crops/train/target/{r['file']}").convert('RGB'), S), (170 + i * (S + pad), top + j * (S + pad)))
    sheet.save(OUT + '/4_version_3.6_by_job.jpg', quality=90)


stills(); crops('target', '2_wearer_crops', "the wearer, as the model sees them"); crops('not_target', '3_other_people_crops', 'other people'); jobs()
print(OUT)
