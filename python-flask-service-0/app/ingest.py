from __future__ import annotations

import csv
import io
import json
import requests
import xml.etree.ElementTree as ET
from typing import Any, Dict, Tuple

from dicttoxml import dicttoxml

from .utils import ensure_dir, guess_format, new_event_id, utc_now_iso, write_bytes

DATA_INBOX = "/data/inbox"
DATA_ARCHIVE = "/data/archive"
DATA_FAILED = "/data/failed"


def _paths_for(event_id: str, fmt: str) -> Dict[str, str]:
    ext = {"json": "json", "xml": "xml", "csv": "csv"}.get(fmt, "bin")
    return {
        "inbox": f"{DATA_INBOX}/{event_id}.{ext}",
        "archive": f"{DATA_ARCHIVE}/{event_id}.{ext}",
        "failed": f"{DATA_FAILED}/{event_id}.{ext}",
    }


def parse_payload(raw: bytes, fmt: str) -> Tuple[bool, Any, str | None]:
    try:
        text = raw.decode("utf-8")
    except Exception:
        text = None

    try:
        if fmt == "json":
            import json
            return True, json.loads(text or "{}"), None

        if fmt == "csv":
            if text is None:
                return False, None, "CSV payload was not valid UTF-8."
            reader = csv.DictReader(io.StringIO(text))
            print("Processing CSV data:")
            for row in reader:
                url = "https://litellm.ml.scaleinternal.com/v1/chat/completions"
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": "Bearer sk-TfRtA8wQ-yUMKSYhwgxWyw"
                }
                data = {
                    "model": "gpt-4o",
                    "messages": [
                        {
                            "role": "user",
                            "content": str(row)
                        }
                    ]
                }
                print(row)
                response = requests.post(url, headers=headers, json=data)
                print(response.json())
                with open("gpt-response.txt", "w", encoding="utf-8") as file:
                    file.write(response.text)
#            data = reader
#            with open("output.json", "w") as f:
#                json.dump(data, f, indent=4) # Use json.dump for direct writing to a file
            return True, [row for row in reader], None

        if fmt == "xml":
            if text is None:
                return False, None, "XML payload was not valid UTF-8."
            root = ET.fromstring(text)

            def node_to_obj(node: ET.Element) -> Any:
                children = list(node)
                if not children:
                    return (node.text or "").strip()
                obj: Dict[str, Any] = {}
                for c in children:
                    key = c.tag
                    val = node_to_obj(c)
                    if key in obj:
                        if not isinstance(obj[key], list):
                            obj[key] = [obj[key]]
                        obj[key].append(val)
                    else:
                        obj[key] = val
                return obj

            return True, {root.tag: node_to_obj(root)}, None

        return False, None, f"Unsupported/unknown format: {fmt}"
    except Exception as e:
        return False, None, str(e)


def normalize_to_jsonish(parsed: Any, fmt: str) -> Dict[str, Any]:
    return {"format": fmt, "data": parsed}


def normalize_to_xml(parsed: Any) -> bytes:
    if isinstance(parsed, (dict, list)):
        xml_bytes = dicttoxml(parsed, custom_root="payload", attr_type=False)
        return xml_bytes
    return dicttoxml({"value": str(parsed)}, custom_root="payload", attr_type=False)


def ingest_bytes(raw: bytes, content_type: str | None = None, filename: str | None = None) -> Dict[str, Any]:
    ensure_dir(DATA_INBOX)
    ensure_dir(DATA_ARCHIVE)
    ensure_dir(DATA_FAILED)

    event_id = new_event_id()
    fmt = guess_format(content_type, filename)
    paths = _paths_for(event_id, fmt)

    write_bytes(paths["inbox"], raw)

    ok, parsed, err = parse_payload(raw, fmt)
    event = {
        "event_id": event_id,
        "received_at": utc_now_iso(),
        "content_type": content_type,
        "filename": filename,
        "format": fmt,
        "byte_length": len(raw),
        "parse_ok": ok,
        "parse_error": err,
    }

    if ok:
        event["payload"] = normalize_to_jsonish(parsed, fmt)
        write_bytes(paths["archive"], raw)
    else:
        write_bytes(paths["failed"], raw)

    return event
