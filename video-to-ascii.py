import cv2
import numpy as np
import argparse
import os
import sys
import math

# Definition of character palettes
PALETTES = {
    'standard': '@%#*+=-:. ',
    'detailed': '$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,"^`\'. '
}

def main():
    # Initialize command line arguments parser
    parser = argparse.ArgumentParser(
        description='Video to ASCII-art converter preserving original resolution.'
    )

    # File path (positional argument)
    parser.add_argument('input_path', type=str, help='Path to the input video file')

    # Optional arguments
    parser.add_argument(
        '-p', '--palette',
        type=str,
        choices=['standard', 'detailed'],
        default='standard',
        help='Palette selection: standard or detailed (default: standard)'
    )
    
    parser.add_argument(
        '-c', '--color',
        type=str,
        choices=['color', 'bw'],
        default='bw',
        help='Display mode: color or bw (default: bw)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='Path to save the output video (default: input_filename_ascii.mp4)'
    )
    
    parser.add_argument(
        '-fs', '--font-scale',
        type=float,
        default=0.3,
        help='Font scale. Lower value — higher text detail (default: 0.5)'
    )

    parser.add_argument(
        '-cb', '--color-boost',
        type=float,
        default=1.5,
        help='Color brightness multiplier for color mode. Helps compensate for dark background (default: 1.5)'
    )

    args = parser.parse_args()

    if not os.path.exists(args.input_path):
        print(f"Error: File '{args.input_path}' not found.")
        sys.exit(1)

    palette_str = PALETTES[args.palette.lower()]
    num_chars = len(palette_str)
    is_color = args.color.lower() == 'color'
    color_boost = args.color_boost

    if args.output is None:
        base, ext = os.path.splitext(args.input_path)
        args.output = f'{base}_ascii.mp4'

    cap = cv2.VideoCapture(args.input_path)
    if not cap.isOpened():
        print('Error: Could not open video file.')
        sys.exit(1)

    # Read the first frame to get the REAL image resolution
    ret, first_frame = cap.read()
    if not ret:
        print('Error: Could not read video frames.')
        sys.exit(1)

    orig_height, orig_width = first_frame.shape[:2]
    
    # Video codecs require even frame sizes, make them multiples of 2
    orig_width -= orig_width % 2
    orig_height -= orig_height % 2

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f'--- Video Parameters ---')
    print(f'Original resolution: {orig_width}x{orig_height}')
    print(f'Framerate: {fps} FPS')
    print(f'Total frames: {total_frames}')
    print(f'Mode: {"Color" if is_color else "Black and White (BW)"}')
    if is_color:
        print(f'Color Boost: {color_boost}x')
    print(f'Palette: {args.palette.lower()}')
    print(f'------------------------')

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = args.font_scale
    thickness = 1

    # Find the maximum character size in the palette to make an even grid
    char_w = max([cv2.getTextSize(ch, font, font_scale, thickness)[0][0] for ch in palette_str])
    char_h = max([cv2.getTextSize(ch, font, font_scale, thickness)[0][1] for ch in palette_str])
    _, baseline = cv2.getTextSize('|', font, font_scale, thickness)
    
    line_height = char_h + baseline

    # Use math.ceil (round up) so the grid completely covers the frame without black bars
    cols = math.ceil(orig_width / char_w)
    rows = math.ceil(orig_height / line_height)

    if cols == 0 or rows == 0:
        print('Error: `--font-scale` value is too large for this video resolution.')
        cap.release()
        sys.exit(1)
    
    # --- SPEED OPTIMIZATION: Pre-rendering characters ---
    # Create a character cache once to avoid drawing them tens of thousands of times per frame
    char_tiles = np.zeros((num_chars, line_height, char_w), dtype=np.uint8)
    for i, char in enumerate(palette_str):
        cv2.putText(char_tiles[i], char, (0, char_h), font, font_scale, 255, thickness, cv2.LINE_AA)

    # Codec configuration for OpenCV 5.x
    fourcc = cv2.VideoWriter.fourcc(*'mp4v')
    out = cv2.VideoWriter(args.output, fourcc, fps, (orig_width, orig_height))

    frame_count = 1
    frame_to_process = first_frame

    # --- Main processing loop ---
    try:
        while True:
            # 1. Resize the frame to the text grid dimensions
            resized_frame = cv2.resize(frame_to_process, (cols, rows))
            gray_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2GRAY)

            # 2. Fast mapping: convert pixels to character indices (vectorized)
            indices = (gray_frame / 255.0 * (num_chars - 1)).astype(np.int32)

            # 3. Assemble the BW ASCII frame from tiles using matrix indexing
            # This replaces 10,000+ putText calls with one fast operation
            text_blocks = char_tiles[indices]
            ascii_mask = text_blocks.transpose(0, 2, 1, 3).reshape(rows * line_height, cols * char_w)

            # 4. Color application
            if is_color:
                # Stretch original pixels to ASCII size (INTER_NEAREST without blurring)
                color_map = cv2.resize(resized_frame, (cols * char_w, rows * line_height), interpolation=cv2.INTER_NEAREST)
                
                # Accelerated application of brightness multiplier
                if color_boost != 1.0:
                    color_map = cv2.convertScaleAbs(color_map, alpha=color_boost, beta=0)

                # Smoothly blend colors via mask multiplication (very fast C function)
                ascii_mask_3d = cv2.cvtColor(ascii_mask, cv2.COLOR_GRAY2BGR)
                ascii_frame = cv2.multiply(color_map, ascii_mask_3d, scale=1/255.0)
            else:
                ascii_frame = cv2.cvtColor(ascii_mask, cv2.COLOR_GRAY2BGR)

            # 5. Crop excess edges from math.ceil
            ascii_frame = ascii_frame[:orig_height, :orig_width]

            out.write(ascii_frame)
            
            progress = (frame_count / total_frames) * 100
            print(f'Processing: Frame {frame_count}/{total_frames} [{progress:.1f}%]', end='\r')

            # Read the next frame at the end of the loop
            ret, frame_to_process = cap.read()
            if not ret:
                break
            frame_count += 1

    except KeyboardInterrupt:
        print('\nProcess was interrupted by the user.')
    finally:
        # Guaranteed release of video memory and file handlers
        cap.release()
        out.release()
    
    print(f'\nDone! Video successfully saved to: {args.output}')

if __name__ == '__main__':
    main()