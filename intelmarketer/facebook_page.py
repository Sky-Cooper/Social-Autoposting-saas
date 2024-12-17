import urllib.parse
from facebook_business.adobjects.page import Page
from facebook_business.exceptions import FacebookRequestError
from .media_source import MediaSource
from .exceptions import FailedOperation
from .post import Post
import urllib
import requests

# https://developers.facebook.com/docs/pages-api/posts/#publish-a-photo

class FacebookPage:
    def __init__(
        self,
        page_id: str,
        page_name: str,
        business_account_id: str,
        category: str = None,
        username: str = None,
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

    # INFO: Creating posts for facebook business accounts in facebook graph API is deprecated.