#!/usr/bin/env python3

"""
6.101 Lab:
Image Processing 2
"""

# NO ADDITIONAL IMPORTS!
# (except in the last part of the lab; see the lab writeup for details)
import os
import math    # optional import
from typing import Callable, Dict, List, Union, Tuple, Set
# import pprint  # optional import
from PIL import Image

# Type alias for our image dictionary
ImageDict = Dict[
    str,
    Union[int, float, List[float], List[Tuple[float, float, float]]]
]

# COPY THE FUNCTIONS THAT YOU IMPLEMENTED IN IMAGE PROCESSING PART 1 BELOW!

def get_pixel(
    image: ImageDict,
    row: int,
    col: int,
    edge_strategy: str = "zero"
) -> float:

    """
    Retrieve the pixel value from a flat row-major image, handling edges
    according to the strategy.

    The image is expected to be a dictionary with:
        - "width":  image width in pixels
        - "height": image height in pixels
        - "pixels": flat list of pixel values in row-major order

    Parameters:
        image (ImageDict): The image data.
        row (int): The row index of the pixel.
        col (int): The column index of the pixel.
        edge_strategy (str): How to handle out-of-bounds coordinates.
            Options:
              - "zero":   return 0 for pixels outside the image.
              - "extend": clamp coordinates to the nearest valid pixel.
              - "wrap":   wrap coordinates around the image edges.

    Returns:
        float: The pixel value at (row, col) after applying the edge handling rule.

    Raises:
        ValueError: If edge_strategy is not one of "zero", "extend", or "wrap".
    """
    height = image["height"]
    width = image["width"]
    pixels = image["pixels"]

    if 0 <= row < height and 0 <= col < width:
        return pixels[row * width + col]

    if edge_strategy == "zero":
        return 0.0
    elif edge_strategy == "extend":
        if row < 0:
            row = 0
        elif row >= height:
            row = height - 1
        if col < 0:
            col = 0
        elif col >= width:
            col = width - 1
    elif edge_strategy == "wrap":
        row %= height
        col %= width
    else:
        raise ValueError("edge_strategy must be 'zero', 'extend', or 'wrap'")

    return pixels[row * width + col]


def set_pixel(
    image: ImageDict,
    row: int,
    col: int,
    color: float
) -> None:
    """
    Set a pixel value in a flat row-major image dictionary.

    Parameters:
        image (ImageDict): The image dictionary.
        row (int): Row index.
        col (int): Column index.
        color (float): New pixel value.
    """
    image["pixels"][row * image["width"] + col] = color


def apply_per_pixel(
    image: ImageDict,
    func: Callable[[float], float]
) -> ImageDict:
    """
    Apply a function to each pixel of an image.

    Parameters:
        image (ImageDict): Input image dictionary.
        func (Callable[[float], float]): Function applied to each pixel.

    Returns:
        ImageDict: New image dictionary with modified pixels.
    """
    height = image["height"]
    width = image["width"]

    result: ImageDict = {
        "height": height,
        "width": width,
        "pixels": [0.0] * (height * width),
    }

    for row in range(height):
        for col in range(width):
            color = get_pixel(image, row, col)
            new_color = func(color)
            set_pixel(result, row, col, new_color)

    return result


def inverted(
    image: ImageDict
) -> ImageDict:
    """
    Return the negative (inverted) image.

    Each pixel is replaced with 255 - pixel_value.

    Parameters:
        image (ImageDict): Input greyscale image.

    Returns:
        ImageDict: New image with inverted pixel values.
    """
    return apply_per_pixel(image, lambda color: 255 - color)


def apply_kernel_to_pixel(
    image: ImageDict,
    kernel: List[List[float]],
    row: int,
    col: int,
    boundary_behavior: str
) -> float:
    """
    Apply a square convolution kernel to a single pixel in an image.

    Parameters:
        image (ImageDict): Input image dictionary.
        kernel (List[List[float]]): Square matrix representing the kernel.
        row (int): Row index of the target pixel.
        col (int): Column index of the target pixel.
        boundary_behavior (str): How to handle edges ("zero", "extend", "wrap").

    Returns:
        float: Computed pixel value after applying the kernel.
    """
    kernel_size = len(kernel)
    mid = kernel_size // 2
    result = 0.0

    for i in range(-mid, mid + 1):
        for j in range(-mid, mid + 1):
            pixel = get_pixel(image, row + i, col + j, boundary_behavior)
            weight = kernel[i + mid][j + mid]
            result += pixel * weight

    return result


