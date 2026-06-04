from __future__ import annotations

import os
import uuid
from typing import BinaryIO

import boto3
from botocore.config import Config

from backend.app.settings import settings


def _s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(signature_version="s3v4"),
    )


def ensure_bucket_exists() -> None:
    client = _s3_client()
    try:
        client.head_bucket(Bucket=settings.s3_bucket)
    except Exception:
        client.create_bucket(Bucket=settings.s3_bucket)


def upload_pin_image(pin_id: str, filename: str, body: BinaryIO) -> tuple[str, str]:
    ensure_bucket_exists()

    _, ext = os.path.splitext(filename)
    ext = ext if ext else ".bin"

    key = f"pins/{pin_id}/{uuid.uuid4().hex}{ext}"
    client = _s3_client()
    client.upload_fileobj(body, settings.s3_bucket, key, ExtraArgs={"ContentType": "application/octet-stream"})

    public_url = f"{settings.s3_public_base_url.rstrip('/')}/{settings.s3_bucket}/{key}"
    return key, public_url
