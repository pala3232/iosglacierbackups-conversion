import boto3
import tempfile
import os
import logging
import requests
import pillow_heif
from PIL import Image
from botocore.exceptions import ClientError

pillow_heif.register_heif_opener()
bucket_name = os.environ.get('BUCKET_NAME')
s3_client = boto3.client('s3')


def create_presigned_url(bucket_name, object_name, expiration=3600):
    try:
        response = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': bucket_name, 'Key': object_name},
            ExpiresIn=expiration,
        )
    except ClientError as e:
        logging.error(e)
        return None
    return response


def convert_heic_to_jpg(heic_path, jpg_path):
    try:
        image = Image.open(heic_path)
        image.save(jpg_path, 'JPEG', quality=95)
        print(f"Successfully converted {heic_path} to {jpg_path}")
        print()
    except Exception as e:
        print(f"Conversion failed: {e}")

def already_processed(bucket_name, jpg_key):
    try:
        s3_client.head_object(Bucket=bucket_name, Key=jpg_key)
        return True
    except ClientError as e:
        if e.response['Error']['Code'] == '404':
            return False
        raise
        
def process_and_upload(bucket_name, key):
    jpg_key = os.path.splitext(key)[0] + '.jpg'

    if already_processed(bucket_name, jpg_key):
        print(f"Already processed, skipping: {key}")
        print()
        return

    url = create_presigned_url(bucket_name, key)
    if not url:
        print(f"Failed to generate presigned URL for {key}, skipping.")
        print()
        return

    with tempfile.NamedTemporaryFile(suffix='.heic', delete=False) as heic_tmp, \
         tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as jpg_tmp:
        heic_path = heic_tmp.name
        jpg_path = jpg_tmp.name

    try:
        # download HEIC
        response = requests.get(url)
        with open(heic_path, 'wb') as f:
            f.write(response.content)

        # convert
        convert_heic_to_jpg(heic_path, jpg_path)

        # upload JPG to S3
        print(f"Uploading {jpg_key} to S3...")
        print()
        with open(jpg_path, 'rb') as f:
            s3_client.put_object(Bucket=bucket_name, Key=jpg_key, Body=f, ContentType='image/jpeg')
        print(f"Done: {key} -> {jpg_key}\n")

    finally:
        if os.path.exists(heic_path):
            os.remove(heic_path)
        if os.path.exists(jpg_path):
            os.remove(jpg_path)


# main function with paginator

def main():


    paginator = s3_client.get_paginator('list_objects_v2')
    files = []
    for page in paginator.paginate(Bucket=bucket_name):
        for obj in page.get('Contents', []):
            files.append(obj['Key'])

    print(f"================================================================")
    print(f"Found {len(files)} total files. Now let's check which is .heic")
    print()
    heic_files_count = 0
    for file in files:
        if file.lower().endswith('.heic'):
            heic_files_count += 1
            print(f"Processing: {file}")
            print()
            process_and_upload(bucket_name, file)

    print(f"Total heic files: {heic_files_count}")
    print(f"================================================================")


if __name__ == '__main__':
    main()