def correlate(
    image: ImageDict,
    kernel: List[List[float]],
    boundary_behavior: str
) -> ImageDict:
    """
    Correlate an image with a square kernel of any odd size.

    Parameters:
        image (ImageDict): Input image dictionary.
        kernel (List[List[float]]): Square kernel matrix.
        boundary_behavior (str): Edge handling strategy ("zero", "extend", "wrap").

    Returns:
        ImageDict: New image dictionary with correlated pixel values.
    """
    height = image["height"]
    width = image["width"]
    new_pixels: List[float] = [0.0] * (height * width)

    for row in range(height):
        for col in range(width):
            new_pixels[row * width + col] = apply_kernel_to_pixel(
                image, kernel, row, col, boundary_behavior
            )

    return {"height": height, "width": width, "pixels": new_pixels}


def round_and_clip_image(
    image: ImageDict
) -> ImageDict:
    """
    Round all pixel values to the nearest integer and clip to [0, 255].

    Parameters:
        image (ImageDict): Input image dictionary.

    Returns:
        ImageDict: New image dictionary with integer pixel values in range.
    """
    height = image["height"]
    width = image["width"]
    pixels = image["pixels"]

    new_pixels: List[int] = []
    for value in pixels:
        value_int = int(round(value))
        if value_int < 0:
            value_int = 0
        elif value_int > 255:
            value_int = 255
        new_pixels.append(value_int)

    return {"height": height, "width": width, "pixels": new_pixels}


def build_box_blurr_kernel(
    kernel_size: int
) -> List[List[float]]:
    """
    Build a square n×n box blur kernel.

    Each entry is 1/(n*n), so the sum of all entries equals 1.

    Parameters:
        kernel_size (int): Size of the kernel (odd recommended).

    Returns:
        List[List[float]]: n×n box blur kernel matrix.
    """
    value = 1.0 / (kernel_size * kernel_size)
    return [[value for _ in range(kernel_size)] for _ in range(kernel_size)]


def blurred(
    image: ImageDict,
    kernel_size: int
) -> ImageDict:
    """
    Apply a box blur to an image.

    Parameters:
        image (ImageDict): Input image dictionary.
        kernel_size (int): Size of the box blur kernel.

    Returns:
        ImageDict: New blurred image dictionary.
    """
    kernel = build_box_blurr_kernel(kernel_size)
    return round_and_clip_image(correlate(image, kernel, boundary_behavior="extend"))


def sharpened(
    image: ImageDict,
    kernel_size: int
) -> ImageDict:
    """
    Return a sharpened version of the input image using unsharp masking.

    Parameters:
        image (ImageDict): Input greyscale image.
        kernel_size (int): Size of the box blur kernel.

    Returns:
        ImageDict: New sharpened image dictionary.
    """
    box_blur_kernel = build_box_blurr_kernel(kernel_size)
    blurred_image = correlate(image, box_blur_kernel, boundary_behavior="extend")

    height = image["height"]
    width = image["width"]
    new_pixels: List[float] = [0.0] * (height * width)

    for row in range(height):
        for col in range(width):
            idx = row * width + col
            new_pixels[idx] = 2 * image["pixels"][idx] - blurred_image["pixels"][idx]

    return round_and_clip_image({
        "height": height,
        "width": width,
        "pixels": new_pixels
    })


