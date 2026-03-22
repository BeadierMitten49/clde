from infrastructure.db.database import create_db_engine, create_session_factory, init_db
from infrastructure.db.repositories.account_repository import SQLiteAccountRepository
from infrastructure.db.repositories.session_repository import SQLiteSessionRepository
from infrastructure.db.repositories.model_repository import SQLiteModelRepository
from infrastructure.db.repositories.channel_repository import SQLiteChannelRepository
from infrastructure.db.repositories.badges_main_channel_repository import SQLiteBadgesMainChannelRepository
from infrastructure.db.repositories.channel_invite_link_repository import ChannelInviteLinkRepository
from infrastructure.db.repositories.settings_repository import SQLiteSettingsRepository
from infrastructure.db.repositories.server_session_repository import SQLiteServerSessionRepository
from infrastructure.settings.channel_template_settings import ChannelTemplateSettings
from infrastructure.settings.post_template_settings import PostTemplateSettings
from infrastructure.settings.telegram_settings import TelegramSettings
from infrastructure.badges.account_badges_service import AccountBadgesService
from infrastructure.telegram.login.phone_login_service import TelethonPhoneLoginService
from infrastructure.telegram.login.import_server_session_service import TelethonImportServerSessionService
from infrastructure.telegram.channel.create_channel_service import TelethonCreateChannelService
from infrastructure.telegram.channel.resolve_channel_service import TelethonResolveChannelService
from infrastructure.telegram.channel.post_channel_service import TelethonPostChannelService
from infrastructure.telegram.main_channel.create_main_channel_service import TelethonCreateMainChannelService
from infrastructure.telegram.main_channel.resolve_main_channel_service import TelethonResolveMainChannelService
from infrastructure.telegram.main_channel.invite_link_service import TelethonInviteLinkService
from application.use_cases.account.import_account_phone import ImportAccountPhone
from application.use_cases.account.delete_account import DeleteAccount
from application.use_cases.account.change_account_status import ChangeAccountStatus
from application.use_cases.account.import_server_session import ImportServerSession
from application.use_cases.model.create_model import CreateModel
from application.use_cases.model.delete_model import DeleteModel
from application.use_cases.channel.create_channel import CreateChannel
from application.use_cases.channel.delete_channel import DeleteChannel
from application.use_cases.channel.register_existing_channel import RegisterExistingChannel
from application.use_cases.channel.change_channel_main import ChangeChannelMain
from application.use_cases.post.send_post_with_template import SendPostWithTemplate
from application.use_cases.main_channel.create_main_channel import CreateMainChannel
from application.use_cases.main_channel.register_existing_main_channel import RegisterExistingMainChannel
from application.use_cases.main_channel.delete_main_channel import DeleteMainChannel
from application.use_cases.main_channel.generate_invite_link import GenerateInviteLink

DB_URL = "sqlite:///tg_manager.db"


