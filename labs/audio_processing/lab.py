"""
6.101 Lab:
Audio Processing
"""

import os
import wave
import struct
# import typing  # optional import
# import pprint  # optional import

# No additional imports allowed!


def backwards(sound):
    """
    Returns a new sound containing the samples of the original in reverse
    order, without modifying the input sound.

    Args:
        sound: a dictionary representing the original mono sound

    Returns:
        A new mono sound dictionary with the samples in reversed order
    """
    return {
            "rate" : sound["rate"],
            "samples" : sound["samples"][::-1],
            }

def mix(sound1: dict, sound2: dict, p: float) -> dict | None:
    """
    Mix two mono audio signals with a given proportion.

    This function creates a new mono sound dictionary by linearly mixing
    the samples of `sound1` and `sound2` according to the mixing parameter `p`.

    Args:
        sound1 (dict): First mono sound, with keys:
            - "rate" (int): Sampling rate in Hz.
            - "samples" (list[float]): List of amplitude samples.
        sound2 (dict): Second mono sound, same structure as `sound1`.
        p (float): Mixing ratio, where 0.0 ≤ p ≤ 1.0.
            - p = 1.0 → output is identical to `sound1`
            - p = 0.0 → output is identical to `sound2`

    Returns:
        dict | None:
            A new mono sound dictionary:
            {
                "rate": int,       # same as input rate
                "samples": list[float]
            }

            Returns None if:
            - Either sound lacks required keys.
            - Sampling rates differ.
            - `p` is outside the [0, 1] range.

    Example:
        >>> s1 = {"rate": 44100, "samples": [0.1, 0.2, 0.3]}
        >>> s2 = {"rate": 44100, "samples": [0.3, 0.2, 0.1]}
        >>> mix(s1, s2, 0.5)
        {'rate': 44100, 'samples': [0.2, 0.2, 0.2]}
    """
    # Validate input structure
    required_keys = {"rate", "samples"}
    if not (required_keys <= sound1.keys() and required_keys <= sound2.keys()):
        return None

    # Validate rates and mixing parameter
    if sound1["rate"] != sound2["rate"] or not 0.0 <= p <= 1.0:
        return None

    # Mix up to the shortest sound length
    mix_length = min(len(sound1["samples"]), len(sound2["samples"]))
    mix_samples = [
        p * s1 + (1 - p) * s2
        for s1, s2 in zip(sound1["samples"][:mix_length],
                          sound2["samples"][:mix_length])
    ]

    return {"rate": sound1["rate"], "samples": mix_samples}

def echo(sound: dict, num_echoes: int, delay: float, scale: float) -> dict:
    """
    Applies an echo effect to a mono sound signal.

    This function simulates echoes by adding one or more scaled-down and delayed
    copies of the original sound to itself. Each subsequent echo is both quieter
    (scaled by `scale ** n`) and starts later (delayed by `n * delay` seconds).

    Args:
        sound (dict): A dictionary representing the original mono sound.
            Must contain:
              - 'rate' (int): Sampling rate in Hz.
              - 'samples' (list[float] or list[int]): List of amplitude samples.
        num_echoes (int): Number of echo copies to add (must be >= 1).
        delay (float): Time delay (in seconds) between each echo (must be >= 0).
        scale (float): Scaling factor applied to each successive echo
            (e.g., 0.5 halves the volume per echo).

    Returns:
        dict: A new sound dictionary with:
            - 'rate': same sampling rate as input.
            - 'samples': list of floats containing the mixed signal.

        The output length is extended by `num_echoes * delay * rate` samples to
        ensure all echoes are included.

    Raises:
        ValueError: If input parameters are invalid (e.g. negative delay or scale).

    Example:
        >>> s = {'rate': 8, 'samples': [1, 2, 3, 4, 5]}
        >>> echo(s, 2, 0.4, 0.2)['samples']
        [1, 2, 3, 4.2, 5.4, 0.6, 0.84, 1.08, 0.12, 0.16, 0.2]
    """
    rate = sound.get("rate")
    samples = sound.get("samples")

    if rate is None or samples is None:
        raise ValueError("Sound dictionary must contain 'rate' and 'samples'.")
    if delay < 0 or scale < 0:
        raise ValueError("Both delay and scale must be non-negative.")

    sample_delay = round(delay * rate)
    n_samples = len(samples)
    total_length = n_samples + num_echoes * sample_delay
    new_samples = [0.0] * total_length

    # Add original samples
    for i in range(n_samples):
        new_samples[i] = samples[i]

    # Add echoes
    for echo_i in range(1, num_echoes + 1):
        echo_scale = scale ** echo_i
        offset = echo_i * sample_delay
        for i in range(n_samples):
            new_samples[offset + i] += samples[i] * echo_scale

    return {"rate": rate, "samples": new_samples}