def edges(
    image: ImageDict
) -> ImageDict:
    """
    Compute edge magnitude of a greyscale image using two convolution kernels.

    Parameters:
        image (ImageDict): Input greyscale image.

    Returns:
        ImageDict: Edge-detected image with pixel values rounded and clipped.
    """
    k1 = [[-1, -2, -1], [0, 0, 0], [1, 2, 1]]
    k2 = [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]

    o1 = correlate(image, k1, boundary_behavior="extend")
    o2 = correlate(image, k2, boundary_behavior="extend")

    height = image["height"]
    width = image["width"]
    new_pixels: List[float] = [0.0] * (height * width)

    for row in range(height):
        for col in range(width):
            idx = row * width + col
            o1_value = o1["pixels"][idx]
            o2_value = o2["pixels"][idx]
            new_pixels[idx] = math.sqrt(o1_value ** 2 + o2_value ** 2)

    return round_and_clip_image({
        "height": height,
        "width": width,
        "pixels": new_pixels
    })



# VARIOUS FILTERS


def split_color_image(
        color_image: ImageDict
) -> Tuple[ImageDict, ImageDict, ImageDict]:
    """
    Split a color image into its three greyscale channel images (red, green, and blue).

    Each output image retains the same height and width as the input, but its
    pixel list contains only one channel’s intensity values.

    Parameters
    ----------
    color_image : ImageDict
        A dictionary with keys:
        - "height": int
        - "width": int
        - "pixels": list[tuple[int, int, int]]
          Each pixel is a (R, G, B) tuple.

    Returns
    -------
    Tuple[ImageDict, ImageDict, ImageDict]
        A tuple of three greyscale images:
        (red_image, green_image, blue_image).
    """
    height = color_image["height"]
    width = color_image["width"]
    pixels = color_image["pixels"]

    red_pixels = [p[0] for p in pixels]
    green_pixels = [p[1] for p in pixels]
    blue_pixels = [p[2] for p in pixels]

    red_image = {"height": height, "width": width, "pixels": red_pixels}
    green_image = {"height": height, "width": width, "pixels": green_pixels}
    blue_image = {"height": height, "width": width, "pixels": blue_pixels}

    return red_image, green_image, blue_image


def combine_images(
        red: ImageDict,
        green: ImageDict,
        blue: ImageDict
) -> ImageDict:
    """
    Combine three greyscale images (red, green, and blue channels) into a single color image.

    All input images must have the same dimensions.

    Parameters
    ----------
    red, green, blue : ImageDict
        Greyscale image dictionaries with keys "height", "width", and "pixels".

    Returns
    -------
    ImageDict
        A color image dictionary with:
        - "height": int
        - "width": int
        - "pixels": list[tuple[int, int, int]]
    """
    height = red["height"]
    width = red["width"]

    red_pixels = red["pixels"]
    green_pixels = green["pixels"]
    blue_pixels = blue["pixels"]

    combined_pixels = [
        (red_pixels[i], green_pixels[i], blue_pixels[i])
        for i in range(height * width)
    ]

    return {
        "height": height,
        "width": width,
        "pixels": combined_pixels
    }


def color_filter_from_greyscale_filter(
        filt: Callable[[ImageDict], ImageDict]
) -> Callable[[ImageDict], ImageDict]:
    """
    Adapt a greyscale filter to work on color images.

    The returned function applies the provided greyscale filter independently
    to each color channel (red, green, and blue) and recombines the results.

    Parameters
    ----------
    filt : Callable[[ImageDict], ImageDict]
        A function that takes a greyscale image and returns a filtered greyscale image.

    Returns
    -------
    Callable[[ImageDict], ImageDict]
        A new function that applies the same filter to color images.
    """
    def apply_filter(color_image: ImageDict) -> ImageDict:
        red, green, blue = split_color_image(color_image)
        return combine_images(filt(red), filt(green), filt(blue))

    return apply_filter


def make_blur_filter(kernel_size: int) -> Callable[[ImageDict], ImageDict]:
    """
    Create a blur filter function with a given kernel size.

    The returned function applies a blur effect to an image using a
    convolutional blur of the specified kernel size.

    Parameters
    ----------
    kernel_size : int
        The size of the square blur kernel. Must be an odd positive integer
        (e.g., 3, 5, 7).

    Returns
    -------
    Callable[[ImageDict], ImageDict]
        A function that takes an image and returns a blurred version of it.

    Notes
    -----
    This function relies on an existing implementation of `blurred(image, kernel_size)`.
    """
    def blur_filter(image: ImageDict) -> ImageDict:
        return blurred(image, kernel_size)

    return blur_filter


