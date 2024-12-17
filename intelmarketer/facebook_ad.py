from intelmarketer.ad import Ad, AdGroup
from facebook_business.adobjects.ad import Ad as FBAd
from facebook_business.exceptions import FacebookRequestError

from intelmarketer.exceptions import FailedOperation
from intelmarketer.status import Status


class FacebookAd(Ad):
    def __init__(self, name: str, adgroup: AdGroup, ad_id: str, status: str):
        super().__init__(name, adgroup, ad_id)
        self.ad = FBAd(ad_id)

    def delete(self):
        try:
            self.ad.remote_delete()
        except FacebookRequestError:
            raise FailedOperation("facebook_ad_delete")

    def update_creative(self, creative: str):
        try:
            self.ad.remote_update({
                FBAd.Field.creative: {
                    "creative_id": creative
                }
            })
        except FacebookRequestError:
            raise FailedOperation("facebook_ad_update_creative")

    def activate_ad(self):
        try:
            self.ad.remote_update({
                FBAd.Field.status: Status.active
            })

        except FacebookRequestError:
            raise FailedOperation("facebook_ad_activate_ad")

    def pause_ad(self):
        try:
            self.ad.remote_update({
                FBAd.Field.status: Status.paused
            })

        except FacebookRequestError:
            raise FailedOperation("facebook_ad_pause_ad")
