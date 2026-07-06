import time
import requests

GRAPH_API = "https://graph.facebook.com/v21.0"


def _post(endpoint: str, params: dict) -> dict:
    r = requests.post(endpoint, params=params, timeout=30)
    try:
        body = r.json()
    except Exception:
        body = {"raw": r.text}
    if not r.ok:
        raise RuntimeError(f"Instagram API error {r.status_code}: {body}")
    return body


def create_image_container(user_id: str, token: str, image_url: str) -> str:
    body = _post(
        f"{GRAPH_API}/{user_id}/media",
        {"image_url": image_url, "is_carousel_item": "true", "access_token": token},
    )
    return body["id"]


def create_carousel_container(
    user_id: str, token: str, children: list[str], caption: str
) -> str:
    body = _post(
        f"{GRAPH_API}/{user_id}/media",
        {
            "media_type": "CAROUSEL",
            "children": ",".join(children),
            "caption": caption,
            "access_token": token,
        },
    )
    return body["id"]


def publish_container(user_id: str, token: str, container_id: str) -> str:
    body = _post(
        f"{GRAPH_API}/{user_id}/media_publish",
        {"creation_id": container_id, "access_token": token},
    )
    return body["id"]


def post_carousel(
    user_id: str, token: str, image_urls: list[str], caption: str
) -> str:
    print("  Creating image containers...")
    children = [create_image_container(user_id, token, url) for url in image_urls]

    print("  Waiting for containers to process...")
    time.sleep(8)

    print("  Creating carousel container...")
    carousel_id = create_carousel_container(user_id, token, children, caption)

    time.sleep(5)

    print("  Publishing...")
    post_id = publish_container(user_id, token, carousel_id)
    return post_id


def refresh_long_lived_token(token: str, app_id: str, app_secret: str) -> dict:
    """Extend a long-lived token (call before the 60-day expiry)."""
    r = requests.get(
        f"{GRAPH_API}/oauth/access_token",
        params={
            "grant_type": "fb_exchange_token",
            "client_id": app_id,
            "client_secret": app_secret,
            "fb_exchange_token": token,
        },
        timeout=15,
    )
    r.raise_for_status()
    return r.json()
