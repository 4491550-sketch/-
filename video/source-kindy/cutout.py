import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
h, w, _ = im.shape
bg = np.median(np.concatenate([im[:4].reshape(-1,3), im[-4:].reshape(-1,3), im[:, :4].reshape(-1,3), im[:, -4:].reshape(-1,3)]), 0)
d = np.sqrt(((im - bg) ** 2).sum(-1))
# soft-shadow aware: background region = pixels near bg colour (or neutral grey shadow) connected to the border
grey = (im.max(-1) - im.min(-1)) < 10
near = d < float(sys.argv[3] if len(sys.argv)>3 else 7)
lab, _ = ndimage.label(near)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bgmask = np.isin(lab, list(border))
alpha = np.where(bgmask, 0, 255).astype(np.uint8)
# keep shadows as soft translucent grey
a = Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
if len(sys.argv)>4: im = np.clip(im*255.0/bg.mean(), 0, 255)
out = Image.fromarray(im.astype(np.uint8)).convert('RGBA'); out.putalpha(a)
bb = a.point(lambda v: 255 if v > 8 else 0).getbbox(); out = out.crop(bb)
out.save(dst)
print(dst, out.size)
