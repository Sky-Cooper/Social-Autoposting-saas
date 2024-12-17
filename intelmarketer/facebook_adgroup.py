import datetime

from intelmarketer.exceptions import FailedOperation
from .facebook_campaign import FacebookCampaign
from facebook_business.adobjects.targeting import Targeting as FBTargeting
from .money import Money
from .status import Status
from .targeting import Targeting
from facebook_business.exceptions import FacebookRequestError
from .adgroup import AdGroup
from .utils import get_class_members
from facebook_business.adobjects.adset import AdSet
from .targeting import Device, GeolocationTargeting
from .facebook_targeting import FacebookInterestBehaviorTargeting, FacebookPlacements
from facebook_business.adobjects.targetinggeolocation import TargetingGeoLocation
from .exceptions import PlatformIsNotSupported
from .utils import join_dicts
import typing


# https://developers.facebook.com/docs/marketing-api/reference/ad-campaign-group#odax
class ObjectiveOptimizations:
    # https://developers.facebook.com/docs/marketing-api/bidding/overview#opt-goal-validation
    class OutcomeAwareness:
        class OptimizationGoals:
            reach = "REACH"
            impressions = "IMPRESSIONS"
            ad_recall_lift = "AD_RECALL_LIFT"
            thruplay = "THRUPLAY"
            two_second_continuous_video_views = "TWO_SECOND_CONTINUOUS_VIDEO_VIEWS"

        allowed_optimization_goals = get_class_members(
            OptimizationGoals, lambda cls: cls.upper()
        )

        class PromotedObjects:
            page_id = "page_id"
            place_page_set_id = "place_page_set_id"

        allowed_promoted_objects = get_class_members(PromotedObjects)

    class OutcomeTraffic:
        class OptimizationGoals:
            link_clicks = "LINK_CLICKS"
            landing_page_views = "LANDING_PAGE_VIEWS"
            reach = "REACH"
            impressions = "IMPRESSIONS"

        allowed_optimization_goals = get_class_members(
            OptimizationGoals, lambda cls: cls.upper()
        )

        class PromotedObjects:
            application_id = "application_id"
            object_store_url = "object_store_url"
            page_id = "page_id"

        allowed_promoted_objects = get_class_members(PromotedObjects)

    class OutcomeEngagement:
        class OptimizationGoals:
            post_engagement = "POST_ENGAGEMENT"
            reach = "REACH"
            impression = "IMPRESSIONS"
            page_likes = "PAGE_LIKES"
            event_responses = "EVENT_RESPONSES"
            thruplay = "THRUPLAY"
            two_second_continuous_video_views = "TWO_SECOND_CONTINUOUS_VIDEO_VIEWS"
            conversations = "CONVERSATIONS"
            link_clicks = "LINK_CLICKS"
            lead_generation = "LEAD_GENERATION"
            offsite_conversions = "OFFSITE_CONVERSIONS"
            landing_page_views = "LANDING_PAGE_VIEWS"
            impressions = "IMPRESSIONS"

        allowed_optimization_goals = get_class_members(
            OptimizationGoals, lambda cls: cls.upper()
        )

        class PromotedObjects:
            application_id = "application_id"
            object_store_url = "object_store_url"
            page_id = "page_id"
            pixel_id = "pixel_id"
            custom_event_type = "custom_event_type"

        allowed_promoted_objects = get_class_members(PromotedObjects)

        class DestinationType:
            on_post = "ON_POST"
            on_page = "ON_PAGE"
            on_event = "ON_EVENT"
            on_video = "ON_VIDEO"
            messenger = "MESSENGER"

        allowed_destination_types = get_class_members(DestinationType)

    class OutcomeAppPromotion:
        class OptimizationGoals:
            link_clicks = "LINK_CLICKS"
            offsite_conversions = "OFFSITE_CONVERSIONS"
            app_installs = "APP_INSTALLS"

        allowed_optimization_goals = get_class_members(
            OptimizationGoals, lambda cls: cls.upper()
        )

        class PromotedObjects:
            application_id = "application_id"
            object_store_url = "object_store_url"

        allowed_promoted_objects = get_class_members(PromotedObjects)

    class OutcomeLeads:
        class OptimizationGoals:
            lead_generation = "LEAD_GENERATION"
            quality_lead = "QUALITY_LEAD"
            quality_call = "QUALITY_call"
            conversations = "CONVERSATIONS"
            link_clicks = "LINK_CLICKS"

        allowed_optimization_goals = get_class_members(
            OptimizationGoals, lambda cls: cls.upper()
        )

        class PromotedObjects:
            page_id = "page_id"

        allowed_promoted_objects = get_class_members(PromotedObjects)

        class DestinationType:
            on_post = "ON_POST"
            lead_from_messenger = "LEAD_FROM_MESSENGER"
            lead_from_ig_direct = "LEAD_FROM_IG_DIRECT"
            phone_call = "PHONE_CALL"
            offsite_conversions = "OFFSITE_CONVERSIONS"
            link_clicks = "LINK_CLICKS"
            reach = "REACH"
            landing_page_views = "LANDING_PAGE_VIEWS"
            impressions = "IMPRESSIONS"

        allowed_destination_types = get_class_members(DestinationType)

    class OutcomeSales:
        class OptimizationGoals:
            offsite_conversions = "OFFSITE_CONVERSIONS"
            conversations = "CONVERSATIONS"
            quality_call = "QUALITY_CALL"
            link_clicks = "LINK_CLICKS"

        allowed_optimization_goals = get_class_members(
            OptimizationGoals, lambda cls: cls.upper()
        )

        class PromotedObjects:
            pixel_id = "pixel_id"
            custom_event_type = "custom_event_type"
            application_id = "application_id"
            object_store_url = "object_store_url"

        allowed_promoted_objects = get_class_members(PromotedObjects)

        class DestinationType:
            phone_call = "PHONE_CALL"
            website = "WEBSITE"
            messenger = "MESSENGER"

        allowed_destination_types = get_class_members(DestinationType)

    objectives_optimizations = {
        FacebookCampaign.CampaignObjective.outcome_app_promotion: OutcomeAppPromotion.allowed_optimization_goals,
        FacebookCampaign.CampaignObjective.outcome_awareness: OutcomeAwareness.allowed_optimization_goals,
        FacebookCampaign.CampaignObjective.outcome_engagement: OutcomeEngagement.allowed_optimization_goals,
        FacebookCampaign.CampaignObjective.outcome_leads: OutcomeEngagement.allowed_optimization_goals,
        FacebookCampaign.CampaignObjective.outcome_sales: OutcomeSales.allowed_optimization_goals,
        FacebookCampaign.CampaignObjective.outcome_traffic: OutcomeTraffic.allowed_optimization_goals,
    }

    class ObjectivesDestinationTypes:
        class Awareness:
            website = "WEBSITE"
            messenger = "MESSENGER"
            whatsapp = "WHATSAPP"
            messaging_instagram_direct_messenger = (
                "MESSAGING_INSTAGRAM_DIRECT_MESSENGER"
            )
            messaging_instagram_direct_messenger_whatsapp = (
                "MESSAGING_INSTAGRAM_DIRECT_MESSENGER_WHATSAPP"
            )
            messaging_instagram_direct_whatsapp = "MESSAGING_INSTAGRAM_DIRECT_WHATSAPP"
            messaging_messenger_whatsapp = "MESSAGING_MESSENGER_WHATSAPP"
            instagram_direct = "INSTAGRAM_DIRECT"

        class Traffic:
            messenger = "MESSENGER"
            whatsapp = "WHATSAPP"
            phone_call = "PHONE_CALL"

        class Engagement:
            messenger = "MESSENGER"
            whatsapp = "WHATSAPP"
            phone_call = "PHONE_CALL"
            instagram_direct = "INSTAGRAM_DIRECT"
            messaging_instagram_direct_messenger = (
                "MESSAGING_INSTAGRAM_DIRECT_MESSENGER"
            )
            messaging_instagram_direct_messenger_whatsapp = (
                "MESSAGING_INSTAGRAM_DIRECT_MESSENGER_WHATSAPP"
            )
            messaging_instagram_direct_whatsapp = "MESSAGING_INSTAGRAM_DIRECT_WHATSAPP"
            messaging_messenger_whatsapp = "MESSAGING_MESSENGER_WHATSAPP"
            on_post = "ON_POST"
            on_event = "ON_EVENT"
            on_video = "ON_VIDEO"
            on_page = "ON_PAGE"

        class Leads:
            on_ad = "ON_AD"
            lead_from_messenger = "LEAD_FROM_MESSENGER"
            lead_from_ig_direct = "LEAD_FROM_IG_DIRECT"
            phone_call = "PHONE_CALL"
            undefined = "UNDEFINED"
            website = "WEBSITE"
            app = "APP"


