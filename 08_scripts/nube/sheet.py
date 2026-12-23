import sys, cv2, numpy as np
files = sys.argv[2:]; out = sys.argv[1]
tiles = []
for f in files:
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32)
    a = im[:, :, 3:] / 255
    tiles.append(cv2.resize((im[:, :, :3] * a + np.array((25, 27, 28), np.float32) * (1 - a)).astype(np.uint8), (800, 800), interpolation=cv2.INTER_AREA))
while len(tiles) % 2 and len(tiles) > 2: tiles.append(np.full_like(tiles[0], 26))
rows = [np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)] if len(tiles) > 2 else [np.hstack(tiles)]
w = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=26) for r in rows]
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
