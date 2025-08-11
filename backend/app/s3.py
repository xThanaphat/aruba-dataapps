
import os, io, csv
import boto3

def get_client():
    endpoint = os.getenv("S3_ENDPOINT", "http://storage:9000")
    access_key = os.getenv("S3_ACCESS_KEY", "minioadmin")
    secret_key = os.getenv("S3_SECRET_KEY", "minioadmin")
    region = os.getenv("S3_REGION", "us-east-1")
    use_ssl = os.getenv("S3_USE_SSL", "false").lower() == "true"
    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region,
        use_ssl=use_ssl,
    )

def read_csv_from_s3(key: str, bucket: str | None = None):
    bucket = bucket or os.getenv("S3_BUCKET", "raw")
    s3 = get_client()
    obj = s3.get_object(Bucket=bucket, Key=key)
    body = obj["Body"].read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(body))
    return list(reader)
