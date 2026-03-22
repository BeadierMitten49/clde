from domain.repositories.settings_repository import SettingsRepository
from domain.models.model import Model

CATEGORY = "channel_templates"

DEFAULT_TITLE_TEMPLATE = "{model_name}"
DEFAULT_USERNAME_TEMPLATE = "{username_variant}"


class ChannelTemplateSettings:

    def __init__(self, repository: SettingsRepository):
        self._repository = repository

    def get_title_template(self) -> str:
        return self._repository.get("title_template", CATEGORY) or DEFAULT_TITLE_TEMPLATE

    def set_title_template(self, value: str) -> None:
        self._repository.set("title_template", value, CATEGORY)

    def get_username_template(self) -> str:
        return self._repository.get("username_template", CATEGORY) or DEFAULT_USERNAME_TEMPLATE

    def set_username_template(self, value: str) -> None:
        self._repository.set("username_template", value, CATEGORY)

    def render_title(self, model: Model) -> str:
        template = self.get_title_template()
        return template.format_map({
            "model_name": model.name,
            "username_variant": model.username_variants[0] if model.username_variants else model.name.lower(),
        })

    def render_username(self, model: Model) -> str:
        template = self.get_username_template()
        return template.format_map({
            "model_name": model.name.lower().replace(" ", "_"),
            "username_variant": model.username_variants[0] if model.username_variants else model.name.lower(),
        })