class Container:

    def __init__(self):
        self._engine = create_db_engine(DB_URL)
        init_db(self._engine)
        self._session_factory = create_session_factory(self._engine)

        # Repositories
        self.account_repository = SQLiteAccountRepository(self._session_factory)
        self.session_repository = SQLiteSessionRepository(self._session_factory)
        self.server_session_repository = SQLiteServerSessionRepository(self._session_factory)
        self.model_repository = SQLiteModelRepository(self._session_factory)
        self.channel_repository = SQLiteChannelRepository(self._session_factory)
        self.main_channel_repository = SQLiteBadgesMainChannelRepository(self._session_factory)
        self.invite_link_repository = ChannelInviteLinkRepository(self._session_factory)
        self.settings_repository = SQLiteSettingsRepository(self._session_factory)

        # Settings
        self.telegram_settings = TelegramSettings(self.settings_repository)
        self.channel_template_settings = ChannelTemplateSettings(self.settings_repository)
        self.post_template_settings = PostTemplateSettings(self.settings_repository)

        # Badges
        self.account_badges_service = AccountBadgesService(
            server_session_repository=self.server_session_repository,
            main_channel_repository=self.main_channel_repository,
        )

    def _tg_config(self):
        return self.telegram_settings.get_config()

    @property
    def phone_login_service(self):
        return TelethonPhoneLoginService(self._tg_config())

    @property
    def import_server_session_service(self):
        return TelethonImportServerSessionService(self._tg_config())

    @property
    def create_channel_service(self):
        return TelethonCreateChannelService(self._tg_config())

    @property
    def resolve_channel_service(self):
        return TelethonResolveChannelService(self._tg_config())

    @property
    def post_channel_service(self):
        return TelethonPostChannelService(self._tg_config())

    @property
    def create_main_channel_service(self):
        return TelethonCreateMainChannelService(self._tg_config())

    @property
    def resolve_main_channel_service(self):
        return TelethonResolveMainChannelService(self._tg_config())

    @property
    def invite_link_service(self):
        return TelethonInviteLinkService(self._tg_config())

    @property
    def import_account_phone(self):
        return ImportAccountPhone(
            phone_login_service=self.phone_login_service,
            account_repository=self.account_repository,
            session_repository=self.session_repository,
        )

    @property
    def import_server_session(self):
        return ImportServerSession(
            account_repository=self.account_repository,
            session_repository=self.session_repository,
            server_session_repository=self.server_session_repository,
            import_server_session_service=self.import_server_session_service,
        )

    @property
    def delete_account(self):
        return DeleteAccount(
            account_repository=self.account_repository,
            session_repository=self.session_repository,
        )

    @property
    def change_account_status(self):
        return ChangeAccountStatus(account_repository=self.account_repository)

    @property
    def create_model(self):
        return CreateModel(model_repository=self.model_repository)

    @property
    def delete_model(self):
        return DeleteModel(model_repository=self.model_repository)

    @property
    def create_channel(self):
        return CreateChannel(
            channel_repository=self.channel_repository,
            main_channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            channel_service=self.create_channel_service,
            invite_link_service=self.invite_link_service,
            invite_link_repository=self.invite_link_repository,
        )

    @property
    def delete_channel(self):
        return DeleteChannel(channel_repository=self.channel_repository)

    @property
    def register_existing_channel(self):
        return RegisterExistingChannel(
            channel_repository=self.channel_repository,
            main_channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            resolve_channel_service=self.resolve_channel_service,
            invite_link_service=self.invite_link_service,
            invite_link_repository=self.invite_link_repository,
        )

    @property
    def change_channel_main(self):
        return ChangeChannelMain(
            channel_repository=self.channel_repository,
            main_channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            invite_link_service=self.invite_link_service,
            invite_link_repository=self.invite_link_repository,
        )

    @property
    def send_post(self):
        return SendPostWithTemplate(
            channel_repository=self.channel_repository,
            session_repository=self.session_repository,
            post_channel_service=self.post_channel_service,
            invite_link_repository=self.invite_link_repository,
        )

    @property
    def send_main_post(self):
        return SendPostWithTemplate(
            channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            post_channel_service=self.post_channel_service,
            invite_link_repository=self.invite_link_repository,
        )

    @property
    def create_main_channel(self):
        return CreateMainChannel(
            main_channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            create_main_channel_service=self.create_main_channel_service,
        )

    @property
    def register_existing_main_channel(self):
        return RegisterExistingMainChannel(
            main_channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            resolve_main_channel_service=self.resolve_main_channel_service,
        )

    @property
    def delete_main_channel(self):
        return DeleteMainChannel(
            main_channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            invite_link_service=self.invite_link_service,
            invite_link_repository=self.invite_link_repository,
        )

    @property
    def generate_invite_link(self):
        return GenerateInviteLink(
            channel_repository=self.channel_repository,
            main_channel_repository=self.main_channel_repository,
            session_repository=self.session_repository,
            invite_link_service=self.invite_link_service,
            invite_link_repository=self.invite_link_repository,
        )


container = Container()
