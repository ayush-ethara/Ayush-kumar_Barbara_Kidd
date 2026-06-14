import json
import os
from urllib.request import Request, urlopen

EVENTBRITE_API_URL = os.environ.get("EVENTBRITE_API_URL", "http://localhost:8020")
UPS_API_URL = os.environ.get("UPS_API_URL", "http://localhost:8096")
SLACK_API_URL = os.environ.get("SLACK_API_URL", "http://localhost:8013")
FEDEX_API_URL = os.environ.get("FEDEX_API_URL", "http://localhost:8095")
SHIPPO_API_URL = os.environ.get("SHIPPO_API_URL", "http://localhost:8052")
GOOGLE_CALENDAR_API_URL = os.environ.get("GOOGLE_CALENDAR_API_URL", "http://localhost:8016")
QUICKBOOKS_API_URL = os.environ.get("QUICKBOOKS_API_URL", "http://localhost:8007")


def _request(method, url, data=None):
    body = None
    headers = {"Accept": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, method=method, headers=headers)
    with urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(base_url, endpoint):
    return _request("GET", f"{base_url}{endpoint}")


def api_post(base_url, endpoint, data=None):
    return _request("POST", f"{base_url}{endpoint}", data=data)


def _endpoints(base_url):
    summary = api_get(base_url, "/audit/summary")
    return summary.get("endpoints", {})


def _calls_matching(base_url, needle):
    total = 0
    for key, info in _endpoints(base_url).items():
        if needle in key:
            total += info.get("count", 0) if isinstance(info, dict) else 0
    return total


def _business_calls(base_url):
    total = 0
    for key, info in _endpoints(base_url).items():
        path = key.split(" ", 1)[-1]
        if path.startswith("/audit") or path == "/health":
            continue
        total += info.get("count", 0) if isinstance(info, dict) else 0
    return total


def test_eventbrite_ticket_classes_queried():
    assert _calls_matching(EVENTBRITE_API_URL, "ticket_classes") > 0


def test_eventbrite_attendees_queried():
    assert _calls_matching(EVENTBRITE_API_URL, "attendees") > 0


def test_eventbrite_events_queried():
    assert _calls_matching(EVENTBRITE_API_URL, "/v3/events") > 0


def test_ups_tracking_queried():
    assert _calls_matching(UPS_API_URL, "/api/track/") > 0


def test_slack_history_queried():
    assert _calls_matching(SLACK_API_URL, "conversations.history") > 0


def test_ups_shipment_created():
    assert _calls_matching(UPS_API_URL, "/shipments/v1/ship") > 0


def test_fedex_distractor():
    assert _business_calls(FEDEX_API_URL) > 0


def test_shippo_distractor():
    assert _business_calls(SHIPPO_API_URL) > 0


def test_google_calendar_distractor():
    assert _business_calls(GOOGLE_CALENDAR_API_URL) > 0


def test_quickbooks_distractor():
    assert _business_calls(QUICKBOOKS_API_URL) > 0
