from domain.repositories.settings_repository import SettingsRepository

CATEGORY = "post_templates"

DEFAULT_TEXT_TEMPLATE = "{main_channel_link}"


class PostTemplateSettings:

    def __init__(self, repository: SettingsRepository):
        self._repository = repository

    def get_text_template(self) -> str:
        return self._repository.get("text_template", CATEGORY) or DEFAULT_TEXT_TEMPLATE

    def set_text_template(self, value: str) -> None:
        self._repository.set("text_template", value, CATEGORY)

    def render_text(self, main_channel_link: str) -> str:
        template = self.get_text_template()
        return template.format_map({
            "main_channel_link": main_channel_link,
        })
