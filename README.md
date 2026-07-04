# Video to ASCII converter

A high-performance Python script that converts standard video files into ASCII art animations while strictly preserving the original video resolution and aspect ratio.

By leveraging **NumPy** for vectorized matrix operations and character tile caching, this converter achieves blazing-fast rendering speeds, making it significantly faster than traditional loop-based ASCII converters.

## Features

* **Original Resolution Preservation:** The output video will have the exact same dimensions (width and height) as your input video.

* **Ultra-Fast Processing:** Uses NumPy vectorization and pre-rendered character tiles to avoid slow pixel-by-pixel loops.

* **Color and B&W Modes:** Render your ASCII art in classic black and white terminal style, or map the original video colors onto the text.

* **Color Boosting:** ASCII text inherently leaves a lot of black background space, which can make colored output look dark. The built-in `-cb` (Color Boost) multiplier easily fixes this by enhancing pixel brightness.

* **Adjustable Density:** Change the font scale (`-fs`) to control the size of the characters and the overall detail level of the ASCII grid.

* **Multiple Palettes:** Choose between a standard palette for high contrast, or a detailed palette for smoother shading gradients.

## Requirements

You need Python 3.x installed along with the following libraries:

* `opencv-python`

* `numpy`

* `imageio[ffmpeg,pyav]>=2.37.3`

### Installation

Install the required dependencies using pip:

```bash
pip install -r requirements.txt
```

Or install required dependencies using uv:

```bash
uv sync
```

## Usage

Run the script from the command line by providing the path to your input video and any desired optional arguments.

Basic syntax

```bash
python ascii_video.py <input_path> [options]
```
Or
```bash
uv run video-to-ascii.py <input_path> [options]
```

## Options

|Argument|Short|Default|Description|
|---|---|---|---|
|`input_path`|-|-|(Required) The path to your source video file|
|`--palette`|`-p`|`standard`|Character palette to use. Choices: `standard` or `detailed`
|`--color`|`-c`|`bw`|Output color mode. Choices: `color` or `bw` (Black & White)|
|`--output`|`-o`|`auto`|Path to save the resulting video. Defaults to `[input_filename]_ascii.mp4`|
|`--font-scale`|`-fs`|`0.3`|The size of the text. Smaller values mean smaller characters and higher detail|
|`--color-boost`|`-cb`|`1.5`|Brightness multiplier for color mode to compensate for the dark background|

## Examples

1. Basic Black and White Conversion (Default Settings)
    ```bash
    uv run video-to-ascii.py my_video.mp4
    ```
2. Full Color Conversion with a Detailed Palette
    ```bash
    uv run video-to-ascii.py my_video.mp4 -c color -p detailed
    ```
3. Fine Detail Color Conversion with High Color Boost
    Use a smaller font scale (0.2) for smaller characters and boost the colors by 200% (2.0) to make the image pop:
    ```bash
    python ascii_video.py my_video.mp4 -c color -fs 0.2 -cb 2.0 -p detailed
    ```
4. Specify Custom Output File
    ```bash
    uv run video-to-ascii.py input.mp4 -o "D:/renders/output_art.mp4"
    ```