class FacebookAdgroup(AdGroup):
    class ExtraFields:
        instagram_actor_id = "instagram_actor_id"
        billing_event = "billing_event"
        bid_amount = "bid_amount"
        destination_type = "destination_type"
        promoted_object = "promoted_object"
        bid_strategy = "bid_strategy"
        flexible_spec = "flexible_spec"

    facebook_adgroup_extra_fields = get_class_members(ExtraFields)

    class BidStrategy:
        LOWEST_COST_WITHOUT_CAP = "LOWEST_COST_WITHOUT_CAP"
        LOWEST_COST_WITH_BID_CAP = "LOWEST_COST_WITH_BID_CAP"
        COST_CAP = "COST_CAP"
        LOWEST_COST_WITH_MIN_ROAS = "LOWEST_COST_WITH_MIN_ROAS"

    bid_strategies = get_class_members(BidStrategy)

    class BillingEvents:
        app_installs = "APP_INSTALLS"
        clicks = "CLICKS"
        impressions = "IMPRESSIONS"
        link_clicks = "LINK_CLICKS"
        none = "NONE"
        offer_claims = "OFFER_CLAIMS"
        page_likes = "PAGE_LIKES"
        post_engagement = "POST_ENGAGEMENT"
        thruplay = "THRUPLAY"
        purchase = "PURCHASE"
        listing_interaction = "LISTING_INTERACTION"

    billing_events = get_class_members(BillingEvents)

    class DestinationType:
        website = "WEBSITE"
        app = "APP"
        messenger = "MESSENGER"
        applinks_automatic = "APPLINKS_AUTOMATIC"
        whatsapp = "WHATSAPP"
        instagram_direct = "INSTAGRAM_DIRECT"
        facebook = "FACEBOOK"
        messaging_messenger_whatsapp = "MESSAGING_MESSENGER_WHATSAPP"
        messaging_instagram_direct_messenger = "MESSAGING_INSTAGRAM_DIRECT_MESSENGER"
        messaging_instagram_direct_messenger_whatsapp = "MESSAGING_INSTAGRAM_DIRECT_MESSENGER_WHATSAPP"
        messaging_instagram_direct_whatsapp = "MESSAGING_INSTAGRAM_DIRECT_WHATSAPP"
        shop_automatic = "SHOP_AUTOMATIC"
        on_ad = "ON_AD"
        on_post = "ON_POST"
        on_event = "ON_EVENT"
        on_video = "ON_VIDEO"
        on_page = "ON_PAGE"
        instagram_profile = "INSTAGRAM_PROFILE"
        facebook_page = "FACEBOOK_PAGE"
        instagram_profile_and_facebook_page = "INSTAGRAM_PROFILE_AND_FACEBOOK_PAGE"
        link_card = "LINK_CARD"

    destination_types = get_class_members(DestinationType)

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
        super().__init__(
            adgroup_id,
            adgroup_name,
            campaign_id,
            status,
            targeting,
            daily_budget,
            optimization,
            extra,
            start_time,
            end_time,
        )

        self.adgroup = AdSet(adgroup_id)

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

    def update_daily_budget(self, daily_budget: Money):
        try:
            self.adgroup.remote_update({
                AdSet.Field.daily_budget: daily_budget.amount
            })
        except FacebookRequestError:
            raise FailedOperation(code="facebook_adgroup_update_daily_budget")

    def update_optimization(self, optimization: typing.Any):
        try:
            self.adgroup.remote_update({
                AdSet.Field.optimization_goal: optimization
            })
        except FacebookRequestError:
            raise FailedOperation(code="facebook_adgroup_update_optimization")

    def activate_adgroup(self):
        try:
            self.adgroup.remote_update({
                AdSet.Field.status: Status.active
            })
        except FacebookRequestError:
            raise FailedOperation(code="facebook_adgroup_activate_adgrup")

    def pause_adgroup(self):
        try:
            self.adgroup.remote_update({
                AdSet.Field.status: Status.paused
            })
        except FacebookRequestError:
            raise FailedOperation(code="facebook_adgroup_activate_adgrup")

    def delete(self):
        try:
            self.adgroup.api_delete()
        except FacebookRequestError:
            raise FailedOperation(code="facebook_adgroup_update_status")

    def update_targeting(self, targeting: Targeting):
        try:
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
                            if (
                                facebook_location_type
                                == TargetingGeoLocation.Field.cities
                            ):
                                geo_locations[facebook_location_type].append(
                                    join_dicts({"key": location.id}, location.extra)
                                )
                            else:
                                geo_locations[facebook_location_type].append(
                                    location.id
                                )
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
                }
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
                    params[AdSet.Field.targeting][
                        FBTargeting.Field.device_platforms
                    ] = [targeting.devices.device_type.lower()]

                if targeting.devices.internet_types != Device.InternetTypes.all:
                    params[AdSet.Field.targeting][
                        FBTargeting.Field.wireless_carrier
                    ] = ["Wifi"]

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

            self.adgroup.remote_update(params)
        except FacebookRequestError:
            raise FailedOperation(code="facebook_adgroup_update_targeting")