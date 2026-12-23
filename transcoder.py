import subprocess

AVAILABLE_RESOLUTIONS = [360, 480, 720, 1080]

def convert_video(input_path, output_path, resolution):
    if resolution not in AVAILABLE_RESOLUTIONS:
        raise ValueError(
                        f"Resolution {resolution} is not available. "
                         f"Select from {AVAILABLE_RESOLUTIONS}")

    scale = f"scale=-2:{resolution}"

    ## adding command to import ffmpeg setting the path for input and output
    command = [
    'ffmpeg' ,
    "-y",
    "-i", input_path,
    "-vf" , scale,
    output_path,
    ]

    ## calling the subprocess to run the command with try and catch
    try:
        print("Running FFmpeg command:", command)
        subprocess.run(command , check = True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Video conversion error {e}")
        return False
