import asyncio
import eel

from container import container
from event_loop import loop


def _run(coro):
    future = asyncio.run_coroutine_threadsafe(coro, loop)
    return future.result()


@eel.expose
def get_channels() -> dict:
    try:
        channels = container.channel_repository.get_all()
        return {
            "ok": True,
            "channels": [
                {
                    "id": c.id,
                    "tg_channel_id": c.tg_channel_id,
                    "username": c.username,
                    "account_id": c.account_id,
                    "model_id": c.model_id,
                    "status": c.status.value,
                    "created_at": str(c.created_at),
                }
                for c in channels
            ]
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def create_channel(account_id: int, model_id: int, title: str, username: str, photo_base64: str | None = None, main_channel_id: int | None = None) -> dict:
    import base64, io
    try:
        photo_bytes = io.BytesIO(base64.b64decode(photo_base64)) if photo_base64 else None

        channel = _run(container.create_channel.execute(
            account_id=account_id,
            model_id=model_id,
            title=title,
            username=username,
            photo_bytes=photo_bytes,
            main_channel_id=main_channel_id,
        ))
        return {"ok": True, "channel": {"id": channel.id, "username": channel.username}}
    except container.create_channel_service.UsernameInvalidError as e:
        return {"ok": False, "error": str(e)}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def register_existing_channel(link: str, account_id: int, model_id: int, main_channel_id: int | None = None) -> dict:
    try:
        channel = _run(container.register_existing_channel.execute(
            link=link,
            account_id=account_id,
            model_id=model_id,
            main_channel_id=main_channel_id,
        ))
        return {"ok": True, "channel": {"id": channel.id, "username": channel.username}}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def delete_channels(channel_ids: list) -> dict:
    try:
        for channel_id in channel_ids:
            container.delete_channel.execute(channel_id)
        return {"ok": True}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def send_post(channel_id: int, text: str, media_base64: list | None = None) -> dict:
    import base64, io
    try:
        media_bytes = None
        if media_base64:
            media_bytes = [io.BytesIO(base64.b64decode(m)) for m in media_base64]

        _run(container.send_post.execute(
            channel_id=channel_id,
            text=text,
            media=media_bytes,
        ))
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def change_channel_main(channel_id: int, main_channel_id: int | None) -> dict:
    try:
        _run(container.change_channel_main.execute(channel_id, main_channel_id))
        return {"ok": True}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}
