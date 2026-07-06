import base64
import requests


def upload_to_imgbb(image_path: str, api_key: str) -> str:
    with open(image_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")

    r = requests.post(
        "https://api.imgbb.com/1/upload",
        data={"key": api_key, "image": data},
        timeout=30,
    )
    r.raise_for_status()
    result = r.json()
    if not result.get("success"):
        raise RuntimeError(f"imgBB upload failed: {result}")
    return result["data"]["url"]


def upload_images(image_paths: list[str], api_key: str) -> list[str]:
    urls = []
    for i, path in enumerate(image_paths, 1):
        print(f"  Uploading slide {i}/{len(image_paths)}...")
        url = upload_to_imgbb(path, api_key)
        urls.append(url)
    return urls
