import os
import boto3

## aws naming also installing boto3 to connect python with aws
AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")
AWS_REGION = os.getenv("AWS_REGION" , "ap-south-1")

s3_client = boto3.client("s3" , region_name=AWS_REGION)

