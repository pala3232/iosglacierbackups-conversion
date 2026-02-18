# HEIC to JPG Converter

Scans an S3 bucket for HEIC images, converts them to JPG, and uploads them back to the same path in the bucket. Already converted files are skipped.

## Requirements

- Python 3.11+
- Must have `pillow-heif` and `Pillow`
- AWS credentials configured

## Install dependencies

```bash
pip install boto3 pillow pillow-heif requests
```

## Environment variables

| Variable | Description |
|---|---|
| `BUCKET_NAME` | The S3 bucket to scan and upload to |

## Usage

```bash
BUCKET_NAME=your-bucket-name python main.py
```

## What it does

1. Lists all files in the S3 bucket
2. Filters for `.heic` files
3. Downloads each HEIC to a temp file
4. Converts it to JPG using `pillow-heif`
5. Uploads the JPG back to S3 at the same path
6. Deletes the temp files
7. Skips files that have already been converted

## Notes

- The converted JPG is uploaded to the same S3 path as the original HEIC, just with a `.jpg` extension
- Temp files are always cleaned up after each file, even if an error occurs
