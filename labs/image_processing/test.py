#!/usr/bin/env python3

import os
import pickle
import hashlib

import lab
import pytest

TEST_DIRECTORY = os.path.dirname(__file__)


def object_hash(x):
    return hashlib.sha512(pickle.dumps(x)).hexdigest()


def compare_images(result, expected):
    assert set(result.keys()) == {'height', 'width', 'pixels'}, f'Incorrect keys in dictionary'
    assert result['height'] == expected['height'], 'Heights must match'
    assert result['width'] == expected['width'], 'Widths must match'
    assert len(result['pixels']) == result['height']*result['width'], f"Incorrect number of pixels, exp_image {result['height']*result['width']}"
    num_incorrect_val = 0
    first_incorrect_val = None
    num_bad_type = 0
    first_bad_type = None
    num_bad_range = 0
    first_bad_range = None

    row, col = 0, 0
    correct_image = True
    for index, (res, exp) in enumerate(zip(result['pixels'], expected['pixels'])):
        if not isinstance(res, int):
            correct_image = False
            num_bad_type += 1
            if not first_bad_type:
                first_bad_type = f'Pixels must all be integers!'
                first_bad_type += f'\nPixel had value {res} at index {index} (row {row}, col {col}).'
        if res < 0 or res > 255:
            num_bad_range += 1
            correct_image = False
            if not first_bad_range:
                first_bad_range = f'Pixels must all be in the range from [0, 255]!'
                first_bad_range += f'\nPixel had value {res} at index {index} (row {row}, col {col}).'
        if res != exp:
            correct_image = False
            num_incorrect_val += 1
            if not first_incorrect_val:
                first_incorrect_val = f'Pixels must match'
                first_incorrect_val += f'\nPixel had value {res} but exp_image {exp} at index {index} (row {row}, col {col}).'

        if col + 1 == result["width"]:
            col = 0
            row += 1
        else:
            col += 1

    msg = "Image is correct!"
    if first_bad_type:
        msg = first_bad_type + f"\n{num_bad_type} pixel{'s'*int(num_bad_type>1)} had this problem."
    elif first_bad_range:
        msg = first_bad_range + f"\n{num_bad_range} pixel{'s'*int(num_bad_range>1)} had this problem."
    elif first_incorrect_val:
        msg = first_incorrect_val + f"\n{num_incorrect_val} pixel{'s'*int(num_incorrect_val>1)} had incorrect value{'s'*int(num_incorrect_val>1)}."

    assert correct_image, msg


def test_load():
    result_image = lab.load_greyscale_image(os.path.join(TEST_DIRECTORY, 'test_images', 'centered_pixel.png'))
    exp_image = {
        'height': 11,
        'width': 11,
        'pixels': [0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0, 255, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0,
                   0, 0, 0, 0, 0,   0, 0, 0, 0, 0, 0],
    }
    compare_images(result_image, exp_image)


def test_inverted_1():
    input_fname = os.path.join(TEST_DIRECTORY, 'test_images', 'centered_pixel.png')
    input_image = lab.load_greyscale_image(input_fname)
    input_hash = object_hash(input_image)
    result_image = lab.inverted(input_image)
    exp_image = {
        'height': 11,
        'width': 11,
        'pixels': [255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255,   0, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
                   255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255],
    }
    compare_images(result_image, exp_image)
    assert object_hash(input_image) == input_hash, 'Be careful not to modify the original image!'


def test_inverted_2():
    image = {
        'height': 1,
        'width': 4,
        'pixels': [27, 80, 147, 197]
    }
    result_image = lab.inverted(image)
    exp_image = {
        'height': 1,
        'width': 4,
        'pixels': [228, 175, 108, 58]
    }
    compare_images(result_image, exp_image)

def sample_image():
    # Simple 3×3 image with unique pixel values for easy verification
    return {
        "width": 3,
        "height": 3,
        "pixels": [
            1, 2, 3,
            4, 5, 6,
            7, 8, 9
        ],
    }


def test_in_bounds_access():
    assert lab.get_pixel(sample_image(), 0, 0) == 1
    assert lab.get_pixel(sample_image(), 1, 1) == 5
    assert lab.get_pixel(sample_image(), 2, 2) == 9


def test_bounds_effects_zero_strategy_out_of_bounds():
    # Outside top-left
    assert lab.get_pixel(sample_image(), -1, -1, "zero") == 0
    # Outside bottom-right
    assert lab.get_pixel(sample_image(), 3, 3, "zero") == 0


