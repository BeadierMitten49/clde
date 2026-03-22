import eel

from container import container


@eel.expose
def get_models() -> dict:
    try:
        models = container.model_repository.get_all()
        return {
            "ok": True,
            "models": [
                {"id": m.id, "name": m.name, "username_variants": m.username_variants, "tags": m.tags}
                for m in models
            ]
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def create_model(name: str, username_variants: list, tags: list) -> dict:
    try:
        model = container.create_model.execute(name, username_variants, tags)
        return {"ok": True, "model": {"id": model.id, "name": model.name}}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@eel.expose
def delete_models(model_ids: list) -> dict:
    try:
        for model_id in model_ids:
            container.delete_model.execute(model_id)
        return {"ok": True}
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:
        return {"ok": False, "error": str(e)}
