import gzip, glob, pathlib

def gz(p):
    b = pathlib.Path(p).read_bytes()
    return len(b), len(gzip.compress(b, 9))

files = [
    'index.html', 'styles.css', 'app.js', 'assets/js/hero-scrub.js',
    'assets/3d/bench/poster.avif',
    'assets/fonts/inter-tight-latin.woff2', 'assets/fonts/jetbrains-mono-latin.woff2',
]
total = 0
for p in files:
    raw, z = gz(p)
    total += z
    print(f'{p:46s} raw {raw:9,d}  gz {z:8,d}')
print(f'{"ABOVE-FOLD TOTAL (gz)":46s}      {total:8,d} = {total/1024:.0f} KB')

frames = sorted(glob.glob('assets/3d/bench/frame-*.webp'))
size = sum(pathlib.Path(f).stat().st_size for f in frames)
print(f'frames: {len(frames)} files, {size:,} bytes ({size/1024:.0f} KB), lazy')
