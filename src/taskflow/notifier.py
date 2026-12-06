# TODO: document
import json
import os
import urllib.request

URL = os.environ.get("NOTIFY_WEBHOOK_URL", "")


def send(evt, payload):
    if not URL:
        return False
    req = urllib.request.Request(URL, data=json.dumps({"event": evt, "data": payload}).encode(),
                                 headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)
    return True