def test_bounds_effects_strategy_top_left():
    # Above and to the left → clamp to (0,0)
    assert lab.get_pixel(sample_image(), -1, -1, "extend") == 1


def test_bounds_effects_strategy_bottom_right():
    # Below and to the right → clamp to (2,2)
    assert lab.get_pixel(sample_image(), 3, 3, "extend") == 9


def test_bounds_effects_strategy_mixed_edges():
    # Above → clamp row to 0
    assert lab.get_pixel(sample_image(), -1, 1, "extend") == 2
    # Right of image → clamp col to 2
    assert lab.get_pixel(sample_image(), 1, 3, "extend") == 6


def test_bounds_effects_strategy():
    # Above → wraps to last row
    assert lab.get_pixel(sample_image(), -1, 1, "wrap") == 8
    # Right of image → wraps to first column
    assert lab.get_pixel(sample_image(), 1, 3, "wrap") == 4
    # Bottom-right beyond → wraps both directions
    assert lab.get_pixel(sample_image(), 3, 3, "wrap") == 1


def test_bounds_effect_invalid_strategy():
    with pytest.raises(ValueError):
        lab.get_pixel(sample_image(), -1, -1, "mirror")

def sample_image_float():
    # 3x3 image with a mix of floats, negatives, and >255 values
    return {
        "width": 3,
        "height": 3,
        "pixels": [
            0.4, 2.6, 255.2,
            -5.1, 128.7, 300.0,
            127.5, 200.3, 254.8
        ],
    }

def test_rounding_clipping_basic():
    image = sample_image_float()
    result = lab.round_and_clip_image(image)

    expected = {
        "width": 3,
        "height": 3,
        "pixels": [
            0, 3, 255,     # 0.4 → 0, 2.6 → 3, 255.2 → 255
            0, 129, 255,   # -5.1 → 0, 128.7 → 129, 300 → 255
            128, 200, 255  # 127.5 → 128, 200.3 → 200, 254.8 → 255
        ],
    }
    compare_images(result, expected)


def test_rounding_clipping_input_not_mutated():
    image = sample_image_float()
    original_pixels = image["pixels"][:]
    lab.round_and_clip_image(image)
    # Ensure the original pixels remain unchanged
    assert image["pixels"] == original_pixels


def test_rounding_clipping_rounding_behavior():
    # Check proper rounding for .5 values
    image = {
        "width": 2,
        "height": 2,
        "pixels": [0.5, 1.5, 2.5, 3.5]
    }
    result = lab.round_and_clip_image(image)
    expected = {
        "width": 2,
        "height": 2,
        "pixels": [0, 2, 2, 4]  # Python rounds .5 to nearest even integer
    }
    compare_images(result, expected)


def test_rounding_clipping_clipping_behavior():
    # Check clipping of negative and over-255 values
    image = {
        "width": 2,
        "height": 2,
        "pixels": [-10, 260, 0, 255]
    }
    result = lab.round_and_clip_image(image)
    expected = {
        "width": 2,
        "height": 2,
        "pixels": [0, 255, 0, 255]
    }
    compare_images(result, expected)


@pytest.mark.parametrize("fname", ['mushroom', 'twocats', 'chess'])
def test_inverted_images(fname):
    input_fname = os.path.join(TEST_DIRECTORY, 'test_images', '%s.png' % fname)
    exp_fname = os.path.join(TEST_DIRECTORY, 'test_results', '%s_invert.png' % fname)
    input_image = lab.load_greyscale_image(input_fname)
    input_hash = object_hash(input_image)
    result_image = lab.inverted(input_image)
    exp_image = lab.load_greyscale_image(exp_fname)
    compare_images(result_image, exp_image)
    assert object_hash(input_image) == input_hash, "Be careful not to modify the original image!"


@pytest.mark.parametrize("kernsize", [1, 3, 7])
@pytest.mark.parametrize("fname", ['mushroom', 'twocats', 'chess'])
def test_blurred_images(kernsize, fname):
    input_fname = os.path.join(TEST_DIRECTORY, 'test_images', '%s.png' % fname)
    exp_fname = os.path.join(TEST_DIRECTORY, 'test_results', '%s_blur_%02d.png' % (fname, kernsize))
    input_image = lab.load_greyscale_image(input_fname)
    input_hash = object_hash(input_image)
    result_image = lab.blurred(input_image, kernsize)
    exp_image = lab.load_greyscale_image(exp_fname)
    compare_images(result_image, exp_image)
    assert object_hash(input_image) == input_hash, "Be careful not to modify the original image!"

