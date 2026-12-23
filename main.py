from botocore.exceptions import ClientError, BotoCoreError
from fastapi.responses import FileResponse
from transcoder import convert_video, AVAILABLE_RESOLUTIONS
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
import tempfile
import uuid
import shutil
import os
from config import s3_client, AWS_BUCKET_NAME

MAX_FILE_SIZE = 100 * 1024 * 1024

app = FastAPI()

@app.get("/")
async def home():
    return FileResponse("static/index.html")

def delete_s3_object(key:str):
    try:
        s3_client.delete_object(
            Bucket=AWS_BUCKET_NAME,
            Key=key
        )
    except (ClientError, BotoCoreError) as e:
        print(f"Failed to delete S3 object {key}: {e}")

@app.post("/upload_video")
async def upload_video(video: UploadFile = File(...), resolution: int = Form(...)):
    if resolution not in AVAILABLE_RESOLUTIONS:
        raise HTTPException(status_code=400, detail= f"Resolution is not supported from {AVAILABLE_RESOLUTIONS}")
    if not AWS_BUCKET_NAME:
        raise HTTPException(status_code=500, detail="S3 bucket is not configured")
    extension = os.path.splitext(video.filename)[1].lower()


    ## below if statement is for checking the video file size
    if video.size is not None and video.size >  MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Video size is too big")

    if video.content_type not in ["video/mp4","video/webm"]:
        raise HTTPException(status_code= 400, detail="Video must be mp4 or webm")

    ## checking both extension and content type to further process if matched
    if (extension == ".mp4" and video.content_type != "video/mp4") or (extension == ".webm" and video.content_type != "video/webm"):
        raise HTTPException(status_code=400, detail="File extension and content type do not match")


    ## checking if the extension of videos are correct
    if extension not in [".mp4",".webm"]:
     raise HTTPException(status_code=400, detail="Video must be mp4 or webm")
    unique_filename = f"{uuid.uuid4()}{extension}"

    try:
        s3_client.upload_fileobj(
            video.file,
            AWS_BUCKET_NAME,
            unique_filename,
            ExtraArgs={"ContentType": video.content_type}
        )
    except (ClientError, BotoCoreError):
        raise HTTPException(
            status_code=500,
            detail="Failed to upload Original video to S3 bucket"
        )
    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = os.path.join(temp_dir, "input" + extension)
        output_path = os.path.join(temp_dir, "output_" + str(resolution) + "p" + extension)

        try:
            s3_client.download_file(AWS_BUCKET_NAME, unique_filename, input_path)
        except (ClientError, BotoCoreError):
            delete_s3_object(unique_filename)
            raise HTTPException(
                status_code=500,
                detail="Failed to download from S3 bucket"
            )


        try:
            conversion_success = convert_video(
                input_path,
                output_path,
                resolution)
        except Exception:
            delete_s3_object(unique_filename)

            raise HTTPException(
                status_code=500,
                detail="Unexpected video conversion error"
            )

        ## if the ffmpeg fails to convert we return the exception 500
        if not conversion_success:
            ##if ffmpeg conversion fails the below method will delete the file fromS3
            delete_s3_object(unique_filename)
            raise HTTPException(
                status_code=500,
                detail= "Video conversion failed"
            )
        converted_filename = f"converted_{resolution}p_{uuid.uuid4()}{extension}"
        try:
            s3_client.upload_file(
                output_path,
                AWS_BUCKET_NAME,
                converted_filename,
                ExtraArgs={"ContentType": video.content_type}
        )
        except (ClientError, BotoCoreError):
            ##  deleting the file
            delete_s3_object(unique_filename)

            raise HTTPException(
                status_code=500,
                detail= "Failed to Upload converted video"
            )

        try:
            download_url = s3_client.generate_presigned_url(
            'get_object',
            Params ={'Bucket': AWS_BUCKET_NAME, 'Key': converted_filename},
            ExpiresIn=3600,
        )
        except Exception:
            delete_s3_object(converted_filename)
            delete_s3_object(unique_filename)
            raise HTTPException(
                status_code=500,
                detail= "Failed to generate download URL"
            )
    return {
        "filename": unique_filename,
        "content_type": video.content_type,
        "storage": "Amazon S3",
        "bucket": AWS_BUCKET_NAME,
        "converted_filename" : converted_filename,
        "resolution": resolution,
        "download_url" : download_url
    }

  ## file_size_bytes = os.path.getsize(f"uploads/{unique_filename}")

