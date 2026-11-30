import gzip, glob, pathlib, os

ROOT = pathlib.Path(__file__).resolve().parent
os.chdir(ROOT)

def gz(p):
    b = pathlib.Path(p).read_bytes()
    return len(b), len(gzip.compress(b, 9))

files = [
    'index.html', 'styles.css', 'app.js', 'assets/js/hero-scrub.js',
    'assets/3d/bench/poster.avif',
    'assets/fonts/newsreader-latin.woff2', 'assets/fonts/plex-sans-latin.woff2', 'assets/fonts/plex-mono-latin.woff2',
]
total = 0
for p in files:
    raw, z = gz(p)
    total += z
    print(f'{p:44s} raw {raw:9,d}  gz {z:8,d}')
print(f'{"ABOVE-FOLD TOTAL (gz)":44s}      {total:8,d} = {total/1024:.0f} KB')

frames = sorted(glob.glob('assets/3d/bench/frame-*.webp'))
size = sum(pathlib.Path(f).stat().st_size for f in frames)
print(f'frames: {len(frames)} files, {size:,} B ({size/1024:.0f} KB), lazy, desktop only')
