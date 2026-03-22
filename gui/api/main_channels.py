import asyncio
import eel

from container import container
from event_loop import loop


def _run(coro):
    future = asyncio.run_coroutine_threadsafe(coro, loop)
    return future.result()


@eel.expose
def get_main_channels() -> dict:
    try:
        channels = container.main_channel_repository.get_all()
        return {
            "ok": True,
            "channels": [
                {
                    "id": c.id,
                    "tg_channel_id": c.tg_channel_id,
                    "username": c.username,
                    "status": c.status.value,
                    "account_id": c.account_id,
                    "current_link": c.current_link,
                }
                for c in channels
            ]
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def create_main_channel(account_id: int, title: str, username: str) -> dict:
    try:
        channel = _run(container.create_main_channel.execute(
            account_id=account_id,
            title=title,
            username=username,
        ))
        return {"ok": True, "channel": {"id": channel.id, "username": channel.username}}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def register_existing_main_channel(link: str, account_id: int) -> dict:
    try:
        channel = _run(container.register_existing_main_channel.execute(
            link=link,
            account_id=account_id,
        ))
        return {"ok": True, "channel": {"id": channel.id, "username": channel.username}}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def send_main_post(channel_id: int, text: str, media_base64: list | None = None) -> dict:
    import base64, io
    try:
        media_bytes = None
        if media_base64:
            media_bytes = [io.BytesIO(base64.b64decode(m)) for m in media_base64]

        _run(container.send_main_post.execute(
            channel_id=channel_id,
            text=text,
            media=media_bytes,
        ))
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def delete_main_channels(channel_ids: list) -> dict:
    try:
        for channel_id in channel_ids:
            _run(container.delete_main_channel.execute(channel_id))
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}
