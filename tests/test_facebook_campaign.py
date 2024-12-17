import os
import sys

sys.path.append(os.getcwd())

from intelmarketer.facebook_advertising_account import FacebookAdAccount
from intelmarketer.facebook_campaign import FacebookCampaign
from intelmarketer.money import Money
from intelmarketer.status import Status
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


class FacebookCampaignTests(unittest.TestCase):
    def test_get_campaign_total_spent(self):
        campaign = account.create_campaign(
            campaign_name="TEST_CAMPAIGN",
            status=Status.paused,
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            # daily_budget=Money(amount=10),
        )

        self.assertEqual(campaign.get_campaign_total_spent().amount, 0)

        account.delete_campaign(campaign)

    def test_get_campaign_daily_budget(self):
        campaign = account.create_campaign(
            campaign_name="TEST_CAMPAIGN",
            status=Status.paused,
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            # daily_budget=Money(amount=10),
        )

        self.assertEqual(campaign.get_campaign_daily_budget().amount, 0)

        account.delete_campaign(campaign)

    def test_set_campaign_daily_budget(self):
        campaign = account.create_campaign(
            campaign_name="TEST_CAMPAIGN",
            status=Status.paused,
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            daily_budget=Money(amount=10),
        )

        self.assertEqual(campaign.get_campaign_daily_budget().amount, 10)

        campaign.set_campaign_daily_budget(Money(amount=20))

        self.assertEqual(campaign.get_campaign_daily_budget().amount, 20)

        account.delete_campaign(campaign)

    def test_set_campaign_has_no_daily_budget(self):
        campaign = account.create_campaign(
            campaign_name="TEST_CAMPAIGN",
            status=Status.paused,
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            # daily_budget=Money(amount=10),
        )

        campaign.set_campaign_daily_budget(Money(amount=20))

        account.delete_campaign(campaign)

    def test_has_daily_budget(self):
        campaign = account.create_campaign(
            campaign_name="TEST_CAMPAIGN",
            status=Status.paused,
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            # daily_budget=Money(amount=10),
        )

        self.assertFalse(campaign.has_daily_budget)

        account.delete_campaign(campaign)


if __name__ == "__main__":
    unittest.main()
