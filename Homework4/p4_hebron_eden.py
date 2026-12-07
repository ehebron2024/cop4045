"""
Problem 4: Miniature (tilt-shift) effect.

The photo is cut into equal horizontal slices. The slice holding the focus
line stays sharp and every other slice is blurred with img_blur() from
image_blur.py, using a square averaging grid that grows with the slice's
distance from the focus slice (3x3 next to it, up to max_blur x max_blur
for the farthest slice). This mimics the shallow depth of field of a
close-up photo, so the scene looks like a small scale model.
"""
import numpy as np

from image_blur import image_load, image_save, img_blur, fmt_save_filename


# ---------------------------------------------------------------- part a)
def img_miniature(img, nslices=12, focus=0.6, max_blur=31):
    """Return a new image, same shape as img, with the miniature effect.

    img      -- image ndarray of shape (height, width, 3), from image_load()
    nslices  -- number of equal horizontal slices (at least 3)
    focus    -- vertical position of the in-focus slice, as a fraction of
                the height: 0.0 is the top of the photo, 1.0 the bottom
    max_blur -- blurring grid size (odd) for the slice farthest from focus
    """
    if nslices < 3:
        raise ValueError("need at least 3 slices")
    if max_blur < 3 or max_blur % 2 == 0:
        raise ValueError("max_blur must be an odd number >= 3")

    h = img.shape[0]
    fslice = min(int(focus * nslices), nslices - 1)          # in-focus slice
    max_dist = max(fslice, nslices - 1 - fslice)              # farthest slice

    # Pad the whole photo by repeating its edge pixels (plain numpy array
    # padding, not an image effect), so blurring a slice can read real-looking
    # neighbors past the slice and photo borders. Without it img_blur darkens
    # the borders, since it divides every pixel by the full weight total even
    # where some neighbors are missing.
    pad = max_blur // 2
    padded = np.pad(img, ((pad, pad), (pad, pad), (0, 0)), mode="edge")

    result = img.copy()
    for k in range(nslices):
        dist = abs(k - fslice)
        if dist == 0:
            continue                                  # keep the focus slice sharp
        # grid size grows linearly from 3 (dist 1) to max_blur (max_dist), odd only
        if max_dist == 1:
            size = max_blur
        else:
            size = 3 + 2 * round((max_blur - 3) / 2 * (dist - 1) / (max_dist - 1))

        r0 = k * h // nslices                         # slice rows r0 .. r1-1
        r1 = (k + 1) * h // nslices
        # slice plus a pad-row margin above and below, from the padded image
        band = padded[r0:r1 + 2 * pad]
        blurred = img_blur(band, np.ones((size, size)))
        result[r0:r1] = blurred[pad:pad + (r1 - r0), pad:-pad]
    return result


# ---------------------------------------------------------------- part b)
def main():
    filename = "Grand_Teton-800-480.jpg"
    img = image_load(filename)
    # focus on the river valley, a bit below the middle of the photo
    mini = img_miniature(img, nslices=12, focus=0.6, max_blur=31)
    saved_filename = fmt_save_filename(filename, "miniature")
    image_save(saved_filename, mini)
    print("File {} saved with the miniature effect to {}.".format(filename, saved_filename))


if __name__ == "__main__":
    main()
