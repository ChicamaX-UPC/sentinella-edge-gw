"""Catch-all proxy blueprint.

Every request that arrives at the gateway is forwarded verbatim to the backend:
method, path, query string, headers (including ``X-API-Key``), and body.
The gateway never inspects or modifies the payload.
"""
from flask import Blueprint, request, Response
import requests

from gateway.backend_client import BackendForwarder
from gateway.config import load_config

gateway_api = Blueprint("gateway", __name__)

_forwarder = BackendForwarder(load_config())

EXCLUDED_HEADERS = {"host", "content-length"}


@gateway_api.route("/<path:path>", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
def proxy(path: str) -> Response:
    """Forward any request to the backend and relay the response."""
    headers = {
        k: v for k, v in request.headers if k.lower() not in EXCLUDED_HEADERS
    }

    try:
        backend_response = _forwarder.forward(
            method=request.method,
            path=path,
            params=request.args,
            headers=headers,
            data=request.get_data(),
        )
    except requests.RequestException as e:
        return Response(f"Backend unreachable: {e}", status=502, mimetype="text/plain")

    return Response(
        response=backend_response.content,
        status=backend_response.status_code,
        content_type=backend_response.headers.get("Content-Type", "application/json"),
    )
