from .money import Money


class Campaign:
    class CampaignObjective:
        awareness = "AWARENESS"
        traffic = "TRAFFIC"
        engagement = "ENGAGEMENT"
        leads = "LEADS"
        app_promotion = "APP_PROMOTION"
        sales = "SALES"

        videos_views = "VIDEOS_VIEWS"
        community_interaction = "COMMUNITY_INTERACTION"
        lead_generation = "LEAD_GENERATION"
        website_conversion = "WEBSITE_CONVERSION"

    def __init__(
        self,
        campaign_name: str,
        campaign_id: any,
        objective: str,
        daily_budget: Money | None = None,
    ) -> None:
        self.campaign_name = campaign_name
        self.has_daily_budget = daily_budget is not None
        self.daily_budget = daily_budget
        self.objective = objective
        self.campaign_id = campaign_id

    def __str__(self) -> str:
        return f"{self.campaign_name} — {self.campaign_id}"

    def get_campaign_id(self) -> any:
        pass

    def get_campaign_total_spent(self) -> Money:
        pass

    def get_campaign_daily_budget(self) -> Money | None:
        pass

    def set_campaign_daily_budget(self, daily_budget: Money) -> bool:
        pass

    def has_ab_testing(self) -> bool:
        pass

    def has_daily_budget(self) -> bool:
        pass

    def pause_campaign(self) -> bool:
        pass

    def activate_campaign(self) -> bool:
        pass

    def get_campaign_objective(self) -> str:
        pass
