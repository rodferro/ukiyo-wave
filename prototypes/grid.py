import sys, subprocess; sys.path.insert(0, '.')
from PIL import Image
seeds = sys.argv[1].split(',')
mode = sys.argv[2] if len(sys.argv) > 2 else 'flat'
ims = []
for s in seeds:
    subprocess.run(['python3', 'prototypes/test_single.py', s, mode], check=True, capture_output=True)
    ims.append(Image.open(f'out/single_{s}_{mode}.png').resize((750, 500)))
g = Image.new('RGB', (1500, 500 * ((len(ims) + 1) // 2)), 'white')
for i, im in enumerate(ims):
    g.paste(im, ((i % 2) * 750, (i // 2) * 500))
g.save('out/grid.png')
