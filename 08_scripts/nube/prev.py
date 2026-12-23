import cv2, numpy as np, sys
im = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED).astype(np.float32)
a = im[:, :, 3:] / 255; outs = []
for bg in ((25, 27, 28), (228, 235, 238)):
    outs.append((im[:, :, :3] * a + np.array(bg, np.float32) * (1 - a)).astype(np.uint8))
cv2.imwrite(sys.argv[2], np.hstack(outs))
