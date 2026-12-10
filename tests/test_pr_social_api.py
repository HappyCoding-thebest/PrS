import json

import pytest

from principale import pr_social_api


class FakeResponse:
    def __init__(self, data):
        self.data = json.dumps(data).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return None

    def read(self):
        return self.data


def test_services_uses_configured_token_without_exposing_it(monkeypatch):
    requests = []

    def fake_urlopen(request, *, timeout):
        requests.append((request, timeout))
        return FakeResponse({"services": [{"service_id": 2, "action": "like"}]})

    monkeypatch.setattr(pr_social_api, "urlopen", fake_urlopen)
    client = pr_social_api.PrSocialApiClient(token="prsa_test-secret")

    assert client.services() == [{"service_id": 2, "action": "like"}]
    request, timeout = requests[0]
    assert request.full_url.startswith("https://api.pr.social/api/v1/services?")
    assert "api_token=prsa_test-secret" in request.full_url
    assert timeout == 30


def test_business_error_is_explicit_and_does_not_echo_unknown_text(monkeypatch):
    monkeypatch.setattr(
        pr_social_api,
        "urlopen",
        lambda *_args, **_kwargs: FakeResponse({"error": "api_token_invalid"}),
    )
    client = pr_social_api.PrSocialApiClient(token="prsa_test-secret")

    with pytest.raises(pr_social_api.PrSocialApiError, match="api_token_invalid") as exc:
        client.services()

    assert "prsa_test-secret" not in str(exc.value)


def test_empty_order_error_preserves_retry_after(monkeypatch):
    monkeypatch.setattr(
        pr_social_api,
        "urlopen",
        lambda *_args, **_kwargs: FakeResponse({"error": "empty", "retry_after": 60}),
    )
    client = pr_social_api.PrSocialApiClient(token="prsa_test-secret")

    with pytest.raises(pr_social_api.PrSocialApiError, match="empty") as exc:
        client.get_order(service_id=2, account_identity="nature_with_eliza")

    assert exc.value.code == "empty"
    assert exc.value.retry_after == 60


@pytest.mark.parametrize("token", ["", "invalid-token"])
def test_client_rejects_missing_or_malformed_tokens(token):
    with pytest.raises(pr_social_api.PrSocialApiError):
        pr_social_api.PrSocialApiClient(token=token)


def test_get_order_requires_a_valid_assignment_response(monkeypatch):
    monkeypatch.setattr(
        pr_social_api,
        "urlopen",
        lambda *_args, **_kwargs: FakeResponse(
            {"response": {"id": 42, "url": "https://www.instagram.com/p/example/"}}
        ),
    )
    client = pr_social_api.PrSocialApiClient(token="prsa_test-secret")

    assert client.get_order(service_id=2, account_identity="nature_with_eliza") == {
        "id": 42,
        "url": "https://www.instagram.com/p/example/",
    }


def test_network_errors_are_reported_without_request_url(monkeypatch):
    def fail_request(*_args, **_kwargs):
        raise OSError("network unavailable")

    monkeypatch.setattr(pr_social_api, "urlopen", fail_request)
    client = pr_social_api.PrSocialApiClient(token="prsa_test-secret")

    with pytest.raises(pr_social_api.PrSocialApiError, match="requête API impossible") as exc:
        client.services()

    assert "prsa_test-secret" not in str(exc.value)