def pan(sound: dict) -> dict:
    """
    Gradually pans a stereo sound from left to right.

    This function applies a linear panning effect across the duration of a stereo sound:
    - At the beginning, the left channel is strongest and the right is weakest.
    - At the end, the right channel is strongest and the left is weakest.
    - The balance transitions smoothly across all samples.

    Args:
        sound: A dictionary representing a stereo sound.
            Must contain:
              - 'rate': The sampling rate in Hz (int).
              - 'left': A list of amplitude samples for the left channel.
              - 'right': A list of amplitude samples for the right channel.

    Returns:
        A new stereo sound dictionary with the same sampling rate and
        adjusted left/right samples after applying the panning effect.

    Raises:
        ValueError: If the input dictionary is missing required keys or
                    the channels have different lengths.

    Example:
        >>> s = {"rate": 8, "left": [1, 2, 3, 4], "right": [1, 2, 3, 4]}
        >>> pan(s)
        {'rate': 8,
         'left': [1.0, 1.3333333333333333, 1.0, 0.0],
         'right': [0.0, 0.6666666666666666, 2.0, 4.0]}
    """
    rate = sound.get("rate")
    left = sound.get("left")
    right = sound.get("right")

    # Validation
    if not isinstance(rate, int):
        raise ValueError("Sound dictionary must contain an integer 'rate'.")
    if not isinstance(left, list) or not isinstance(right, list):
        raise ValueError("Sound dictionary must contain 'left' and 'right' lists.")
    if len(left) != len(right):
        raise ValueError("Left and right channels must have the same number of "
                         "samples.")

    n_samples = len(left)
    new_left = []
    new_right = []

    for i in range(n_samples):
        # pan_ratio goes from 0 (fully left) to 1 (fully right)
        pan_ratio = i / (n_samples - 1)
        new_left.append(left[i] * (1 - pan_ratio))
        new_right.append(right[i] * pan_ratio)

    return {"rate": rate, "left": new_left, "right": new_right}

def remove_vocals(sound: dict) -> dict:
    """
    Removes vocals (center-panned content) from a stereo sound.

    This function performs simple center channel cancellation by subtracting
    the right channel from the left channel. In most stereo mixes, vocals are
    placed equally in both channels (center), so this subtraction removes or
    greatly reduces them, leaving mostly side (stereo) content.

    Args:
        sound: A dictionary representing a stereo sound.
            Must contain:
              - 'rate': Sampling rate in Hz (int).
              - 'left': List of amplitude samples for the left channel.
              - 'right': List of amplitude samples for the right channel.

    Returns:
        A new mono sound dictionary with:
            - 'rate': The same sampling rate as input.
            - 'samples': A list of floats representing the result of
              left - right subtraction.

    Raises:
        ValueError: If input is missing required keys or the two channels
                    have different lengths.

    Example:
        >>> s = {"rate": 8, "left": [1, 2, 3], "right": [1, 1, 1]}
        >>> remove_vocals(s)
        {'rate': 8, 'samples': [0, 1, 2]}
    """
    rate = sound.get("rate")
    left = sound.get("left")
    right = sound.get("right")

    # Validate input
    if not isinstance(rate, int):
        raise ValueError("Sound dictionary must contain an integer 'rate'.")
    if not isinstance(left, list) or not isinstance(right, list):
        raise ValueError("Sound dictionary must contain 'left' and 'right' lists.")
    if len(left) != len(right):
        raise ValueError("Left and right channels must have the same number of "
                         "samples.")

    n_samples = len(left)

    # Compute left - right (center cancellation)
    new_samples = [left[i] - right[i] for i in range(n_samples)]

    return {"rate": rate, "samples": new_samples}


# below are helper functions for converting back-and-forth between WAV files
# and our internal dictionary representation for sounds


def load_wav(filename, stereo=False):
    """
    Given the filename of a WAV file, load the data from that file and return a
    Python dictionary representing that sound
    """
    file = wave.open(filename, "r")
    chan, bd, sr, count, _, _ = file.getparams()

    assert bd == 2, "only 16-bit WAV files are supported"

    out = {"rate": sr}

    if stereo:
        left = []
        right = []
        for _ in range(count):
            frame = file.readframes(1)
            if chan == 2:
                left.append(struct.unpack("<h", frame[:2])[0])
                right.append(struct.unpack("<h", frame[2:])[0])
            else:
                datum = struct.unpack("<h", frame)[0]
                left.append(datum)
                right.append(datum)

    if stereo:
        out["left"] = [i / (2**15) for i in left]
        out["right"] = [i / (2**15) for i in right]
    else:
        samples = []
        for _ in range(count):
            frame = file.readframes(1)
            if chan == 2:
                left = struct.unpack("<h", frame[:2])[0]
                right = struct.unpack("<h", frame[2:])[0]
                samples.append((left + right) / 2)
            else:
                datum = struct.unpack("<h", frame)[0]
                samples.append(datum)

        out["samples"] = [i / (2**15) for i in samples]

    return out


def write_wav(sound, filename):
    """
    Given a dictionary representing a sound, and a filename, convert the given
    sound into WAV format and save it as a file with the given filename (which
    can then be opened by most audio players)
    """
    # make folders if they do not exist
    directory = os.path.realpath(os.path.dirname(filename))
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

    outfile = wave.open(filename, "w")

    if "samples" in sound:
        # mono file
        outfile.setparams((1, 2, sound["rate"], 0, "NONE", "not compressed"))
        out = [int(max(-1, min(1, v)) * (2**15 - 1)) for v in sound["samples"]]
    else:
        # stereo
        outfile.setparams((2, 2, sound["rate"], 0, "NONE", "not compressed"))
        out = []
        for left, right in zip(sound["left"], sound["right"]):
            left = int(max(-1, min(1, left)) * (2**15 - 1))
            right = int(max(-1, min(1, right)) * (2**15 - 1))
            out.append(left)
            out.append(right)

    outfile.writeframes(b"".join(struct.pack("<h", frame) for frame in out))
    outfile.close()


if __name__ == "__main__":
    # code in this block will only be run when you explicitly run your script,
    # and not when the tests are being run.  this is a good place to put your
    # code for generating and saving sounds, or any other code you write for
    # testing, etc.

    # here is an example of loading a file (note that this is specified as
    # sounds/hello.wav, rather than just as hello.wav, to account for the
    # sound files being in a different directory than this file)
    # hello = load_wav("sounds/crash.wav")
    # write_wav(backwards(hello), "crash_reversed.wav")
    s = {
        "rate": 8,
        "samples": [1, 2, 3, 4, 5],
    }
    echo(s, 2, 0.4, 0.2)
