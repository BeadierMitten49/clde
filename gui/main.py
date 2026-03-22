import eel

import event_loop  # noqa — starts the loop
from container import container
import api.accounts
import api.models
import api.channels
import api.main_channels
import api.settings

eel.init("web")


def start():
    eel.start("index.html", size=(1280, 800))


if __name__ == "__main__":
    start()
