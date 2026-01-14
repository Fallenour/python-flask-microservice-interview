from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

import requests

from . import config

@dataclass
class SendResult:
    ok: bool
    target: str
    status_code: int | None = None
    error: str | None = None
    response_snippet: str | None = None


class BaseConnector:
    def send(self, event: Dict[str, Any]) -> SendResult:
        raise NotImplementedError


class RestConnector(BaseConnector):
    def __init__(self, url: str):
        self.url = url

    def send(self, event: Dict[str, Any]) -> SendResult:
        try:
            resp = requests.post(self.url, json=event, timeout=config.FORWARD_TIMEOUT_SECONDS)
            return SendResult(
                ok=bool(resp.ok),
                target=f"rest:{self.url}",
                status_code=resp.status_code,
                response_snippet=resp.text[:500],
            )
        except Exception as e:
            return SendResult(ok=False, target=f"rest:{self.url}", error=str(e))


class ElasticsearchBulkConnector(BaseConnector):
    def __init__(self, bulk_url: str, index: str | None = None):
        self.bulk_url = bulk_url
        self.index = index or config.ES_INDEX

    def _docs_from_event(self, event: Dict[str, Any]) -> List[Dict[str, Any]]:
        payload = (event.get("payload") or {})
        data = payload.get("data")

        if isinstance(data, list):
            # if list of dicts -> one doc each; otherwise wrap
            if all(isinstance(x, dict) for x in data):
                return data
            return [{"value": x} for x in data]

        if isinstance(data, dict):
            return [data]

        return [{"value": data}]

    def send(self, event: Dict[str, Any]) -> SendResult:
        try:
            docs = self._docs_from_event(event)
            lines = []
            for doc in docs:
                lines.append(json.dumps({"index": {"_index": self.index}}))
                lines.append(json.dumps(doc))
            ndjson = "\n".join(lines) + "\n"

            headers = {"Content-Type": "application/x-ndjson"}
            resp = requests.post(self.bulk_url, data=ndjson.encode("utf-8"), headers=headers, timeout=config.FORWARD_TIMEOUT_SECONDS)
            return SendResult(
                ok=bool(resp.ok),
                target=f"esbulk:{self.bulk_url}",
                status_code=resp.status_code,
                response_snippet=resp.text[:500],
            )
        except Exception as e:
            return SendResult(ok=False, target=f"esbulk:{self.bulk_url}", error=str(e))


class S3Connector(BaseConnector):
    def __init__(self, s3_uri: str):
        # s3://bucket/prefix
        self.s3_uri = s3_uri
        self.bucket, self.prefix = self._parse(s3_uri)

    def _parse(self, uri: str) -> Tuple[str, str]:
        if not uri.lower().startswith("s3://"):
            raise ValueError("S3 uri must start with s3://")
        rest = uri[5:]
        parts = rest.split("/", 1)
        bucket = parts[0]
        prefix = parts[1] if len(parts) == 2 else ""
        return bucket, prefix.strip("/")

    def send(self, event: Dict[str, Any]) -> SendResult:
        try:
            import boto3
            key = f"{self.prefix}/{event.get('event_id','unknown')}.json" if self.prefix else f"{event.get('event_id','unknown')}.json"
            body = json.dumps(event).encode("utf-8")
            s3 = boto3.client("s3")
            s3.put_object(Bucket=self.bucket, Key=key, Body=body, ContentType="application/json")
            return SendResult(ok=True, target=f"s3:{self.s3_uri}", status_code=200, response_snippet=f"uploaded to s3://{self.bucket}/{key}")
        except Exception as e:
            return SendResult(ok=False, target=f"s3:{self.s3_uri}", error=str(e))


def build_connectors(url_specs: List[str]) -> List[BaseConnector]:
    conns: List[BaseConnector] = []
    for spec in url_specs:
        if spec.startswith("rest:"):
            conns.append(RestConnector(spec[len("rest:"):].strip()))
        elif spec.startswith("esbulk:"):
            conns.append(ElasticsearchBulkConnector(spec[len("esbulk:"):].strip()))
        elif spec.startswith("s3:"):
            conns.append(S3Connector(spec[len("s3:"):].strip()))
        else:
            # default to REST
            conns.append(RestConnector(spec))
    return conns
