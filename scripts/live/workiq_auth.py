"""Sign the presenter in to Work IQ and keep the sign-in for the next run.

Work IQ answers only as a signed-in user. The sample's customer-owned Microsoft Entra app (a public client that holds the
WorkIQAgent.Ask permission, admin-consented) is the client. The user signs in once, in a browser or with a device code, and
azure-identity keeps the refresh token in the operating system's encrypted token cache. The account record it returns (a
username and tenant, no secret) is saved next to the demo's other local state, so every later run, including the smoke test,
gets a token silently.

Run it directly to sign in from a terminal:  python workiq_auth.py --env-file <sample .env> [--device-code] [--status]
"""
from __future__ import annotations

import argparse
import sys
import threading
from pathlib import Path
from typing import Any, Callable

import iq_common as common
from iq_lanes import WORK_IQ_SCOPE, SetupRequired, SignInRequired

CACHE_NAME = "microsoft-iq-showcase-work-iq"
DEFAULT_RECORD = Path(__file__).resolve().parents[2] / "work-iq-signin.local.json"
NOT_SET_UP = "The Work IQ app is not set up (WORK_IQ_SEARCH_ENTRA_APP_ID is missing). Run live-demo.ps1 -Action WorkIqSetup."


def build_credential(client_id: str, tenant_id: str, record: Any, *, device_code: bool, interactive: bool,
                     prompt: Callable | None = None):
    """An azure-identity credential for the Work IQ client app, backed by the encrypted persistent token cache."""
    from azure.identity import DeviceCodeCredential, InteractiveBrowserCredential, TokenCachePersistenceOptions

    options = {"client_id": client_id, "tenant_id": tenant_id, "authentication_record": record,
               "cache_persistence_options": TokenCachePersistenceOptions(name=CACHE_NAME),
               "disable_automatic_authentication": not interactive}
    if device_code:
        return DeviceCodeCredential(prompt_callback=prompt, **options)
    return InteractiveBrowserCredential(**options)


def load_record(text: str) -> Any:
    from azure.identity import AuthenticationRecord

    return AuthenticationRecord.deserialize(text)


class WorkIqSignIn:
    """The presenter's Work IQ sign-in: silent tokens from the saved account, and a way to sign in again."""

    def __init__(self, client_id: str, tenant_id: str, record_path: Path = DEFAULT_RECORD, *,
                 credential_factory: Callable[..., Any] = build_credential,
                 record_loader: Callable[[str], Any] | None = None) -> None:
        self.client_id, self.tenant_id, self.record_path = client_id, tenant_id, Path(record_path)
        self._factory = credential_factory
        self._load = record_loader or load_record
        self._lock = threading.Lock()
        self._pending: dict | None = None
        self._error = ""

    @property
    def configured(self) -> bool:
        return bool(self.client_id and self.tenant_id)

    def _record(self) -> Any:
        if not self.record_path.exists():
            return None
        return self._load(self.record_path.read_text(encoding="utf-8"))

    def _account(self) -> str:
        try:
            record = self._record()
        except Exception:  # noqa: BLE001 - an unreadable record simply means nobody is signed in
            return ""
        return getattr(record, "username", "") if record else ""

    def token(self) -> str:
        """A Work IQ access token for the saved account, without any prompt. Raises SetupRequired when the app is missing and
        SignInRequired when nobody has signed in, or the saved sign-in no longer works."""
        if not self.configured:
            raise SetupRequired(NOT_SET_UP)
        try:
            record = self._record()
        except Exception as error:  # noqa: BLE001
            raise SignInRequired(f"The saved Work IQ sign-in could not be read ({type(error).__name__}); sign in again.") from error
        if record is None:
            raise SignInRequired("Nobody has signed in to Work IQ yet. Choose Sign in, or run live-demo.ps1 -Action SignIn.")
        credential = self._factory(self.client_id, self.tenant_id, record, device_code=False, interactive=False)
        try:
            return credential.get_token(WORK_IQ_SCOPE).token
        except Exception as error:  # noqa: BLE001
            raise SignInRequired(f"The saved Work IQ sign-in no longer works ({type(error).__name__}); sign in again.") from error

    def status(self) -> dict:
        with self._lock:
            pending, error = dict(self._pending) if self._pending else None, self._error
        account = self._account()
        return {"configured": self.configured, "signedIn": bool(account) and not pending, "account": account,
                "pending": pending, "error": error}

    def _remember_device_code(self, uri: str, code: str, expires_on: Any) -> None:
        with self._lock:
            self._pending = {"method": "device", "verificationUri": uri, "userCode": code}

    def authenticate(self, *, device_code: bool = False, announce: Callable[[str], None] | None = None) -> str:
        """Sign in (blocking), save the account and return its username."""

        def show_code(uri: str, code: str, expires_on: Any) -> None:
            self._remember_device_code(uri, code, expires_on)
            if announce:
                announce(f"Open {uri} and enter the code {code}")

        credential = self._factory(self.client_id, self.tenant_id, None, device_code=device_code, interactive=True,
                                   prompt=show_code if device_code else None)
        record = credential.authenticate(scopes=[WORK_IQ_SCOPE])
        self.record_path.write_text(record.serialize(), encoding="utf-8")
        return getattr(record, "username", "")

    def begin(self, *, device_code: bool = False) -> dict:
        """Start a sign-in on a background thread; poll status() to see it finish. One sign-in runs at a time."""
        if not self.configured:
            raise SetupRequired(NOT_SET_UP)
        with self._lock:
            if self._pending:
                return dict(self._pending)
            self._pending, self._error = {"method": "device" if device_code else "browser"}, ""

        def work() -> None:
            failure = ""
            try:
                self.authenticate(device_code=device_code)
            except Exception as error:  # noqa: BLE001
                failure = f"{type(error).__name__}: {str(error)[:240]}"
            with self._lock:
                self._pending, self._error = None, failure

        threading.Thread(target=work, name="work-iq-sign-in", daemon=True).start()
        return {"method": "device" if device_code else "browser"}


def from_settings(record_path: Path | None = None) -> WorkIqSignIn:
    tenant = common.setting("WORK_IQ_SEARCH_ENTRA_TENANT_ID") or common.setting("AZURE_TENANT_ID")
    return WorkIqSignIn(common.setting("WORK_IQ_SEARCH_ENTRA_APP_ID"), tenant, record_path or DEFAULT_RECORD)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sign in to Work IQ and keep the sign-in for the live app and the smoke test.")
    parser.add_argument("--env-file", required=True, help="The .env file the sample generated during provisioning.")
    parser.add_argument("--device-code", action="store_true", help="Sign in with a code you type at a Microsoft page, not a browser window.")
    parser.add_argument("--status", action="store_true", help="Report whether a saved sign-in works, and change nothing.")
    args = parser.parse_args(argv)
    common.load_settings(Path(args.env_file))
    sign_in = from_settings()
    if not sign_in.configured:
        print("The Work IQ app is not set up: WORK_IQ_SEARCH_ENTRA_APP_ID is missing. Run live-demo.ps1 -Action WorkIqSetup first.")
        return 2
    if args.status:
        try:
            sign_in.token()
        except SignInRequired as error:
            print(f"Not signed in: {error}")
            return 1
        print(f"Signed in as {sign_in.status()['account']}; a Work IQ token was issued silently.")
        return 0
    username = sign_in.authenticate(device_code=args.device_code, announce=print)
    print(f"Signed in to Work IQ as {username}. The sign-in is saved for the live app and the smoke test.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
