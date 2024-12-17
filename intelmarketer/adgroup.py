import datetime
from .targeting import Targeting
from .money import Money
import typing


class AdGroup:
    class Genders:
        male = "MALE"
        female = "FEMALE"
        both = "BOTH"

    def __init__(
        self,
        adgroup_id: str,
        adgroup_name: str,
        campaign_id: str,
        status: str,
        targeting: Targeting | None = None,
        daily_budget: Money | None = None,
        optimization: typing.Any = None,
        extra: dict | None = None,
        start_time: str | datetime.datetime | None = None,
        end_time: str | datetime.datetime | None = None,
    ):
        self.campaign_id = campaign_id
        self.adgroup_id = adgroup_id
        self.adgroup_name = adgroup_name
        self.status = status
        self.start_time = start_time
        self.daily_budget = daily_budget
        self.optimization = optimization
        self.end_time = end_time
        self.targeting = targeting
        self.extra = extra

    def delete(self):
        pass

    def update_targeting(self, targeting: Targeting):
        pass

    def update_optimization(self, optimization: typing.Any):
        pass

    def update_daily_budget(self, daily_budget: Money):
        pass

    def update_status(self, status: str):
        pass
