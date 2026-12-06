# TODO: document
import json
import os
import urllib.request

from .metrics import WEBHOOK

URL = os.environ.get("NOTIFY_WEBHOOK_URL", "")


def send(evt, payload):
    if not URL:
        WEBHOOK.labels("skipped").inc()
        return False
    req = urllib.request.Request(URL, data=json.dumps({"event": evt, "data": payload}).encode(),
                                 headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)
    WEBHOOK.labels("success").inc()
    return True
