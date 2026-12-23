FROM python:3.12-slim

WORKDIR /app

    #below two lines is for installing linux and installing ffmpeg into container rather than on windows
RUN apt-get update
RUN apt-get install -y ffmpeg

## after this I installed boto3 and python libraries by command using RUN pip install fastapi uvicorn boto3 python-multipart
RUN pip install fastapi uvicorn boto3 python-multipart


COPY . .
