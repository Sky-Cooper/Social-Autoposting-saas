import urllib.parse
from .media_source import MediaSource, MediaType
from .exceptions import FailedOperation
from .post import Post
from .instagram_post import InstagramPost

# import urllib
import requests
import time
import json
import os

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

    def publish_container(self, container_id: str) -> Post:
        publish_container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media_publish"
        )

        publish_response = requests.post(
            publish_container_request_url,
            json={"creation_id": container_id, "access_token": self.access_token},
        ).json()

        if not "id" in publish_response:
            raise FailedOperation(code="instagram_page_publish_container")

        post = InstagramPost(publish_response["id"])

        return post

    def create_photo_post(
        self,
        url: str,
        caption: str | None = None,
    ) -> tuple[Post | None, str]:
        media_source = MediaSource(paths=[url])

        if not media_source.validate_sources():
            FailedOperation(code="instagram_page_create_photo_post")

        container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media"
        )

        container_response = requests.post(
            container_request_url,  # + container_params
            json={
                "image_url": url,
                "caption": caption if not None else "",
                "access_token": self.access_token,
            },
        ).json()

        if not "id" in container_response:
            raise FailedOperation(code="instagram_page_create_photo_post")

        container = container_response["id"]

        publish_container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media_publish"
        )

        publishing_response = requests.post(
            publish_container_request_url,
            json={"creation_id": container, "access_token": self.access_token},
        ).json()

        publishing_response_id = (
            publishing_response["id"]
            if publishing_response.get("id") is not None
            else None
        )

        print(publishing_response_id)

        return (
            InstagramPost(
                (
                    publishing_response["id"]
                    if publishing_response.get("id") is not None
                    else None
                ),
                self.access_token,
            ),
            container,
        )

    def validate_video_container(self, video_container: str) -> bool:
        container_media_status = f"https://graph.facebook.com/v19.0/{video_container}?"

        container_media_status_params = urllib.parse.urlencode(
            {
                "access_token": self.access_token,
                "fields": "id,status,status_code,video_status",
            }
        )

        status_response = requests.get(
            container_media_status + container_media_status_params
        ).json()

        try:
            uploading_phase_state = (
                status_response.get("video_status", {})
                .get("uploading_phase", {})
                .get("status")
            )
            processing_phase_state = (
                status_response.get("video_status", {})
                .get("processing_phase", {})
                .get("status")
            )

            if (
                uploading_phase_state == "complete"
                and processing_phase_state == "complete"
            ):
                return True
        except:
            raise FailedOperation(code="instagram_page_validate_video_container")

        return False

    def create_reels_post(
        self,
        video_url: str,
        sleeping_time_seconds: float,
        max_count: int,
        caption: str | None = None,
    ) -> tuple[Post | None, str]:
        media_source = MediaSource(paths=[video_url])

        if not media_source.validate_sources():
            FailedOperation(code="instagram_page_create_reel")

        container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media?"
        )

        container_params = urllib.parse.urlencode(
            {
                "media_type": "REELS",
                "video_url": video_url,
                "caption": caption if not None else "",
                "access_token": self.access_token,
            }
        )

        container_response = requests.post(
            container_request_url + container_params
        ).json()

        container_id = container_response["id"]

        counter = 0

        while True:
            if self.validate_video_container(container_id) or counter >= max_count:
                break

            time.sleep(sleeping_time_seconds)
            counter += 1

        if not "id" in container_response:
            raise FailedOperation(code="instagram_page_reel_post")

        publish_container_request_url = f"https://graph.facebook.com/v21.0/{self.business_account_id}/media_publish?"

        publish_params = urllib.parse.urlencode(
            {"creation_id": container_id, "access_token": self.access_token}
        )

        publishing_response = requests.post(
            publish_container_request_url + publish_params
        ).json()

        return (
            InstagramPost(
                (
                    publishing_response["id"]
                    if publishing_response.get("id") is not None
                    else None
                ),
                self.access_token,
            ),
            container_id,
        )

    def validate_media_container(self, media_container: str) -> bool:
        container_media_status = f"https://graph.facebook.com/v21.0/{media_container}?"

        container_media_status_params = urllib.parse.urlencode(
            {
                "fields": "status_code",
                "access_token": self.access_token,
            }
        )

        status_response = requests.get(
            container_media_status + container_media_status_params
        ).json()

        try:
            status_code = status_response.get("status_code")

            if status_code == "FINISHED":
                return True

            elif status_code == "ERROR":
                raise FailedOperation(code="instagram_validate_media_container")

        except:
            raise FailedOperation(code="instagram_validate_media_container")

        return False

    def create_carousel_posts(
        self,
        urls: list[dict[str, str]],
        sleeping_time_seconds: float,
        max_counter: int,
        caption: str | None = None,
    ) -> tuple[Post | None, str]:
        _urls = [url["url"] for url in urls]
        media_source = MediaSource(paths=_urls)

        if not media_source.validate_sources():
            FailedOperation(code="instagram_page_create_carousel_posts")

        if len(_urls) > 10:

            FailedOperation(code="instagram_page_create_carousel_posts")

        carousel_containers_ids = []

        for url in urls:
            _media_type = url["media_type"]
            media_url = url["url"]

            container_request_url = (
                f"https://graph.facebook.com/v21.0/{self.business_account_id}/media"
            )

            _type = "image_url" if _media_type == MediaType.image else "video_url"
            media_type = None if _media_type == MediaType.image else "media_type"

            if media_type is None:
                container_params = {
                    _type: media_url,
                    "is_carousel_item": True,
                    "access_token": self.access_token,
                }
            else:
                container_params = {
                    _type: media_url,
                    "is_carousel_item": True,
                    media_type: "VIDEO",
                    "access_token": self.access_token,
                }

            container_response = requests.post(
                container_request_url, json=container_params
            ).json()

            if "id" not in container_response:

                raise FailedOperation(code="instagram_page_create_carousel_posts")

            container_id = container_response["id"]

            carousel_containers_ids.append(container_id)

        for container_id in carousel_containers_ids:
            counter = 0

            while True:
                if (
                    self.validate_media_container(container_id)
                    or counter >= max_counter
                ):
                    break

                time.sleep(sleeping_time_seconds)
                counter += 1

        carousel_container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media"
        )

        carousel_container_params = {
            "caption": caption if caption is not None else None,
            "media_type": "CAROUSEL",
            "children": carousel_containers_ids,
            "access_token": self.access_token,
        }

        carousel_container_response = requests.post(
            carousel_container_request_url, json=carousel_container_params
        ).json()

        if "id" not in carousel_container_response:

            raise FailedOperation(code="instagram_page_create_carousel_posts")

        carousel_container_id = carousel_container_response["id"]

        carousel_publish_container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media_publish"
        )

        carousel_publish_params = {
            "creation_id": carousel_container_id,
            "access_token": self.access_token,
        }

        time.sleep(sleeping_time_seconds)

        carousel_publish_response = requests.post(
            carousel_publish_container_request_url, json=carousel_publish_params
        ).json()

        return (
            InstagramPost(
                (
                    carousel_publish_response["id"]
                    if carousel_publish_response.get("id") is not None
                    else None
                ),
                self.access_token,
            ),
            carousel_container_id,
        )

    def create_story_post(
        self,
        url: dict[str, str],
        sleeping_time_seconds: float,
        max_counter: int,
    ) -> tuple[Post | None, str]:

        _url = url["url"]
        media_source = MediaSource(paths=[_url])
        _media_type = url["media_type"]

        if not media_source.validate_sources():
            FailedOperation(code="instagram_page_create_story_post")

        container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media"
        )

        _type = "image_url" if _media_type == MediaType.image else "video_url"

        container_response = requests.post(
            container_request_url,
            json={
                _type: _url,
                "media_type": "STORIES",
                "access_token": self.access_token,
            },
        ).json()

        if "id" not in container_response:
            raise FailedOperation(code="instagram_page_create_story_post")

        container_id = container_response["id"]

        publish_container_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media_publish"
        )

        counter = 0

        while True:
            if self.validate_media_container(container_id) or counter >= max_counter:
                break

            time.sleep(sleeping_time_seconds)
            counter += 1

        publish_response = requests.post(
            publish_container_request_url,
            json={"creation_id": container_id, "access_token": self.access_token},
        ).json()

        return (
            InstagramPost(
                (
                    publish_response["id"]
                    if publish_response.get("id") is not None
                    else None
                ),
                self.access_token,
            ),
            container_id,
        )

    # TODO: Write tests for this method.
    def get_all_posts(self, limit: int | None = 10) -> list[Post]:
        posts_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media"
        )

        _next_page = None

        posts_response = requests.get(
            posts_request_url,
            params={
                "limit": limit if limit is not None else 10,
                "access_token": self.access_token,
            },
        ).json()

        if "data" not in posts_response:
            raise FailedOperation(code="instagram_page_get_posts")

        posts: list[InstagramPost] = []

        for post in posts_response["data"]:
            posts.append(InstagramPost(post["id"], self.access_token))

        _next_page = posts_response.get("paging", {}).get("next")

        if _next_page is None:
            print("there is nothing in _next_page")

        while _next_page is not None:
            posts_response = requests.get(_next_page).json()
            _next_page = posts_response.get("paging", {}).get("next")

            for post in posts_response["data"]:
                posts.append(InstagramPost(post["id"], self.access_token))

        return posts

    def get_posts(self, limit: int | None = 10) -> list[Post]:
        posts_request_url = (
            f"https://graph.facebook.com/v21.0/{self.business_account_id}/media"
        )

        posts_response = requests.get(
            posts_request_url,
            params={
                "limit": limit,
                "access_token": self.access_token,
            },
        ).json()

        if "data" not in posts_response:
            raise FailedOperation(code="instagram_page_get_posts")

        posts: list[InstagramPost] = []

        for post in posts_response["data"]:
            posts.append(InstagramPost(post["id"], self.access_token))

        return posts
