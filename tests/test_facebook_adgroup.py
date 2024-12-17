from intelmarketer.facebook_advertising_account import FacebookAdAccount
from intelmarketer.campaign import Campaign
from intelmarketer.adgroup import AdGroup
from intelmarketer.money import Money
from intelmarketer.status import Status
from intelmarketer.facebook_campaign import FacebookCampaign
from intelmarketer.facebook_adgroup import FacebookAdgroup
import unittest
from dotenv import load_dotenv
import os

load_dotenv(".env")

access_token = os.environ.get("ACCESS_TOKEN")
app_secret = os.environ.get("APP_SECRET")
app_id = os.environ.get("APP_ID")
ad_account_id = os.environ.get("AD_ACCOUNT_ID")

account = FacebookAdAccount(
    access_token=access_token,
    app_secret=app_secret,
    app_id=app_id,
    ad_account_id=ad_account_id,
)

account.authenticate_account()


class FacebookAdgroupTests(unittest.TestCase):
    def test_create_adgroup(self):
        pass
