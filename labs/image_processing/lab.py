#!/usr/bin/env python3

"""
6.101 Lab:
Image Processing
"""

import os
import math
from typing import Callable, Dict, List, Union
from PIL import Image

# Type alias for our image dictionary
ImageDict = Dict[str, Union[int, List[float]]]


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

def print_greyscale_values(
    image: ImageDict
) -> None:
    """
    Print a string representation of the greyscale image pixel values.
    """
    out = (f"Greyscale image with {image['height']} rows and {image['width']} "
           f"columns:\n ")
    space_sizes: Dict[int, int] = {}
    space_vals: List[tuple] = []

    col = 0
    for pixel in image["pixels"]:
        val = str(round(pixel))
        space_vals.append((col, val))
        space_sizes[col] = max(len(val), space_sizes.get(col, 2))
        if col == image["width"] - 1:
            col = 0
        else:
            col += 1

    for col, val in space_vals:
        out += f"{val.center(space_sizes[col])} "
        if col == image["width"] - 1:
            out += "\n "
    print(out)


def load_greyscale_image(
    filename: str
) -> ImageDict:
    """
    Load an image from disk and convert to greyscale dictionary format.

    Parameters:
        filename (str): Path to image file.

    Returns:
        ImageDict: Greyscale image dictionary.
    """
    with open(filename, "rb") as img_handle:
        img = Image.open(img_handle)
        img_data = img.getdata()
        if img.mode.startswith("RGB"):
            pixels = [round(.299 * p[0] + .587 * p[1] + .114 * p[2]) for p in img_data]
        elif img.mode == "LA":
            pixels = [p[0] for p in img_data]
        elif img.mode == "L":
            pixels = list(img_data)
        else:
            raise ValueError(f"Unsupported image mode: {img.mode}")
        width, height = img.size
        return {"height": height, "width": width, "pixels": pixels}


def save_greyscale_image(
    image: ImageDict,
    filename: str,
    mode: str = "PNG"
) -> None:
    """
    Save an image dictionary to disk as a greyscale image.

    Parameters:
        image (ImageDict): Image dictionary to save.
        filename (str): Path to save the image file.
        mode (str): Image mode for PIL (default "PNG").
    """
    directory = os.path.realpath(os.path.dirname(filename))
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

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

    # image = load_greyscale_image("test_images/pigbird.png")
    # kernel = [
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    # ]
    #
    # save_greyscale_image(correlate(image, kernel, "zero"), "zero_pigbird.png")
    # save_greyscale_image(correlate(image, kernel, "extend"), "extend_pigbird.png")
    # save_greyscale_image(correlate(image, kernel, "wrap"), "wrap_pigbird.png")

    # image = load_greyscale_image("test_images/cat.png")
    # save_greyscale_image(blurred(image, 13), "test_images/blurred_cat.png")

    # image = load_greyscale_image("test_images/python.png")
    # save_greyscale_image(sharpened(image, 11), "test_images/sharpened_python.png")

    # image = load_greyscale_image("test_images/python.png")
    # save_greyscale_image(edges(image), "test_images/edges_python.png")
    pass
