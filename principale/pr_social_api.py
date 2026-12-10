"""Client minimal pour l'API opérateur PR.SOCIAL."""

from __future__ import annotations

import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_BASE_URL = "https://api.pr.social/api/v1"
REQUEST_TIMEOUT = 30


class PrSocialApiError(RuntimeError):
    """Erreur API sans divulgation du jeton ou de l'URL authentifiée."""

    def __init__(self, code: str, *, retry_after: int | None = None) -> None:
        self.code = code
        self.retry_after = retry_after
        super().__init__(code)


class PrSocialApiClient:
    def __init__(self, token: str) -> None:
        self._token = token.strip() if isinstance(token, str) else ""
        if not self._token:
            raise PrSocialApiError("La clé API PR.SOCIAL est requise.")
        if not self._token.startswith("prsa_"):
            raise PrSocialApiError("La clé API PR.SOCIAL a un format invalide.")

    def _get(self, endpoint: str, params: dict[str, str | int]) -> dict:
        query = urlencode({"api_token": self._token, **params})
        request = Request(
            f"{API_BASE_URL}/{endpoint}?{query}",
            headers={"User-Agent": "CONSTANT/0.1 (PR.SOCIAL API client)"},
            method="GET",
        )
        try:
            with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                data = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise PrSocialApiError(f"réponse HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise PrSocialApiError("requête API impossible") from exc

        if not isinstance(data, dict):
            raise PrSocialApiError("réponse API invalide")
        error = data.get("error")
        if error:
            code = str(error)
            if not re.fullmatch(r"[a-z0-9_]+", code):
                code = "erreur_api_inconnue"
            retry_after = data.get("retry_after")
            if type(retry_after) is not int or retry_after < 0:
                retry_after = None
            raise PrSocialApiError(code, retry_after=retry_after)
        return data

    def services(self) -> list[dict]:
        data = self._get("services", {})
        services = data.get("services")
        if not isinstance(services, list) or not all(isinstance(item, dict) for item in services):
            raise PrSocialApiError("liste des services invalide")
        return services

    def accounts(self, *, platform: str = "instagram") -> list[dict]:
        data = self._get("accounts", {"platform": platform, "limit": 500})
        accounts = data.get("accounts")
        if not isinstance(accounts, list) or not all(isinstance(item, dict) for item in accounts):
            raise PrSocialApiError("liste des comptes invalide")
        return accounts

    def account_confirmation(self, username: str) -> dict:
        data = self._get("accounts/confirm", {"usernames": username})
        accounts = data.get("accounts")
        if not isinstance(accounts, list):
            raise PrSocialApiError("état de confirmation invalide")
        match = next(
            (
                item
                for item in accounts
                if isinstance(item, dict)
                and isinstance(item.get("username"), str)
                and item["username"].casefold() == username.casefold()
            ),
            None,
        )
        if match is None:
            raise PrSocialApiError("état de confirmation introuvable")
        return match

    def get_order(self, *, service_id: int, account_identity: str) -> dict:
        data = self._get(
            "getOrder",
            {"service_id": service_id, "account_identity": account_identity},
        )
        order = data.get("response")
        if (
            not isinstance(order, dict)
            or not isinstance(order.get("id"), int)
            or not isinstance(order.get("url"), str)
        ):
            raise PrSocialApiError("commande reçue invalide")
        return order

    def check_order(self, *, order_id: int, account_identity: str) -> dict:
        return self._get(
            "check",
            {"order_id": order_id, "account_identity": account_identity},
        )

    def ignore_order(self, *, order_id: int, account_identity: str) -> dict:
        return self._get(
            "ignore",
            {"order_id": order_id, "account_identity": account_identity},
        )
