import os
import sys

sys.path.append(os.getcwd())
import unittest
from intelmarketer.media_source import MediaSource


class MediaSourceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.paths = [
            "https://docs.python-guide.org/_images/33907151224_0574e7dfc2_k_d.jpg"
        ] * 5

    def test_media_source(self):
        def load_images(source: str, destination: str):
            return True

        media_source = MediaSource(
            paths=self.paths,
            destination=os.path.join(os.getcwd(), "sources"),
            load_method=load_images,
        )

        media_source.prepare_destination()
        self.assertTrue(os.path.exists(os.path.join(os.getcwd(), "sources")))

        self.assertTrue(media_source.validate_sources())
        self.assertTrue(media_source.check_destination())
        self.assertListEqual(media_source.load_sources(failed_ok=True), self.paths)


if __name__ == "__main__":
    unittest.main()
