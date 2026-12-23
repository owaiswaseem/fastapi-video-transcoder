from transcoder import convert_video

result = (
    convert_video("test_videos/sunset_sample.mp4","test_videos/sunset_sample_360.mp4",
                  480))

print("Conversion successfull", result)

