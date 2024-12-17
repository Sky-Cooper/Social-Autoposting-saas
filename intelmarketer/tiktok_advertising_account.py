import business_api_client
from business_api_client.rest import ApiException

from .account import Account
from .exceptions import (
    AdvertisingAccountFailedAuthentication,
    AdvertisingAccountNotInitialized,
)


class TiktokAdAccountInfo:
    def __init__(
        self, access_token: str, app_id: str, app_secret: str, advertiser_id: str
    ):
        self.access_token = access_token
        self.app_id = app_id
        self.app_secret = app_secret
        self.advertiser_id = advertiser_id


class TiktokAdAccount(Account):
    def __init__(
        self, access_token: str, app_id: str, app_secret: str, advertiser_id: str
    ):
        self.access_token = access_token
        self.app_id = app_id
        self.app_secret = app_secret
        self.advertiser_id = advertiser_id

    def authenticate_account(self) -> bool:
        body = business_api_client.AdvertiserUpdateBody()
        api_instance = business_api_client.AccountApi(business_api_client.ApiClient())

        try:
            response = api_instance.advertiser_update(self.access_token, body=body)
        except ApiException as e:
            if e.status != 200:
                return False
        except Exception:
            raise AdvertisingAccountFailedAuthentication()

        self._is_authenticated = True

    def get_account(self) -> TiktokAdAccountInfo:
        return TiktokAdAccountInfo(
            access_token=self.access_token,
            advertiser_id=self.advertiser_id,
            app_secret=self.app_secret,
            app_id=self.app_id,
        )

    def get_account_id(self) -> any:
        return self.advertiser_id

    def get_number_of_running_campaigns(self) -> int:
        if self._is_authenticated:
            raise AdvertisingAccountNotInitialized()

        ret: int = 0
        api_instance = business_api_client.CampaignCreationApi()

        try:
            result = api_instance.campaign_get(
                self.advertiser_id, self.access_token, fields=["campaign_id"]
            )
        except ApiException as e:
            pass

        return ret
