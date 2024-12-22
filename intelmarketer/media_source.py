import typing, os
from urllib.parse import urlparse
from .exceptions import MediaIsLocal, MediaFailedLoad
import threading
import requests


class MediaType:
    image = "IMAGE"
    video = "VIDEO"
    gif = "GIF"


def path_is_local(url) -> bool:
    url_parsed = urlparse(url)
    if url_parsed.scheme in ("file", ""):
        return os.path.exists(url_parsed.path)

    return False


class MediaSource:
    def __init__(
        self,
        paths: list[str],
        destination: str | None = None,
        load_method: typing.Callable[[str, str], bool] | None = None,
    ) -> None:
        self.paths = paths
        self.destination = destination
        self.load_method = load_method
        self.cleaned = False
        self.active_sources = list()

    def prepare_destination(self) -> None:
        if self.destination:
            os.makedirs(self.destination, exist_ok=True)

    def validate_sources(self) -> bool:
        rets = [False] * len(self.paths)

        def validate(path: str, index: int) -> bool:
            if path_is_local(path) or len(path) == 0:
                raise MediaIsLocal()

            response = requests.get(path)

            if response.status_code != 200:
                rets[index] = False
                return

            rets[index] = True

        threads = [
            threading.Thread(target=validate, args=(self.paths[index], index))
            for index in range(len(self.paths))
        ]

        for index in range(len(self.paths)):
            threads[index].start()

        for index in range(len(self.paths)):
            threads[index].join()

        return not False in rets

    def check_destination(self):
        if self.destination:
            return os.path.exists(self.destination)

    def load_sources(self, failed_ok: bool):
        if self.destination and len(self.paths):
            for path in self.paths:
                if not self.load_method(path, self.destination):
                    if not failed_ok:
                        raise MediaFailedLoad(path)
                else:
                    self.active_sources.append(path)

            self.cleaned = False

            return self.active_sources

        return None

    # TODO: Implement cleaning sources.

    # def clean_destination(self, ignore_exc: bool) -> bool:
    #     for path in self.paths:
    #         if ignore_exc:
    #             try:
    #                 os.remove(path)
    #             except FileNotFoundError:
    #                 pass
    #         else:
    #             os.remove(path)