def make_sharpen_filter(kernel_size: int) -> Callable[[ImageDict], ImageDict]:
    """
    Create a sharpen filter function with a given kernel size.

    The returned function applies a sharpening effect to an image using
    a convolutional sharpening kernel of the specified size.

    Parameters
    ----------
    kernel_size : int
        The size of the sharpening kernel. Must be an odd positive integer
        (e.g., 3, 5, 7).

    Returns
    -------
    Callable[[ImageDict], ImageDict]
        A function that takes an image and returns a sharpened version of it.

    Notes
    -----
    This function relies on an existing implementation of `sharpened(image, kernel_size)`.
    """
    def sharpen_filter(image: ImageDict) -> ImageDict:
        return sharpened(image, kernel_size)

    return sharpen_filter


def filter_cascade(
    filters: List[Callable[[ImageDict], ImageDict]]
) -> Callable[[ImageDict], ImageDict]:
    """
    Combine multiple image filters into a single sequential filter.

    The returned function applies each filter in order, passing the output
    of one as the input to the next.

    Parameters
    ----------
    filters : list[Callable[[ImageDict], ImageDict]]
        A list of image filter functions, each taking and returning an ImageDict.

    Returns
    -------
    Callable[[ImageDict], ImageDict]
        A new function that applies all given filters in sequence.

    Examples
    --------
    >>> blur_then_sharpen = filter_cascade([
    ...     make_blur_filter(3),
    ...     make_sharpen_filter(3)
    ... ])
    >>> result = blur_then_sharpen(image)
    """
    def apply_cascade(image: ImageDict) -> ImageDict:
        current = image
        for f in filters:
            current = f(current)
        return current

    return apply_cascade


# SEAM CARVING

# Main Seam Carving Implementation


def seam_carving(color_image: ImageDict, num_cols: int) -> ImageDict:
    """
    Remove columns from a color image using the seam carving technique.

    Starting from the input color image, iteratively:
    1. Convert the current image to greyscale.
    2. Compute the energy map.
    3. Compute the cumulative energy map (CEM).
    4. Find the minimum-energy vertical seam.
    5. Remove the seam from the current image.

    This process is repeated `num_cols` times.

    Parameters
    ----------
    color_image : ImageDict
        The original color image dictionary. Keys: 'height', 'width', 'pixels'.
    num_cols : int
        Number of vertical seams (columns) to remove.

    Returns
    -------
    ImageDict
        A new color image dictionary with `num_cols` columns removed.
        The original input image is not modified.
    """
    current_image = color_image

    for _ in range(num_cols):
        # Convert to greyscale for energy computation
        grey_image = greyscale_image_from_color_image(current_image)

        # Compute cumulative energy map
        energy = compute_energy(grey_image)
        cumulative_map = cumulative_energy_map(energy)

        # Find minimum-energy seam
        seam_indices = minimum_energy_seam(cumulative_map)

        # Remove seam to get new image
        current_image = image_without_seam(current_image, list(seam_indices))

    return current_image



# Optional Helper Functions for Seam Carving


def greyscale_image_from_color_image(color_image: ImageDict) -> ImageDict:
    """
    Given a color image, computes and returns a corresponding greyscale image.

    Returns a greyscale image dictionary without modifying the input image.
    """
    greyscale_image = {
        "height": color_image["height"],
        "width": color_image["width"],
        "pixels": [0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]
                   for p in color_image["pixels"]]
    }

    return round_and_clip_image(greyscale_image)


def compute_energy(grey_image: ImageDict) -> ImageDict:
    """
    Given a greyscale image, computes a measure of "energy" using the edges
    function from last week.

    Returns a greyscale image dictionary without modifying the input image.
    """
    return edges(grey_image)


