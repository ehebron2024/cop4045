"""
This example demonstrates how to use NumPy to do image transition
from a color image to its black-and-white (B/W) version and back.
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation


def image_load(filename):
    return plt.imread(filename)


def convert_bw(img):
    """Return the B/W (grayscale) version of img, a (height, width, 3)
    np.uint8 ndarray. Each pixel [r, g, b] becomes [a, a, a], where a is the
    np.uint8 average of r, g, b. Result has the same shape and dtype."""
    avg = np.uint8(img.mean(axis=2))     # (height, width) average of r, g, b
    return np.dstack((avg, avg, avg))    # repeat on 3rd axis -> (height, width, 3)


def image_gen(file, steps=30):
    """Generator for image arrays."""
    img1 = image_load(file)      # load the color image file into an ndarray
    img2 = convert_bw(img1)      # its B/W version, same shape as img1

    # go from img1 to img2 than back to img1. s varies from 0 to 1 and then back to 0:
    svalues = np.hstack([np.linspace(0.0, 1.0, steps), np.linspace(1.0, 0, steps)])

    # construct now the list of images, so that we don't have to repeat that later:
    images = [np.uint8(img1 * (1.0 - s) + img2 * s) for s in svalues]

    # get a  new image as a combination of img1 and img2
    while True:             # repeat all images in a loop
        for img in images:
            yield img


fig = plt.figure()
# create image plot and indicate this is animated. Start with an image.
im = plt.imshow(image_load("florida-keys-800-480.jpg"), interpolation='none', animated=True)

# transition between the color image and its B/W version:
imggen = image_gen("florida-keys-800-480.jpg", steps=30)

# updatefig is called for each frame, each update interval:
def updatefig(*args):
    global imggen
    img_array = next(imggen)     # get next image animation frame
    im.set_array(img_array)       # set it. FuncAnimation will display it
    return (im,)

# create animation object that will call function updatefig every 60 ms
ani = animation.FuncAnimation(fig, updatefig, interval=60, blit=False)
plt.title("Fade to Black and White")
plt.show()
