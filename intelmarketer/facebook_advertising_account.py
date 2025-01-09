import datetime
import typing
import urllib.parse
import requests
import urllib

from .adgroup import AdGroup
from .post import Post
from .targeting import (
    Targeting,
    GeolocationTargeting,
)
from intelmarketer.money import Money
from intelmarketer.account import Account
from intelmarketer.ad import Ad
from intelmarketer.facebook_page import FacebookPage
from facebook_business.api import FacebookAdsApi
from facebook_business.exceptions import FacebookRequestError
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign as FBCampaign
from facebook_business.adobjects.adaccountadvolume import AdAccountAdVolume
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.targeting import Targeting as FBTargeting
from facebook_business.adobjects.targetinggeolocation import TargetingGeoLocation
from facebook_business.adobjects.page import Page
from facebook_business.adobjects.instagramuser import InstagramUser
from facebook_business.adobjects.adcreative import AdCreative
from facebook_business.adobjects.ad import Ad as FBAd

from .campaign import Campaign
from .facebook_targeting import FacebookInterestBehaviorTargeting
from .facebook_campaign import FacebookCampaign
from .facebook_adgroup import ObjectiveOptimizations, FacebookAdgroup
from .facebook_targeting import FacebookPlacements
from .targeting import Device
from .instagram_page import InstagramPage
import threading
from .utils import join_dicts, merge_dicts
from .exceptions import (
    AdvertisingAccountFailedAuthentication,
    AdvertisingAccountNotInitialized,
    FailedOperation,
    AdSetNotAllowedAttribute,
    PlatformIsNotSupported,
)

# TODO: Identify when api amount of requests is exceeded and raise APIAmountOfRequestsExceeded Exception.
# TODO: Fix exceptions structure. raise exceptions with reason.
# TODO: Design a batch request solution for facebook graph API.
# TODO: Implementation to create a custom audience and create a lookalike audience.