def cumulative_energy_map(energy_image: ImageDict) -> ImageDict:
    """
    Compute the cumulative energy map (CEM) of a greyscale energy image.

    For each pixel, the cumulative energy is the pixel’s own energy plus the
    minimum cumulative energy of the three adjacent pixels in the row above
    (above-left, above, above-right).

    Parameters
    ----------
    energy_image : ImageDict
        A greyscale image dictionary with keys:
        - "height": int
        - "width": int
        - "pixels": list[float]

    Returns
    -------
    ImageDict
        A new image dictionary with the same dimensions as the input, where
        each pixel value represents the cumulative energy up to that point.
        Values are not necessarily in the range [0, 255].
    """
    height = energy_image["height"]
    width = energy_image["width"]
    pixels = energy_image["pixels"]

    cumulative = []  # flat list of cumulative energies

    for row in range(height):
        for col in range(width):
            idx = row * width + col
            energy = pixels[idx]

            if row == 0:
                # First row: cumulative energy equals the pixel's own energy
                cumulative.append(energy)
            else:
                # Gather valid cumulative energies from the three pixels above
                prev_row_energies = [
                    cumulative[(row - 1) * width + col + dc]
                    for dc in (-1, 0, 1)
                    if 0 <= col + dc < width
                ]
                # Current pixel’s energy + minimum of adjacent upper energies
                cumulative.append(energy + min(prev_row_energies))

    return {"height": height, "width": width, "pixels": cumulative}


from typing import Set

def minimum_energy_seam(cem: ImageDict) -> Set[int]:
    """
    Given a cumulative energy map (cem) dictionary, compute a set of flat indices
    into 'pixels' that correspond to pixels in the minimum-energy seam.

    Parameters
    ----------
    cem : ImageDict
        Dictionary with keys 'height', 'width', 'pixels' representing the cumulative
        energy map.

    Returns
    -------
    Set[int]
        A set of flat indices corresponding to the minimum-energy seam pixels.
    """
    height = cem["height"]
    width = cem["width"]
    energies = cem["pixels"]

    # Start from the bottom row
    last_row = energies[(height - 1) * width:]
    start_col = last_row.index(min(last_row))
    indices = set()
    indices.add((height - 1) * width + start_col)

    col = start_col
    for row in range(height - 1, 0, -1):
        # Determine valid neighboring columns in the previous row
        neighbors = [
            (col + dc, energies[(row - 1) * width + col + dc])
            for dc in (-1, 0, 1)
            if 0 <= col + dc < width
        ]
        # Choose the neighbor with minimum energy (leftmost in case of tie)
        col, _ = min(neighbors, key=lambda x: x[1])
        indices.add((row - 1) * width + col)

    return indices



def image_without_seam(color_image: ImageDict, seam: List[int]) -> ImageDict:
    """
    Given a color image and a set of seam indices to be removed from the image,
    return a new image that contains all the pixels from the original image
    except those corresponding to the locations in the given seam. Does not
    modify the input image.
    """
    height = color_image["height"]
    width = color_image["width"]
    pixels = color_image["pixels"]

    return {
        "height": height,
        "width": width - 1,
        "pixels": [p for idx, p in enumerate(pixels) if idx not in seam]
    }


# HELPER FUNCTIONS FOR DISPLAYING, LOADING, AND SAVING IMAGES

def print_greyscale_values(image):
    """
    Given a greyscale image dictionary, prints a string representation of the
    image pixel values to the terminal. This function may be helpful for
    manually testing and debugging tiny image examples.

    Note that pixel values that are floats will be rounded to the nearest int.
    """
    out = f"Greyscale image with {image['height']} rows"
    out += f" and {image['width']} columns:\n "
    space_sizes = {}
    space_vals = []

    col = 0
    for pixel in image["pixels"]:
        val = str(round(pixel))
        space_vals.append((col, val))
        space_sizes[col] = max(len(val), space_sizes.get(col, 2))
        if col == image["width"] - 1:
            col = 0
        else:
            col += 1

    for (col, val) in space_vals:
        out += f"{val.center(space_sizes[col])} "
        if col == image["width"]-1:
            out += "\n "
    print(out)


