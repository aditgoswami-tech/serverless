import json
import os
from pathlib import Path
import boto3
from boto3.dynamodb.conditions import Key

TABLE_NAME = os.environ["TABLE_NAME"]
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

SECTION_MAP = {
    "/profile": "PROFILE",
    "/experience": "EXPERIENCE",
    "/education": "EDUCATION",
    "/skills": "SKILLS",
}


def _response(status_code: int, payload: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(payload),
    }


def _load_fallback_json() -> dict:
    bundled_path = Path(__file__).resolve().parent / "resume.json"
    if bundled_path.exists():
        return json.loads(bundled_path.read_text(encoding="utf-8"))
    return {}


def _query_section(section: str) -> list[dict]:
    resp = table.query(KeyConditionExpression=Key("PK").eq(section))
    return [item.get("data", item) for item in resp.get("Items", [])]


def lambda_handler(event: dict, context) -> dict:
    path = event.get("path", "")
    method = event.get("httpMethod", "")

    if method != "GET":
        return _response(405, {"error": "Method not allowed"})

    try:
        if path == "/resume":
            data = {
                "profile": (_query_section("PROFILE") or [None])[0],
                "experience": _query_section("EXPERIENCE"),
                "education": _query_section("EDUCATION"),
                "skills": _query_section("SKILLS"),
            }
            if not any(data.values()):
                data = _load_fallback_json()
            return _response(200, data)

        section = SECTION_MAP.get(path)
        if not section:
            return _response(404, {"error": f"Unknown endpoint: {path}"})

        items = _query_section(section)
        if not items:
            fallback = _load_fallback_json()
            key = section.lower()
            if key in fallback:
                items = fallback[key] if isinstance(fallback[key], list) else [fallback[key]]

        payload = items[0] if section == "PROFILE" and len(items) == 1 else {"items": items}
        return _response(200, payload)

    except Exception as exc:
        return _response(500, {"error": "Internal server error", "detail": str(exc)})
