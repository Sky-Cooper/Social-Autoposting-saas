from .campaign import Campaign
from facebook_business.exceptions import FacebookRequestError
from facebook_business.adobjects.campaign import Campaign as FBCampaign
from .money import Money
from .exceptions import CampaignFailedFetchInsights, FailedOperation
from .utils import get_class_members


class FacebookCampaign(Campaign):
    class CampaignObjective:
        outcome_app_promotion = "OUTCOME_APP_PROMOTION"
        outcome_awareness = "OUTCOME_AWARENESS"
        outcome_engagement = "OUTCOME_ENGAGEMENT"
        outcome_leads = "OUTCOME_LEADS"
        outcome_sales = "OUTCOME_SALES"
        outcome_traffic = "OUTCOME_TRAFFIC"

    objectives_upper = get_class_members(CampaignObjective, lambda cls: cls.upper())
    objectives_lower = get_class_members(CampaignObjective)

    def __init__(
        self,
        objective: str,
        campaign_name: str | None = None,
        daily_budget: Money | None = None,
        campaign_id: any = None,
    ) -> None:
        super().__init__(
            campaign_name=campaign_name,
            objective=objective,
            daily_budget=daily_budget,
            campaign_id=campaign_id,
        )
        self.campaign = FBCampaign(self.campaign_id)

    def get_campaign_id(self):
        return self.campaign_id

    def get_campaign_total_spent(self) -> Money:
        try:
            insights = self.campaign.get_insights(fields=["spend"])

            ret = Money(amount=0)

            for insight in insights:
                ret.amount += float(insight["spend"])

            return ret
        except FacebookRequestError as e:
            raise CampaignFailedFetchInsights(campaign_id=self.campaign_id)

    def get_campaign_daily_budget(self) -> Money:
        try:
            response = self.campaign.api_get(fields=[FBCampaign.Field.daily_budget])

            if not "daily_budget" in response:
                return Money(amount=0)

            return Money(amount=float(response["daily_budget"]) / 100)
        except FacebookRequestError as e:
            raise FailedOperation("facebook_campaign_get_campaign_daily_budget")

    def set_campaign_daily_budget(self, daily_budget: Money) -> bool:
        try:
            self.campaign.api_update(
                params={FBCampaign.Field.daily_budget: daily_budget.amount * 100}
            )
        except FacebookRequestError as e:
            raise FailedOperation("facebook_campaign_set_campaign_daily_budget")

    def has_ab_testing(self) -> bool:
        # TODO: Check if campaign has AB testing.
        pass

    def pause_campaign(self) -> bool:
        try:
            self.campaign.api_update(params={FBCampaign.Field.status, "PAUSED"})
        except FacebookRequestError as e:
            raise FailedOperation("facebook_campaign_pause_campaign")

    def activate_campaign(self) -> bool:
        try:
            self.campaign.api_update(params={FBCampaign.Field.status, "ACTIVE"})
        except FacebookRequestError as e:
            raise FailedOperation("facebook_campaign_activate_campaign")

    def has_daily_budget(self) -> bool:
        try:
            response = self.campaign.api_get(fields=[FBCampaign.Field.daily_budget])

            return FBCampaign.Field.daily_budget in response
        except FacebookRequestError as e:
            raise FailedOperation("facebook_campaign_has_daily_budget")

    def get_campaign_objective(self) -> str:
        try:
            response = self.campaign.api_get(fields=[FBCampaign.Field.objective])

            return response[FBCampaign.Field.objective]
        except FacebookRequestError as e:
            raise FailedOperation("facebook_campaign_get_campaign_objective")