def print_color_values(image):
    """
    Given a color image dictionary, prints a string representation of the
    image pixel values to the terminal. This function may be helpful for
    manually testing and debugging tiny image examples.

    Note that RGB values will be rounded to the nearest int.
    """
    out = f"Color image with {image['height']} rows"
    out += f" and {image['width']} columns:\n"
    space_sizes = {}
    space_vals = []

    col = 0
    for pixel in image["pixels"]:
        for color in range(3):
            val = str(round(pixel[color]))
            space_vals.append((col, color, val))
            space_sizes[(col, color)] = max(len(val), space_sizes.get((col, color), 0))
        if col == image["width"] - 1:
            col = 0
        else:
            col += 1

    for (col, color, val) in space_vals:
        space_val = val.center(space_sizes[(col, color)])
        if color == 0:
            out += f" ({space_val}"
        elif color == 1:
            out += f" {space_val} "
        else:
            out += f"{space_val})"
        if col == image["width"]-1 and color == 2:
            out += "\n"
    print(out)


def load_color_image(filename):
    """
    Loads a color image from the given file and returns a dictionary
    representing that image.

    Invoked as, for example:
       i = load_color_image('test_images/cat.png')
    """
    with open(filename, "rb") as img_handle:
        img = Image.open(img_handle)
        img = img.convert("RGB")  # in case we were given a greyscale image
        img_data = img.getdata()
        pixels = list(img_data)
        width, height = img.size
        return {"height": height, "width": width, "pixels": pixels}


def save_color_image(image, filename, mode="PNG"):
    """
    Saves the given color image to disk or to a file-like object.  If filename
    is given as a string, the file type will be inferred from the given name.
    If filename is given as a file-like object, the file type will be
    determined by the 'mode' parameter.
    """
    # make folders if they do not exist
    directory = os.path.realpath(os.path.dirname(filename))
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

    # save image in folder specified (by default the current folder)
    out = Image.new(mode="RGB", size=(image["width"], image["height"]))
    out.putdata(image["pixels"])
    if isinstance(filename, str):
        out.save(filename)
    else:
        out.save(filename, mode)
    out.close()


def load_greyscale_image(filename):
    """
    Loads an image from the given file and returns an instance of this class
    representing that image.  This also performs conversion to greyscale.

    Invoked as, for example:
       i = load_greyscale_image('test_images/cat.png')
    """
    with open(filename, "rb") as img_handle:
        img = Image.open(img_handle)
        img_data = img.getdata()
        if img.mode.startswith("RGB"):
            pixels = [
                round(0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]) for p in img_data
            ]
        elif img.mode == "LA":
            pixels = [p[0] for p in img_data]
        elif img.mode == "L":
            pixels = list(img_data)
        else:
            raise ValueError(f"Unsupported image mode: {img.mode}")
        width, height = img.size
        return {"height": height, "width": width, "pixels": pixels}


def save_greyscale_image(image, filename, mode="PNG"):
    """
    Saves the given image to disk or to a file-like object.  If filename is
    given as a string, the file type will be inferred from the given name.  If
    filename is given as a file-like object, the file type will be determined
    by the 'mode' parameter.
    """
    # make folders if they do not exist
    directory = os.path.realpath(os.path.dirname(filename))
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

    # save image in folder specified (by default the current folder)
    out = Image.new(mode="L", size=(image["width"], image["height"]))
    out.putdata(image["pixels"])
    if isinstance(filename, str):
        out.save(filename)
    else:
        out.save(filename, mode)
    out.close()



if __name__ == "__main__":
    # code in this block will only be run when you explicitly run your script,
    # and not when the tests are being run.  this is a good place for
    # generating images, etc.
    # if we have a greyscale filter called inverted that inverts a greyscale
    # image...

    filter1 = color_filter_from_greyscale_filter(edges)
    filter2 = color_filter_from_greyscale_filter(make_blur_filter(5))
    filt = filter_cascade([filter1, filter1, filter2, filter1])

    save_color_image(filt(load_color_image("test_images/frog.png")),
                     "test_images/frog_cascade.png")
