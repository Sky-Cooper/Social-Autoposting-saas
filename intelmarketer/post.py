class Post:
    def __init__(self, post_id: str, access_token) -> None:
        self.post_id = post_id
        self.likes = None
        self.views = None
        self.saves = None
        self.comments = None
        self.shares = None
        self.reach = None
        self.url = None
        self.access_token = access_token

    def fetch_numerical_insights(self):
        pass

    def get_likes(self):

        return self.likes

    def get_views(self):

        return self.views

    def get_saved(self):

        return self.saves

    def get_comments(self):

        return self.comments

    def get_shares(self):
        return self.shares

    def get_reach(self):
        return self.reach

    def get_url(self):
        return self.url

    # TODO: Implement functions that will bring the insights of the post.
    # TODO: Implement functions that will react to a change in post, a new comment for example.
    # TODO: Find a way to delete posts manually, because this is not supported by GraphAPI.

    # TODO: Implement a instagram_post class (in another file instagram_post.py) that will inherit from this class
    # and get the insights from the Instagram Graph API.