def test_blurred_black_image():
    # 6x5 black image
    image = {
        "width": 6,
        "height": 5,
        "pixels": [0] * (6 * 5)
    }

    # Kernel sizes to test
    kernels = [3, 5]

    for ksize in kernels:
        kernel = lab.build_box_blurr_kernel(ksize)
        result = lab.correlate(image, kernel, "extend")
        # Round/clamp to integers
        result = lab.round_and_clip_image(result)
        # The output should be identical to the input (all zeros)
        expected = image
        compare_images(result, expected)


def test_blurred_centered_pixel():
    # 5x5 image with a single white pixel in the center
    image = {
        "width": 5,
        "height": 5,
        "pixels": [
            0, 0, 0, 0, 0,
            0, 0, 0, 0, 0,
            0, 0, 255, 0, 0,
            0, 0, 0, 0, 0,
            0, 0, 0, 0, 0
        ]
    }

    # Test with 3x3 kernel
    kernel3 = lab.build_box_blurr_kernel(3)
    result3 = lab.correlate(image, kernel3, "zero")
    result3 = lab.round_and_clip_image(result3)  # round to integers
    expected3_pixels = [
        0, 0, 0, 0, 0,
        0, 28, 28, 28, 0,
        0, 28, 28, 28, 0,
        0, 28, 28, 28, 0,
        0, 0, 0, 0, 0
    ]
    expected3 = {"width": 5, "height": 5, "pixels": expected3_pixels}
    compare_images(result3, expected3)

    # Test with 5x5 kernel
    kernel5 = lab.build_box_blurr_kernel(5)
    result5 = lab.correlate(image, kernel5, "zero")
    result5 = lab.round_and_clip_image(result5)  # round to integers
    expected5_pixels = [
        10, 10, 10, 10, 10,
        10, 10, 10, 10, 10,
        10, 10, 10, 10, 10,
        10, 10, 10, 10, 10,
        10, 10, 10, 10, 10
    ]
    expected5 = {"width": 5, "height": 5, "pixels": expected5_pixels}
    compare_images(result5, expected5)




@pytest.mark.parametrize("kernsize", [1, 3, 9])
@pytest.mark.parametrize("fname", ['mushroom', 'twocats', 'chess'])
def test_sharpened_images(kernsize, fname):
    input_fname = os.path.join(TEST_DIRECTORY, 'test_images', '%s.png' % fname)
    exp_fname = os.path.join(TEST_DIRECTORY, 'test_results', '%s_sharp_%02d.png' % (fname, kernsize))
    input_image = lab.load_greyscale_image(input_fname)
    input_hash = object_hash(input_image)
    result_image = lab.sharpened(input_image, kernsize)
    exp_image = lab.load_greyscale_image(exp_fname)
    compare_images(result_image, exp_image)
    assert object_hash(input_image) == input_hash, "Be careful not to modify the original image!"


@pytest.mark.parametrize("fname", ['mushroom', 'twocats', 'chess'])
def test_edges_images(fname):
    input_fname = os.path.join(TEST_DIRECTORY, 'test_images', '%s.png' % fname)
    exp_fname = os.path.join(TEST_DIRECTORY, 'test_results', '%s_edges.png' % fname)
    input_image = lab.load_greyscale_image(input_fname)
    input_hash = object_hash(input_image)
    result_image = lab.edges(input_image)
    exp_image = lab.load_greyscale_image(exp_fname)
    compare_images(result_image, exp_image)
    assert object_hash(input_image) == input_hash, "Be careful not to modify the original image!"

def test_edges_centered_pixel():
    # 5x5 image with a single white pixel in the center
    image = {
        "width": 5,
        "height": 5,
        "pixels": [
            0, 0, 0, 0, 0,
            0, 0, 0, 0, 0,
            0, 0, 255, 0, 0,
            0, 0, 0, 0, 0,
            0, 0, 0, 0, 0
        ]
    }

    # Run edge detection
    result = lab.edges(image)

    # Expected output: black image with a ring of 8 white pixels around the center
    expected_pixels = [
        0,   0,   0,   0,   0,
        0, 255, 255, 255,   0,
        0, 255,   0, 255,   0,
        0, 255, 255, 255,   0,
        0,   0,   0,   0,   0
    ]
    expected = {"width": 5, "height": 5, "pixels": expected_pixels}

    compare_images(result, expected)

