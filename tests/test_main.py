from contextlib import nullcontext

from principale import main
from principale.auth import set_local_password
from principale.configuration import default_config, save_config


def test_login_success_clears_connection_screen_before_menu(tmp_path, monkeypatch):
    monkeypatch.setenv("CONSTANT_HOME", str(tmp_path / "constant"))
    config = default_config()
    set_local_password(config, "mot-de-passe-test")
    save_config(config)

    pages = []
    monkeypatch.setattr(main.interface, "begin_page", lambda title=None, **_kwargs: pages.append(title))
    monkeypatch.setattr(main.auth, "login", lambda _config: True)
    monkeypatch.setattr(main.interface, "show_dashboard", lambda **_kwargs: None)
    monkeypatch.setattr(main.interface, "show_menu", lambda: None)
    monkeypatch.setattr(main.interface, "prompt_choice", lambda: 0)
    monkeypatch.setattr(main.interface, "message", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(main.interface, "full_screen", nullcontext)
    monkeypatch.setattr(main, "_online", lambda: False)

    assert main.run([]) == 0
    assert pages == ["Connexion", None, "Session terminée"]


def test_pr_social_task_is_released_instead_of_reported_without_manual_completion(monkeypatch):
    class FakeClient:
        def __init__(self, token):
            assert token == "prsa_test-secret"
            self.checked = False
            self.ignored = False

        def services(self):
            return [
                {"service_id": 1, "platform": "instagram", "action": "follow", "available": 3},
                {"service_id": 2, "platform": "instagram", "action": "like", "available": 1},
            ]

        def accounts(self):
            return [{"username": "nature_with_eliza", "status": "active"}]

        def account_confirmation(self, _username):
            return {"state": "none", "how": "like_task"}

        def get_order(self, **_kwargs):
            self.service_id = _kwargs["service_id"]
            return {"id": 42, "url": "https://www.instagram.com/p/example/"}

        def ignore_order(self, **_kwargs):
            self.ignored = True
            return {"ok": True}

        def check_order(self, **_kwargs):
            self.checked = True
            return {"ok": True}

    client = FakeClient(token="prsa_test-secret")
    confirmations = iter((True, False))
    monkeypatch.setattr(main.Prompt, "ask", lambda *_args, **_kwargs: "prsa_test-secret")
    monkeypatch.setattr(main.pr_social_api, "PrSocialApiClient", lambda **_kwargs: client)
    monkeypatch.setattr(main.interface, "confirm", lambda *_args, **_kwargs: next(confirmations))
    monkeypatch.setattr(main.instagram_api, "open_instagram_url", lambda _url: True)
    monkeypatch.setattr(main.interface.console, "print", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(main.interface, "message", lambda *_args, **_kwargs: None)

    main._pr_social_manual_task()

    assert client.ignored
    assert not client.checked
    assert client.service_id == 2


def test_pr_social_task_opens_link_waits_and_stops_while_api_check_is_pending(monkeypatch):
    class FakeClient:
        def __init__(self, _token):
            self.order_requests = 0

        def services(self):
            return [{"service_id": 2, "platform": "instagram", "action": "like", "available": 2}]

        def accounts(self):
            return [{"username": "nature_with_eliza", "status": "active"}]

        def account_confirmation(self, _username):
            return {"state": "confirmed"}

        def get_order(self, **_kwargs):
            self.order_requests += 1
            return {"id": 42, "url": "https://www.instagram.com/p/example/"}

        def check_order(self, **_kwargs):
            return {"ok": True, "status": "on_check"}

    client = FakeClient("prsa_test-secret")
    confirmations = iter((True, True))
    opened_urls = []
    sleeps = []
    messages = []
    monkeypatch.setattr(main.Prompt, "ask", lambda *_args, **_kwargs: "prsa_test-secret")
    monkeypatch.setattr(main.pr_social_api, "PrSocialApiClient", lambda **_kwargs: client)
    monkeypatch.setattr(main.interface, "confirm", lambda *_args, **_kwargs: next(confirmations))
    monkeypatch.setattr(main.instagram_api, "open_instagram_url", lambda url: opened_urls.append(url) or True)
    monkeypatch.setattr(main.time, "sleep", sleeps.append)
    monkeypatch.setattr(main.interface.console, "print", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(main.interface, "message", lambda text, *_args, **_kwargs: messages.append(text))

    main._pr_social_manual_task()

    assert opened_urls == ["https://www.instagram.com/p/example/"]
    assert sleeps == [10]
    assert client.order_requests == 1
    assert any("vérifie encore" in message for message in messages)


def test_empty_order_shows_retry_delay_instead_of_raw_api_code(monkeypatch):
    class FakeClient:
        def __init__(self, token):
            assert token == "prsa_test-secret"
            pass

        def services(self):
            return [{"service_id": 2, "platform": "instagram", "action": "like", "available": 1}]

        def accounts(self):
            return [{"username": "nature_with_eliza", "status": "active"}]

        def account_confirmation(self, _username):
            return {"state": "confirmed"}

        def get_order(self, **_kwargs):
            raise main.pr_social_api.PrSocialApiError("empty", retry_after=60)

    messages = []
    monkeypatch.setattr(main.Prompt, "ask", lambda *_args, **_kwargs: "prsa_test-secret")
    monkeypatch.setattr(main.pr_social_api, "PrSocialApiClient", FakeClient)
    monkeypatch.setattr(main.interface, "confirm", lambda *_args, **_kwargs: True)
    monkeypatch.setattr(main.interface, "message", lambda text, *_args, **_kwargs: messages.append(text))

    main._pr_social_manual_task()

    assert any("Réessaie dans 60 secondes." in message for message in messages)


def test_flood_order_shows_retry_delay_and_possible_active_assignment(monkeypatch):
    class FakeClient:
        def __init__(self, token):
            assert token == "prsa_test-secret"

        def services(self):
            return [{"service_id": 2, "platform": "instagram", "action": "like", "available": 1}]

        def accounts(self):
            return [{"username": "nature_with_eliza", "status": "active"}]

        def account_confirmation(self, _username):
            return {"state": "confirmed"}

        def get_order(self, **_kwargs):
            raise main.pr_social_api.PrSocialApiError("flood", retry_after=120)

    messages = []
    monkeypatch.setattr(main.Prompt, "ask", lambda *_args, **_kwargs: "prsa_test-secret")
    monkeypatch.setattr(main.pr_social_api, "PrSocialApiClient", FakeClient)
    monkeypatch.setattr(main.interface, "confirm", lambda *_args, **_kwargs: True)
    monkeypatch.setattr(main.interface, "message", lambda text, *_args, **_kwargs: messages.append(text))

    main._pr_social_manual_task()

    assert any(
        "Attends 120 secondes" in message and "commande peut déjà être active" in message
        for message in messages
    )


def test_confirmed_account_can_choose_follow_service(monkeypatch):
    class FakeClient:
        def __init__(self, _token):
            self.service_id = None
            self.ignored = False

        def services(self):
            return [
                {"service_id": 1, "platform": "instagram", "action": "follow", "available": 3},
                {"service_id": 2, "platform": "instagram", "action": "like", "available": 1},
            ]

        def accounts(self):
            return [{"username": "nature_with_eliza", "status": "active"}]

        def account_confirmation(self, _username):
            return {"state": "confirmed"}

        def get_order(self, **kwargs):
            self.service_id = kwargs["service_id"]
            return {"id": 43, "url": "https://www.instagram.com/target_profile/"}

        def ignore_order(self, **_kwargs):
            self.ignored = True
            return {"ok": True}

    client = FakeClient("prsa_test-secret")
    prompts = iter(("prsa_test-secret", "1"))
    confirmations = iter((True, False))
    opened_urls = []
    messages = []
    monkeypatch.setattr(main.Prompt, "ask", lambda *_args, **_kwargs: next(prompts))
    monkeypatch.setattr(main.pr_social_api, "PrSocialApiClient", lambda **_kwargs: client)
    monkeypatch.setattr(main.interface, "confirm", lambda *_args, **_kwargs: next(confirmations))
    monkeypatch.setattr(main.instagram_api, "open_instagram_url", lambda url: opened_urls.append(url) or True)
    monkeypatch.setattr(main.interface.console, "print", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(main.interface, "message", lambda text, *_args, **_kwargs: messages.append(text))

    main._pr_social_manual_task()

    assert client.service_id == 1
    assert client.ignored
    assert opened_urls == ["https://www.instagram.com/target_profile/"]
    assert any("Suivre" in message for message in messages)


def test_pr_social_key_is_prompted_hidden_before_api_access(monkeypatch):
    events = []

    class FakeClient:
        def __init__(self, token):
            events.append(("client", token))

        def services(self):
            events.append(("services",))
            raise main.pr_social_api.PrSocialApiError("test")

    def prompt(_message, *, password):
        events.append(("prompt", password))
        return "prsa_test-secret"

    monkeypatch.setattr(main.Prompt, "ask", prompt)
    monkeypatch.setattr(main.pr_social_api, "PrSocialApiClient", FakeClient)
    monkeypatch.setattr(main.interface, "message", lambda *_args, **_kwargs: None)

    main._pr_social_manual_task()

    assert events == [
        ("prompt", True),
        ("client", "prsa_test-secret"),
        ("services",),
    ]