class FacebookAdAccount(Account):
    class CallToActionTypes:
        open_link = "OPEN_LINK"
        like_page = "LIKE_PAGE"
        shop_now = "SHOP_NOW"
        play_game = "PLAY_GAME"
        install_app = "INSTALL_APP"
        use_app = "USE_APP"
        call = "CALL"
        call_me = "CALL_ME"
        video_call = "VIDEO_CALL"
        install_mobile_app = "INSTALL_MOBILE_APP"
        use_mobile_app = "USE_MOBILE_APP"
        mobile_download = "MOBILE_DOWNLOAD"
        book_travel = "BOOK_TRAVEL"
        listen_music = "LISTEN_MUSIC"
        watch_video = "WATCH_VIDEO"
        learn_more = "LEARN_MORE"
        sign_up = "SIGN_UP"
        download = "DOWNLOAD"
        watch_more = "WATCH_MORE"
        no_button = "NO_BUTTON"
        visit_pages_feed = "VISIT_PAGES_FEED"
        call_now = "CALL_NOW"
        apply_now = "APPLY_NOW"
        contact = "CONTACT"
        buy_now = "BUY_NOW"
        get_offer = "GET_OFFER"
        get_offer_view = "GET_OFFER_VIEW"
        buy_tickets = "BUY_TICKETS"
        update_app = "UPDATE_APP"
        get_directions = "GET_DIRECTIONS"
        buy = "BUY"
        send_updates = "SEND_UPDATES"
        message_page = "MESSAGE_PAGE"
        donate = "DONATE"
        subscribe = "SUBSCRIBE"
        say_thanks = "SAY_THANKS"
        sell_now = "SELL_NOW"
        share = "SHARE"
        donate_now = "DONATE_NOW"
        get_quote = "GET_QUOTE"
        contact_us = "CONTACT_US"
        order_now = "ORDER_NOW"
        start_order = "START_ORDER"
        add_to_cart = "ADD_TO_CART"
        video_annotation = "VIDEO_ANNOTATION"
        record_now = "RECORD_NOW"
        inquire_now = "INQUIRE_NOW"
        confirm = "CONFIRM"
        refer_friends = "REFER_FRIENDS"
        request_time = "REQUEST_TIME"
        get_showtimes = "GET_SHOWTIMES"
        listen_now = "LISTEN_NOW"
        woodhenge_support = "WOODHENGE_SUPPORT"
        sotto_subscribe = "SOTTO_SUBSCRIBE"
        follow_user = "FOLLOW_USER"
        raise_money = "RAISE_MONEY"
        event_rsvp = "EVENT_RSVP"
        whatsapp_message = "WHATSAPP_MESSAGE"
        instagram_message = "INSTAGRAM_MESSAGE"
        follow_news_storyline = "FOLLOW_NEWS_STORYLINE"
        see_more = "SEE_MORE"
        book_now = "BOOK_NOW"
        find_a_group = "FIND_A_GROUP"
        find_your_groups = "FIND_YOUR_GROUPS"
        pay_to_access = "PAY_TO_ACCESS"
        purchase_gift_cards = "PURCHASE_GIFT_CARDS"
        follow_page = "FOLLOW_PAGE"
        send_a_gift = "SEND_A_GIFT"
        swipe_up_shop = "SWIPE_UP_SHOP"
        swipe_up_product = "SWIPE_UP_PRODUCT"
        send_gift_money = "SEND_GIFT_MONEY"
        play_game_on_facebook = "PLAY_GAME_ON_FACEBOOK"
        get_started = "GET_STARTED"
        open_instant_app = "OPEN_INSTANT_APP"
        audio_call = "AUDIO_CALL"
        get_promotions = "GET_PROMOTIONS"
        join_channel = "JOIN_CHANNEL"
        make_an_appointment = "MAKE_AN_APPOINTMENT"
        ask_about_services = "ASK_ABOUT_SERVICES"
        book_a_consultation = "BOOK_A_CONSULTATION"
        get_a_quote = "GET_A_QUOTE"
        buy_via_message = "BUY_VIA_MESSAGE"
        ask_for_more_info = "ASK_FOR_MORE_INFO"
        chat_with_us = "CHAT_WITH_US"
        view_product = "VIEW_PRODUCT"
        view_channel = "VIEW_CHANNEL"

    def __init__(
        self, access_token: str, app_secret: str, app_id: str, ad_account_id: str
    ) -> None:
        self.account: AdAccount | None = None
        self.access_token = access_token
        self.app_secret = app_secret
        self.app_id = app_id
        self.ad_account_id = ad_account_id
        self.api = None

    def generate_new_long_lived_access_token(
        self, short_lived_token
    ) -> tuple[str, datetime.date] | None:
        params = {
            "grant_type": "fb_exchange_token",
            "client_id": self.app_id,
            "client_secret": self.app_secret,
            "fb_exchange_token": short_lived_token,
        }
        response = requests.get(
            "https://graph.facebook.com/v18.0/oauth/access_token", params=params
        )

        if response.status_code == 200:
            data_json = response.json()
            access_token = data_json.get("access_token", None)
            expiry_time_seconds = data_json.get("expires_in", None)
            expiry_date = datetime.datetime.now() + datetime.timedelta(
                seconds=expiry_time_seconds
            )
            return [access_token, expiry_date]
        else:
            return None

    # TODO: Check token expiry with this endpoint `GET /debug_token?input_token={access-token}&access_token={app-token}`

    def authenticate_account(self) -> bool:
        self.api = FacebookAdsApi.init(access_token=self.access_token)

        self.account = AdAccount(
            self.ad_account_id
            if "act_" in self.ad_account_id
            else "act_" + self.ad_account_id
        )

        try:
            self.account.api_get()
        except FacebookRequestError as e:
            if e.http_status() != 200:
                self.account = None
                return False
        except Exception:
            raise AdvertisingAccountFailedAuthentication()

        self._is_authenticated = True

        return True

    def get_account_id(self) -> typing.Any:
        return self.account.get_id()

    def get_account(self) -> typing.Any:
        return self.account

    def get_number_of_running_campaigns(self) -> int:
        # Fix: wrong implementation, the number of running campaigns should be returned not the number of ads.
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        try:
            ads = self.account.get_ads_volume()
            return ads[0][AdAccountAdVolume.Field.ads_running_or_in_review_count]
        except FacebookRequestError:
            raise AdvertisingAccountNotInitialized()

    def get_amount_spent(self) -> Money:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        try:
            response = self.account.api_get(
                fields=[AdAccount.Field.amount_spent, AdAccount.Field.currency]
            )

            return Money(
                amount=float(response[AdAccount.Field.amount_spent]),
                currency=response[AdAccount.Field.currency],
            )
        except FacebookRequestError:
            raise FailedOperation(code="facebook_campaign_get_amount_spent")

    def get_account_currency(self) -> str:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        try:
            response = self.account.api_get(fields=[AdAccount.Field.currency])
            return response[AdAccount.Field.currency]
        except FacebookRequestError:
            raise FailedOperation(code="facebook_campaign_get_account_currency")

    def export_campaign_params(
        self,
        campaign_name: str,
        status: str,
        objective: str,
        daily_budget: Money | None = None,
        extra: dict | None = None,
    ) -> dict:
        params = {
            FBCampaign.Field.name: campaign_name,
            FBCampaign.Field.objective: objective,
            FBCampaign.Field.status: status,
            FBCampaign.Field.special_ad_categories: [],
        }

        if daily_budget is not None:
            params[FBCampaign.Field.daily_budget] = daily_budget.amount * 100

        return join_dicts(params, extra) if extra is not None else params

    def export_adgroup_params(
        self,
        campaign: Campaign,
        adgroup_name: str,
        daily_budget: Money | None,
        status: str,
        targeting: Targeting,
        optimization: typing.Any,
        extra: dict | None = None,
    ) -> dict:
        if targeting.age_range:
            if targeting.age_range[0] > targeting.age_range[1]:
                raise AdSetNotAllowedAttribute(
                    f"Age min cannot be bigger than age max."
                )

        objective_optimization_goals = ObjectiveOptimizations.objectives_optimizations[
            campaign.objective
        ]

        if optimization not in objective_optimization_goals:
            raise AdSetNotAllowedAttribute(
                f"This optimization is not compatible with campaign objective {campaign.objective}"
            )

        geo_locations = dict()

        if targeting.locations:
            for locations in targeting.locations:
                facebook_location_type = self.locations_mapping[
                    locations.geolocation_type
                ]

                if facebook_location_type not in geo_locations:
                    geo_locations[facebook_location_type] = []

                if type(locations.result) == list:
                    for location in locations.result:
                        if facebook_location_type == TargetingGeoLocation.Field.cities:
                            geo_locations[facebook_location_type].append(
                                join_dicts({"key": location.id}, location.extra)
                            )
                        else:
                            geo_locations[facebook_location_type].append(location.id)
                else:
                    if facebook_location_type == TargetingGeoLocation.Field.cities:
                        geo_locations[facebook_location_type].append(
                            join_dicts(
                                {"key": locations.result.id}, locations.result.extra
                            )
                        )
                    else:
                        geo_locations[facebook_location_type].append(
                            locations.result.id
                        )

        params = {
            AdSet.Field.campaign_id: campaign.campaign_id,
            AdSet.Field.name: adgroup_name,
            AdSet.Field.optimization_goal: optimization,
            AdSet.Field.billing_event: (
                extra[FacebookAdgroup.ExtraFields.billing_event]
                if extra and FacebookAdgroup.ExtraFields.billing_event in extra
                else None
            ),
            AdSet.Field.status: status,
            AdSet.Field.targeting: {
                FBTargeting.Field.genders: (
                    None
                    if targeting.genders is None
                    else self.genders_mapping[targeting.genders]
                ),
                FBTargeting.Field.age_min: (
                    targeting.age_range[0]
                    if targeting.age_range and len(targeting.age_range) > 0
                    else None
                ),
                FBTargeting.Field.age_max: (
                    targeting.age_range[1]
                    if targeting.age_range and len(targeting.age_range) > 1
                    else None
                ),
                # FBTargeting.Field.targeting_optimization: None,
                FBTargeting.Field.geo_locations: geo_locations,
            },
            AdSet.Field.daily_budget: (
                daily_budget.amount * 100
                if not campaign.has_daily_budget and daily_budget
                else None
            ),
            AdSet.Field.destination_type: (
                extra[FacebookAdgroup.ExtraFields.destination_type]
                if extra and FacebookAdgroup.ExtraFields.destination_type in extra
                else None
            ),
        }

        if not targeting.reach_beyond_targeting:
            params[AdSet.Field.targeting_optimization_types] = {
                "detailed_targeting": 0,
                "lookalike": 0,
            }

        if not targeting.mixins:
            if targeting.interests:
                fb_exported_interests = FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                    targeting.interests
                )

                params[AdSet.Field.targeting][
                    FBTargeting.Field.interests
                ] = fb_exported_interests

            if targeting.behaviors:
                fb_exported_behaviors = FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                    targeting.behaviors
                )

                params[AdSet.Field.targeting][
                    FBTargeting.Field.behaviors
                ] = fb_exported_behaviors
        else:
            params[AdSet.Field.targeting][
                FBTargeting.Field.flexible_spec
            ] = targeting.mixins.mixins

        if targeting.placements:
            platforms = list(targeting.placements.placements.keys())

            params[AdSet.Field.targeting][
                FBTargeting.Field.publisher_platforms
            ] = platforms

            for platform in platforms:
                if platform not in FacebookPlacements.platforms:
                    raise PlatformIsNotSupported(platform=platform)

                # TODO: Check if placement exists.
                fb_platform = self.platforms_mapping[platform]
                params[AdSet.Field.targeting][fb_platform] = (
                    targeting.placements.placements[platform]
                )

        if targeting.devices:
            if targeting.devices.device_type != Device.DevicesTypes.both:
                params[AdSet.Field.targeting][FBTargeting.Field.device_platforms] = [
                    targeting.devices.device_type.lower()
                ]

            if targeting.devices.internet_types != Device.InternetTypes.all:
                params[AdSet.Field.targeting][FBTargeting.Field.wireless_carrier] = [
                    "Wifi"
                ]

            if (
                targeting.devices.mobile_operating_system
                != Device.MobileOperatingSystems.both
            ):
                # TODO: Provide more flexibility to target the operating systems versions.
                # check the user_device field to target a specific version of the operating systems.
                params[AdSet.Field.targeting][FBTargeting.Field.user_os] = [
                    self.operating_systems_mapping[
                        targeting.devices.mobile_operating_system
                    ]
                ]

        if extra:
            params = merge_dicts(params, extra)

        return params

    def export_ad_params(
        self, name: str, adset: AdGroup, creative_id: str, status: str
    ) -> dict:
        params = {
            FBAd.Field.name: name,
            FBAd.Field.adset_id: adset.adgroup_id,
            FBAd.Field.creative: {"creative_id": creative_id},
            FBAd.Field.status: status,
        }

        return params

    def create_campaign(
        self,
        campaign_name: str,
        status: str,
        objective: str,
        daily_budget: Money | None = None,
        extra: dict | None = None,
    ) -> tuple[Campaign, dict]:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        try:
            params = {
                FBCampaign.Field.name: campaign_name,
                FBCampaign.Field.objective: objective,
                FBCampaign.Field.status: status,
                FBCampaign.Field.special_ad_categories: [],
            }

            if daily_budget is not None:
                params[FBCampaign.Field.daily_budget] = daily_budget.amount * 100

            campaign_id = self.account.create_campaign(
                fields=[],
                params=join_dicts(params, extra) if extra is not None else params,
            )

            return [
                FacebookCampaign(
                    campaign_id=campaign_id["id"],
                    daily_budget=daily_budget,
                    campaign_name=campaign_name,
                    objective=objective,
                ),
                params,
            ]
        except FacebookRequestError as e:
            raise FailedOperation(code="facebook_campaign_create_campaign")

    def delete_campaign_by_name(self, campaign_name: str):
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        try:
            res_campaigns = self.account.get_campaigns(fields=["id", "name"])
            for campaign in res_campaigns:
                if campaign["name"] == campaign_name:
                    FBCampaign(campaign["id"]).api_delete()
                    return
        except FacebookRequestError as e:
            raise FailedOperation(code="facebook_campaign_delete_campaign_by_name")

    def delete_campaigns_by_names(self, campaigns_names: list[str]):
        threads = [
            threading.Thread(target=self.delete_campaign_by_name, args=(campaign_name,))
            for campaign_name in campaigns_names
        ]

        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join()

    def delete_campaign_by_id(self, campaign_id: str):
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        try:
            FBCampaign(campaign_id).api_delete()
        except FacebookRequestError as e:
            raise FailedOperation(code="facebook_campaign_delete_campaign_by_id")

    def delete_campaigns_by_ids(self, campaigns_ids: list[str]):
        threads = [
            threading.Thread(target=self.delete_campaign_by_id, args=(campaign_id,))
            for campaign_id in campaigns_ids
        ]

        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join()

    def delete_campaign(self, campaign: Campaign):
        self.delete_campaign_by_id(campaign.get_campaign_id())

    def get_all_existing_campaigns(self) -> list[Campaign]:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        ret: list[Campaign] = []

        try:
            response = self.account.get_campaigns(
                fields=[
                    FBCampaign.Field.id,
                    FBCampaign.Field.name,
                    FBCampaign.Field.daily_budget,
                    FBCampaign.Field.objective,
                ]
            )

            for campaign in response:
                if FBCampaign.Field.daily_budget in campaign:
                    ret.append(
                        Campaign(
                            campaign_id=campaign[FBCampaign.Field.id],
                            campaign_name=campaign[FBCampaign.Field.name],
                            daily_budget=Money(
                                amount=float(campaign[FBCampaign.Field.daily_budget])
                                / 100,
                            ),
                            objective=campaign[FBCampaign.Field.objective],
                        )
                    )
                else:
                    ret.append(
                        Campaign(
                            campaign_id=campaign[FBCampaign.Field.id],
                            campaign_name=campaign[FBCampaign.Field.name],
                            objective=campaign[FBCampaign.Field.objective],
                        )
                    )
        except FacebookRequestError as e:
            raise FailedOperation(code="facebook_campaign_get_all_existing_campaigns")

        return ret

    locations_mapping = {
        GeolocationTargeting.GeolocationTargetingType.region: TargetingGeoLocation.Field.regions,
        GeolocationTargeting.GeolocationTargetingType.city: TargetingGeoLocation.Field.cities,
        GeolocationTargeting.GeolocationTargetingType.country: TargetingGeoLocation.Field.countries,
        GeolocationTargeting.GeolocationTargetingType.address: TargetingGeoLocation.Field.regions,
        GeolocationTargeting.GeolocationTargetingType.state: TargetingGeoLocation.Field.regions,
        GeolocationTargeting.GeolocationTargetingType.zip_code: TargetingGeoLocation.Field.zips,
    }

    operating_systems_mapping = {
        Device.MobileOperatingSystems.ios: "iOS",
        Device.MobileOperatingSystems.android: "Android",
    }

    genders_mapping = {
        Targeting.Genders.both: None,
        Targeting.Genders.male: [1],
        Targeting.Genders.female: [2],
    }

    platforms_mapping = {
        "facebook": FBTargeting.Field.facebook_positions,
        "instagram": FBTargeting.Field.instagram_positions,
        "audience_network": FBTargeting.Field.audience_network_positions,
        "messenger": FBTargeting.Field.messenger_positions,
    }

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
    ) -> tuple[AdGroup, dict]:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        if targeting.age_range:
            if targeting.age_range[0] > targeting.age_range[1]:
                raise AdSetNotAllowedAttribute(
                    f"Age min cannot be bigger than age max."
                )

        objective_optimization_goals = ObjectiveOptimizations.objectives_optimizations[
            campaign.objective
        ]

        if optimization not in objective_optimization_goals:
            raise AdSetNotAllowedAttribute(
                f"This optimization is not compatible with campaign objective {campaign.objective}"
            )

        geo_locations = dict()

        if targeting.locations:
            for locations in targeting.locations:
                facebook_location_type = self.locations_mapping[
                    locations.geolocation_type
                ]

                if facebook_location_type not in geo_locations:
                    geo_locations[facebook_location_type] = []

                if type(locations.result) == list:
                    for location in locations.result:
                        if facebook_location_type == TargetingGeoLocation.Field.cities:
                            geo_locations[facebook_location_type].append(
                                join_dicts({"key": location.id}, location.extra)
                            )
                        else:
                            geo_locations[facebook_location_type].append(location.id)
                else:
                    if facebook_location_type == TargetingGeoLocation.Field.cities:
                        geo_locations[facebook_location_type].append(
                            join_dicts(
                                {"key": locations.result.id}, locations.result.extra
                            )
                        )
                    else:
                        geo_locations[facebook_location_type].append(
                            locations.result.id
                        )

        params = {
            AdSet.Field.campaign_id: campaign.campaign_id,
            AdSet.Field.name: adgroup_name,
            AdSet.Field.optimization_goal: optimization,
            AdSet.Field.billing_event: (
                extra[FacebookAdgroup.ExtraFields.billing_event]
                if extra and FacebookAdgroup.ExtraFields.billing_event in extra
                else None
            ),
            AdSet.Field.status: status,
            AdSet.Field.targeting: {
                FBTargeting.Field.genders: (
                    None
                    if targeting.genders is None
                    else self.genders_mapping[targeting.genders]
                ),
                FBTargeting.Field.age_min: (
                    targeting.age_range[0]
                    if targeting.age_range and len(targeting.age_range) > 0
                    else None
                ),
                FBTargeting.Field.age_max: (
                    targeting.age_range[1]
                    if targeting.age_range and len(targeting.age_range) > 1
                    else None
                ),
                # FBTargeting.Field.targeting_optimization: None,
                FBTargeting.Field.geo_locations: geo_locations,
            },
            AdSet.Field.daily_budget: (
                daily_budget.amount * 100
                if not campaign.has_daily_budget and daily_budget
                else None
            ),
            AdSet.Field.destination_type: (
                extra[FacebookAdgroup.ExtraFields.destination_type]
                if extra and FacebookAdgroup.ExtraFields.destination_type in extra
                else None
            ),
        }

        if not targeting.reach_beyond_targeting:
            params[AdSet.Field.targeting_optimization_types] = {
                "detailed_targeting": 0,
                "lookalike": 0,
            }

        if not targeting.mixins:
            if targeting.interests:
                fb_exported_interests = FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                    targeting.interests
                )

                params[AdSet.Field.targeting][
                    FBTargeting.Field.interests
                ] = fb_exported_interests

            if targeting.behaviors:
                fb_exported_behaviors = FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                    targeting.behaviors
                )

                params[AdSet.Field.targeting][
                    FBTargeting.Field.behaviors
                ] = fb_exported_behaviors
        else:
            params[AdSet.Field.targeting][
                FBTargeting.Field.flexible_spec
            ] = targeting.mixins.mixins

        if targeting.placements:
            platforms = list(targeting.placements.placements.keys())

            params[AdSet.Field.targeting][
                FBTargeting.Field.publisher_platforms
            ] = platforms

            for platform in platforms:
                if platform not in FacebookPlacements.platforms:
                    raise PlatformIsNotSupported(platform=platform)

                # TODO: Check if placement exists.
                fb_platform = self.platforms_mapping[platform]
                params[AdSet.Field.targeting][fb_platform] = (
                    targeting.placements.placements[platform]
                )

        if targeting.devices:
            if targeting.devices.device_type != Device.DevicesTypes.both:
                params[AdSet.Field.targeting][FBTargeting.Field.device_platforms] = [
                    targeting.devices.device_type.lower()
                ]

            if targeting.devices.internet_types != Device.InternetTypes.all:
                params[AdSet.Field.targeting][FBTargeting.Field.wireless_carrier] = [
                    "Wifi"
                ]

            if (
                targeting.devices.mobile_operating_system
                != Device.MobileOperatingSystems.both
            ):
                # TODO: Provide more flexibility to target the operating systems versions.
                # check the user_device field to target a specific version of the operating systems.
                params[AdSet.Field.targeting][FBTargeting.Field.user_os] = [
                    self.operating_systems_mapping[
                        targeting.devices.mobile_operating_system
                    ]
                ]

        if extra:
            params = merge_dicts(params, extra)

        adgroup_id = None

        try:
            adgroup_id = self.account.create_ad_set(params=params)
        except:
            raise FailedOperation(code="facebook_adgrouop_create_adgroup")

        ret: AdGroup = AdGroup(
            adgroup_name=adgroup_name,
            start_time=start_time,
            end_time=end_time,
            status=status,
            targeting=targeting,
            campaign_id=campaign.get_campaign_id(),
            optimization=optimization,
            adgroup_id=adgroup_id["id"],
            extra=extra,
        )

        return [ret, params]

    def get_all_instagram_pages(self) -> list[InstagramPage]:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        ret: list[InstagramPage] = []

        def get_all_accounts_response() -> dict:
            request = "https://graph.facebook.com/v21.0/me/accounts?id,name"

            response = requests.get(
                request, headers={"Authorization": f"Bearer {self.access_token}"}
            ).json()

            return response

        def get_facebook_business_account(page_id: str) -> InstagramPage:
            page = Page(page_id, api=self.api).api_get(
                fields=[
                    Page.Field.instagram_business_account,
                    Page.Field.category,
                    Page.Field.username,
                    Page.Field.name,
                    Page.Field.followers_count,
                ]
            )

            if page["instagram_business_account"]:
                instagram_business_account_id = page["instagram_business_account"]["id"]

                instagram_user = InstagramUser(
                    instagram_business_account_id, api=self.api
                )
                fields = [
                    "id",
                    "name",
                    "username",
                    "followers_count",
                    "follows_count",
                    "website",
                ]

                response = instagram_user.api_get(fields=fields)

                return InstagramPage(
                    page_id=page_id,
                    business_account_id=page["instagram_business_account"]["id"],
                    category=page["category"] if "category" in page else None,
                    username=response["username"] if "username" in response else None,
                    page_name=response["name"] if "name" in response else None,
                    website=response["website"] if "website" in response else None,
                    access_token=self.access_token,
                )

        try:
            raw_accounts = get_all_accounts_response()

            for account in raw_accounts["data"]:
                ret.append(get_facebook_business_account(account["id"]))
        except FacebookRequestError:
            raise FailedOperation(code="facebook_get_all_instagram_pages")

        return ret

    def get_all_facebook_pages(self) -> list[FacebookPage]:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        ret: list[FacebookPage] = []

        def get_all_accounts_response() -> dict:
            request = "https://graph.facebook.com/v21.0/me/accounts?fields=connected_instagram_account,id,picture{url},followers_count,username,business,category,name,website"

            response = requests.get(
                request, headers={"Authorization": f"Bearer {self.access_token}"}
            ).json()

            return response

        try:
            raw_accounts = get_all_accounts_response()

            for account in raw_accounts["data"]:
                ret.append(
                    FacebookPage(
                        page_id=account["id"],
                        business_account_id=(
                            account["business"]["id"] if "business" in account else None
                        ),
                        category=account["category"] if "category" in account else None,
                        page_name=account["name"] if "name" in account else None,
                        website=account["website"] if "website" in account else None,
                        access_token=self.access_token,
                    )
                )
        except FacebookRequestError:
            raise FailedOperation(code="facebook_get_all_instagram_pages")

        return ret

    adcreative_destination_link_mapping = {
        FacebookAdgroup.DestinationType.instagram_direct: "https://www.instagram.com/",
        FacebookAdgroup.DestinationType.whatsapp: "https://api.whatsapp.com/send",
        FacebookAdgroup.DestinationType.messenger: None,
    }

    def create_adcreative_from_post(
        self,
        name: str,
        instagram_page: InstagramPage | None,
        facebook_page: FacebookPage | None,
        post: Post,
        destination: str = None,
        call_to_action_type: str = None,
        link: str = None,
    ) -> str:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        creative = AdCreative(parent_id=self.ad_account_id)

        # TODO: Enhance the creative of the AdCreative.
        creative.update(
            {
                AdCreative.Field.name: name,
                AdCreative.Field.object_id: (
                    facebook_page.page_id if facebook_page else None
                ),
                AdCreative.Field.instagram_user_id: (
                    instagram_page.business_account_id if instagram_page else None
                ),
                AdCreative.Field.source_instagram_media_id: post.post_id,
                AdCreative.Field.call_to_action: {
                    "type": (
                        call_to_action_type if call_to_action_type else "LEARN_MORE"
                    ),
                    "value": {
                        "app_destination": destination,
                        # "link": link
                        # TODO: Update the link relative to the destination of the application.
                        "link": link,
                    },
                },
            }
        )

        try:
            response = creative.remote_create()

            return response["id"]
        except FacebookRequestError:
            raise FailedOperation(code="facebook_creative_create_ad_creative_from_post")

    def delete_adcreative(self, adcreative: str):
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        creative = AdCreative(adcreative)

        try:
            creative.api_delete()
        except FacebookRequestError:
            raise FailedOperation(code="facebook_creative_delete_adcreative")

    # TODO: Create other methods that are responsible for creating posts and ad creatives and deleting them.

    def create_ad(
        self, name: str, adset: AdGroup, creative_id: str, status: str
    ) -> tuple[Ad, dict]:
        if not self.account:
            raise AdvertisingAccountNotInitialized()

        if not adset.adgroup_id:
            raise FailedOperation(code="facebook_ad_create_ad")

        ad = FBAd(parent_id=self.ad_account_id)

        params = {
            FBAd.Field.name: name,
            FBAd.Field.adset_id: adset.adgroup_id,
            FBAd.Field.creative: {"creative_id": creative_id},
            FBAd.Field.status: status,
        }

        ad.update(params)

        try:
            response = ad.remote_create()

            return [
                Ad(
                    name=name,
                    adgroup=adset,
                    ad_id=response[FBAd.Field.id],
                    status=status,
                ),
                params,
            ]

        except FacebookRequestError:
            raise FailedOperation(code="facebook_ad_create_ad")
