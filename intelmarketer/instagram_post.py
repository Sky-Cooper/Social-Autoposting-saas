from intelmarketer.post import Post
from intelmarketer.exceptions import FailedOperation
import requests


class InstagramPost(Post):
    def __init__(self, post_id, access_token):
        super().__init__(post_id, access_token)

    def fetch_numerical_insights(self) -> None:
        # TODO: Enhance implementation.
        insights_request_url = (
            f"https://graph.facebook.com/v21.0/{self.post_id}/insights"
        )

        metrics = "reach,likes,comments,shares"

        insight_response = requests.get(
            insights_request_url,
            params={
                "metric": metrics,
                "access_token": self.access_token,
            },
        ).json()

        if "data" not in insight_response:
            raise FailedOperation(code="instagram_page_get_post_insights")

        views_metrics = next(
            (
                item
                for item in insight_response["data"]
                if item["name"] == "impressions"
            ),
            None,
        )

        self.views = views_metrics

        comments_metrics = next(
            (item for item in insight_response["data"] if item["name"] == "comments"),
            None,
        )

        self.comments = comments_metrics

        reach_metrics = next(
            (item for item in insight_response["data"] if item["name"] == "reach"), None
        )

        self.reach = reach_metrics

        likes_metrics = next(
            (item for item in insight_response["data"] if item["name"] == "likes"), None
        )

        self.likes = likes_metrics

        saves_metrics = next(
            (item for item in insight_response["data"] if item["name"] == "saves"), None
        )

        self.saves = saves_metrics

        shares_metrics = next(
            (item for item in insight_response["data"] if item["name"] == "shares"),
            None,
        )

        self.shares = shares_metrics

    # TODO: Write a method that brings the content of a post by its id.
    # GET f"https://graph.facebook.com/v21.0/{self.business_account_id}/{post_id}?fields=media_type,media_url,caption,thumbnail_url,permalink&access_token={self.access_token}"
    # and extract the content of the post.

    def fetch_post_content(self, reel: bool = False) -> None:
        # TODO: Enhance implementation.
        insights_request_url = f"https://graph.facebook.com/v21.0/{self.post_id}"

        fields = "media_type,media_url,caption,thumbnail_url,permalink"

        insight_response = requests.get(
            insights_request_url,
            params={
                "fields": fields,
                "access_token": self.access_token,
            },
        ).json()

        try:
            self.media_type = insight_response["media_type"]
            self.media_url = insight_response["media_url"]
            self.caption = insight_response["caption"]
            self.permalink = insight_response["permalink"]
            if reel:
                self.thumbnail = insight_response["thumbnail_url"]
        except Exception:
            raise FailedOperation(code="instagram_page_fetch_post_content")
