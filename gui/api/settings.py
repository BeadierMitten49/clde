import eel

from container import container


@eel.expose
def get_settings() -> dict:
    try:
        return {
            "ok": True,
            "telegram": {
                "api_id": container.telegram_settings.get_api_id() or "",
                "api_hash": container.telegram_settings.get_api_hash() or "",
            },
            "channel_templates": {
                "title_template": container.channel_template_settings.get_title_template(),
                "username_template": container.channel_template_settings.get_username_template(),
            },
            "post_templates": {
                "text_template": container.post_template_settings.get_text_template(),
            },
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def save_settings(
    api_id: str,
    api_hash: str,
    channel_title_template: str,
    channel_username_template: str,
    post_text_template: str,
) -> dict:
    try:
        if api_id:
            container.telegram_settings.set_api_id(int(api_id))
        if api_hash:
            container.telegram_settings.set_api_hash(api_hash)
        container.channel_template_settings.set_title_template(channel_title_template)
        container.channel_template_settings.set_username_template(channel_username_template)
        container.post_template_settings.set_text_template(post_text_template)
        return {"ok": True}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def get_channel_defaults(model_id: int) -> dict:
    try:
        model = container.model_repository.get_by_id(model_id)
        if model is None:
            return {"ok": False, "error": "Модель не найдена"}
        return {
            "ok": True,
            "title": container.channel_template_settings.render_title(model),
            "username": container.channel_template_settings.render_username(model),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def get_post_defaults() -> dict:
    try:
        return {
            "ok": True,
            "text": container.post_template_settings.get_text_template(),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}
