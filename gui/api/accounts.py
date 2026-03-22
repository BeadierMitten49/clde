import asyncio
import eel

from container import container
from event_loop import loop


def _run(coro):
    future = asyncio.run_coroutine_threadsafe(coro, loop)
    return future.result()


@eel.expose
def send_code(phone: str) -> dict:
    try:
        _run(container.import_account_phone.send_code(phone))
        return {"ok": True}
    except container.phone_login_service.PhoneNumberInvalidError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def confirm_code(phone: str, code: str) -> dict:
    try:
        account = _run(container.import_account_phone.confirm_code(phone, code))
        return {"ok": True, "account": {"id": account.id, "phone": account.phone, "status": account.status.value}}
    except container.phone_login_service.SessionPasswordNeededError:
        return {"ok": False, "error": "2fa_required"}
    except container.phone_login_service.CodeInvalid as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def confirm_2fa(phone: str, password: str) -> dict:
    try:
        account = _run(container.import_account_phone.confirm_2fa(phone, password))
        return {"ok": True, "account": {"id": account.id, "phone": account.phone, "status": account.status.value}}
    except container.phone_login_service.WrongPassword as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def get_accounts() -> dict:
    try:
        accounts = container.account_repository.get_all()
        return {
            "ok": True,
            "accounts": [
                {
                    "id": a.id,
                    "phone": a.phone,
                    "status": a.status.value,
                    "last_used_at": str(a.last_used_at),
                    "badges": container.account_badges_service.get_badges(a.id),
                }
                for a in accounts
            ]
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def delete_accounts(account_ids: list[int]) -> dict:
    try:
        for account_id in account_ids:
            container.delete_account.execute(account_id)
        return {"ok": True}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def change_account_status(account_id: int, status: str) -> dict:
    try:
        from domain.models.account import AccountStatus
        account = container.change_account_status.execute(account_id, AccountStatus(status))
        return {"ok": True, "account": {"id": account.id, "phone": account.phone, "status": account.status.value}}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def start_server_session(account_id: int) -> dict:
    try:
        _run(container.import_server_session.start(account_id))
        return {"ok": True}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def confirm_server_session(account_id: int) -> dict:
    try:
        _run(container.import_server_session.confirm(account_id))
        _run(container.import_server_session.finish(account_id))
        return {"ok": True}
    except container.import_server_session.SessionPasswordNeededError:
        return {"ok": False, "error": "2fa_required"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def confirm_server_session_2fa(account_id: int, password: str) -> dict:
    try:
        _run(container.import_server_session.confirm_2fa(account_id, password))
        return {"ok": True}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}
