import urllib.parse
from .media_source import MediaSource
from .exceptions import FailedOperation
from .post import Post
import urllib
import requests

# TODO: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/content-publishing/#reels-posts


class InstagramPage:
    def __init__(
        self,
        page_id: str,
        username: str,
        page_name: str,
        business_account_id: str,
        category: str = None,
        profile_pic: MediaSource = None,
        followers: int = None,
        follows: int = None,
        website: int = None,
        access_token: str = None,
    ) -> None:
        self.page_id: str = page_id
        self.business_account_id: str = business_account_id
        self.category: str = category
        self.page_name: str = page_name
        self.username: str = username
        self.profile_pic: MediaSource = profile_pic
        self.followers: int = followers
        self.follows: int = follows
        self.website: int = website
        self.access_token: str = access_token

    def create_photo_post(
        self,
        url: str,
        caption: str | None = None,
    ) -> Post | None:
        media_source = MediaSource(paths=[url])

        if not media_source.validate_sources():
            FailedOperation(code="instagram_page_create_photo_post")

        container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media?"
        )

        container_params = urllib.parse.urlencode(
            {
                "image_url": url,
                "caption": caption if not None else "",
                "access_token": self.access_token,
            }
        )

        container_response = requests.post(
            container_request_url + container_params
        ).json()

        if not "id" in container_response:
            raise FailedOperation(code="instagram_page_create_photo_post")

        container = container_response["id"]

        publish_container_request_url = f"https://graph.facebook.com/v21.0/{self.business_account_id}/media_publish?"

        publish_params = urllib.parse.urlencode(
            {"creation_id": container, "access_token": self.access_token}
        )

        publishing_response = requests.post(
            publish_container_request_url + publish_params
        ).json()

        if not "id" in publishing_response:
            print(publishing_response)
            raise FailedOperation(code="instagram_page_create_photo_post")

        return Post(publishing_response["id"])

    def create_video_post(
        self,
        url: str,
        caption: str | None = None,
    ) -> Post | None:
        media_source = MediaSource(paths=[url])

        if not media_source.validate_sources():
            FailedOperation(code="instagram_page_create_photo_post")

        container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media?"
        )

        container_params = urllib.parse.urlencode(
            {
                "video_url": url,
                "caption": caption if not None else "",
                "access_token": self.access_token,
            }
        )

        container_response = requests.post(
            container_request_url + container_params
        ).json()

        if not "id" in container_response:
            raise FailedOperation(code="instagram_page_create_photo_post")

        container = container_response["id"]

        publish_container_request_url = f"https://graph.facebook.com/v21.0/{self.business_account_id}/media_publish?"

        publish_params = urllib.parse.urlencode(
            {"creation_id": container, "access_token": self.access_token}
        )

        publishing_response = requests.post(
            publish_container_request_url + publish_params
        ).json()

        if not "id" in publishing_response:
            raise FailedOperation(code="instagram_page_create_photo_post")

        return Post(publishing_response["id"])

    # TODO: Write a function that creates carousels, reels, stories.
