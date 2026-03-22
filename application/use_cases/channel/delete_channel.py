from domain.repositories.channel_repository import ChannelRepository


class DeleteChannel:

    def __init__(self, channel_repository: ChannelRepository):
        self._channel_repository = channel_repository

    def execute(self, channel_id: int) -> None:
        channel = self._channel_repository.get_by_id(channel_id)
        if channel is None:
            raise ValueError(f"Канал {channel_id} не найден")
        self._channel_repository.delete(channel_id)
