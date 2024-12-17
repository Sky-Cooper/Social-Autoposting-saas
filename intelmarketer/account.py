from .money import Money
from .campaign import Campaign
from .adgroup import AdGroup
from .targeting import Targeting
import typing
import datetime


class Account:
    _is_authenticated = False

    def authenticate_account(self) -> bool:
        pass

    def is_authenticated(self) -> bool:
        return self._is_authenticated

    def get_account_id(self) -> typing.Any:
        pass

    def get_account(self) -> typing.Any:
        pass

    def get_number_of_running_campaigns(self) -> int:
        pass

    def get_amount_spent(self) -> Money:
        pass

    def get_account_currency(self) -> str:
        pass

    def create_campaign(
        self,
        campaign_name: str,
        status: str,
        objective: str,
        daily_budget: Money | None = None,
        extra: dict | None = None,
    ) -> Campaign:
        pass

    def get_all_existing_campaigns(self) -> list[Campaign]:
        pass

    def delete_campaign_by_name(self, campaign_name: str):
        pass

    def delete_campaign_by_id(self, campaign_id: str):
        pass

    def delete_campaigns_by_names(self, campaigns_names: list[str]):
        pass

    def delete_campaigns_by_ids(self, campaigns_ids: list[str]):
        pass

    def delete_campaign(self, campaign: Campaign):
        pass

    def create_adgroup(
        self,
        campaign: Campaign,
        adgroup_name: str,
        daily_budget: Money | None,
        status: str,
        targeting: Targeting,
        optimization: typing.Any,
        start_time: str | datetime.datetime | None = None,
        end_time: str | datetime.datetime | None = None,
        extra: dict | None = None,
    ) -> AdGroup:
        pass
