from typing import List
from .account import Account
from facebook_business.exceptions import FacebookRequestError
from facebook_business.adobjects.targetingsearch import TargetingSearch
from .utils import get_class_members

from .targeting import (
    GeolocationTargeting,
    TargetingProperty,
    InterestBehaviorTargeting,
    SearchConfiguration,
    Placements,
)
from .exceptions import (
    AdvertisingAccountNotInitialized,
    TargetingFailedQuery,
    FailedOperation,
)

# DONE: Add flexible targeting fields https://developers.facebook.com/docs/marketing-api/audiences/reference/flexible-targeting.


class FacebookGeolocationTargeting(GeolocationTargeting):
    def __init__(
        self,
        account: Account,
        search_configuration: SearchConfiguration = SearchConfiguration(limit=1000),
    ):
        super().__init__(account, search_configuration)
        self.targeting_search_object = TargetingSearch()

    available_continents_or_big_regions = {
        "worldwide": TargetingProperty(property_name="Worldwide", id="worldwide"),
        "africa": TargetingProperty(property_name="Africa", id="africa"),
        "afta": TargetingProperty(property_name="ASEAN Free Trade Area", id="afta"),
        "apec": TargetingProperty(
            property_name="Asia-Pacific Economic Cooperation", id="apec"
        ),
        "asia": TargetingProperty(property_name="Asia", id="asia"),
        "caribbean": TargetingProperty(property_name="Caribbean", id="caribbean"),
        "central_america": TargetingProperty(
            property_name="Central America", id="central_america"
        ),
        "cisfta": TargetingProperty(
            property_name="Commonwealth of Independent States Free Trade Area",
            id="cisfta",
        ),
        "eea": TargetingProperty(property_name="European Economic Area", id="eea"),
        "emerging_markets": TargetingProperty(
            property_name="countries in Emerging Markets", id="emerging_markets"
        ),
        "europe": TargetingProperty(property_name="Europe", id="europe"),
        "gcc": TargetingProperty(property_name="Gulf Cooperation Council", id="gcc"),
        "nafta": TargetingProperty(
            property_name="North American Free Trade Agreement", id="nafta"
        ),
        "north_america": TargetingProperty(
            property_name="North America", id="north_america"
        ),
        "oceania": TargetingProperty(property_name="Oceania", id="oceania"),
        "south_america": TargetingProperty(
            property_name="South America", id="south_america"
        ),
    }

    def get_normal_targeting_options(
        self, targeting_options: GeolocationTargeting.GeolocationTargetingResult
    ) -> GeolocationTargeting.GeolocationTargetingResult:
        if type(targeting_options.result) == list:
            assert len(targeting_options.result) != 0

        if type(targeting_options.result) == list:
            raw_options = [option.id for option in targeting_options.result]
        else:
            raw_options = [targeting_options.result.id]

        try:
            response = TargetingSearch.search(
                params={
                    "targeting_option_list": raw_options,
                    "type": "targetingoptionstatus",
                }
            )

            ret = []

            if type(targeting_options.result) == list:
                for option in response:
                    for former_option in targeting_options.result:
                        if option["id"] == former_option.id:
                            if option["current_status"] == "NORMAL":
                                ret.append(former_option)

                return GeolocationTargeting.GeolocationTargetingResult(
                    result=ret, geolocation_type=targeting_options.geolocation_type
                )
            else:
                if response[0]["current_status"] == "NORMAL":
                    return targeting_options

                return GeolocationTargeting.GeolocationTargetingResult(
                    result=[], geolocation_type=targeting_options.geolocation_type
                )
        except FacebookRequestError as e:
            if e.http_status() == 404:
                raise AdvertisingAccountNotInitialized()

            raise FailedOperation("facebook_targeting_get_normal_targeting_options")

    def get_all_available_continents_or_big_regions(
        self,
    ) -> GeolocationTargeting.GeolocationTargetingResult:
        return GeolocationTargeting.GeolocationTargetingResult(
            result=[
                TargetingProperty(property_name="Worldwide", id="worldwide"),
                TargetingProperty(property_name="Africa", id="africa"),
                TargetingProperty(property_name="ASEAN Free Trade Area", id="afta"),
                TargetingProperty(
                    property_name="Asia-Pacific Economic Cooperation", id="apec"
                ),
                TargetingProperty(property_name="Asia", id="asia"),
                TargetingProperty(property_name="Caribbean", id="caribbean"),
                TargetingProperty(
                    property_name="Central America", id="central_america"
                ),
                TargetingProperty(
                    property_name="Commonwealth of Independent States Free Trade Area",
                    id="cisfta",
                ),
                TargetingProperty(property_name="European Economic Area", id="eea"),
                TargetingProperty(
                    property_name="countries in Emerging Markets", id="emerging_markets"
                ),
                TargetingProperty(property_name="Europe", id="europe"),
                TargetingProperty(property_name="Gulf Cooperation Council", id="gcc"),
                TargetingProperty(property_name="European Economic Area", id="eea"),
                TargetingProperty(
                    property_name="North American Free Trade Agreement", id="nafta"
                ),
                TargetingProperty(property_name="North America", id="north_america"),
                TargetingProperty(property_name="Oceania", id="oceania"),
                TargetingProperty(property_name="South America", id="south_america"),
            ],
            geolocation_type=GeolocationTargeting.GeolocationTargetingType.region,
        )

    def get_country_by_code(
        self, code: str
    ) -> GeolocationTargeting.GeolocationTargetingResult | None:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        try:
            response = self.targeting_search_object.search(
                params={
                    "q": code,
                    "type": "adgeolocation",
                    "location_types": ["country"],
                    "limit": self.search_configuration.limit,
                }
            )

            if not len(response):
                return None

            for country in response:
                if country["country_code"] == code:
                    return GeolocationTargeting.GeolocationTargetingResult(
                        result=TargetingProperty(
                            property_name=country["name"], id=country["key"]
                        ),
                        geolocation_type=GeolocationTargeting.GeolocationTargetingType.country,
                    )
        except FacebookRequestError as e:
            if e.http_status() == 404:
                raise AdvertisingAccountNotInitialized()

            raise TargetingFailedQuery(f"Couldn't query country of code {code}.")

    def search_country(
        self, country: str
    ) -> GeolocationTargeting.GeolocationTargetingResult | None:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        ret: list[TargetingProperty] = []

        try:
            response = self.targeting_search_object.search(
                params={
                    "q": country,
                    "type": "adgeolocation",
                    "location_types": ["country"],
                    "limit": self.search_configuration.limit,
                }
            )

            if not len(response):
                return None

            for _country in response:
                ret.append(
                    TargetingProperty(
                        property_name=_country["name"], id=_country["key"]
                    )
                )

            return GeolocationTargeting.GeolocationTargetingResult(
                result=ret,
                geolocation_type=GeolocationTargeting.GeolocationTargetingType.country,
            )

            # ret = self.get_normal_targeting_options(
            #     GeolocationTargeting.GeolocationTargetingResult(
            #         result=ret,
            #         geolocation_type=GeolocationTargeting.GeolocationTargetingType.country,
            #     )
            # )

            # return ret
        except FacebookRequestError as e:
            if e.http_status() == 404:
                raise AdvertisingAccountNotInitialized()

            raise TargetingFailedQuery(f"Couldn't query country of keyword {country}.")

    def search_state(
        self, state: str
    ) -> GeolocationTargeting.GeolocationTargetingResult | None:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        ret: list[TargetingProperty] = []

        try:
            response = self.targeting_search_object.search(
                params={
                    "q": state,
                    "type": "adgeolocation",
                    "location_types": ["region"],
                    "limit": self.search_configuration.limit,
                }
            )

            if not len(response):
                return None

            for _state in response:
                ret.append(
                    TargetingProperty(property_name=_state["name"], id=_state["key"])
                )

            return GeolocationTargeting.GeolocationTargetingResult(
                result=ret,
                geolocation_type=GeolocationTargeting.GeolocationTargetingType.state,
            )

        except FacebookRequestError as e:
            if e.http_status() == 404:
                raise AdvertisingAccountNotInitialized()

            raise TargetingFailedQuery(f"Couldn't query state of keyword {state}.")

    def search_region(
        self, region: str
    ) -> GeolocationTargeting.GeolocationTargetingResult | None:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        ret: list[TargetingProperty] = []

        try:
            response = self.targeting_search_object.search(
                params={
                    "q": region,
                    "type": "adgeolocation",
                    "location_types": ["region"],
                    "limit": self.search_configuration.limit,
                }
            )

            if not len(response):
                return None

            for _region in response:
                if _region["supports_region"] is True:
                    ret.append(
                        TargetingProperty(
                            property_name=_region["name"], id=_region["key"]
                        )
                    )

            return GeolocationTargeting.GeolocationTargetingResult(
                result=ret,
                geolocation_type=GeolocationTargeting.GeolocationTargetingType.region,
            )
        except FacebookRequestError as e:
            if e.http_status() == 404:
                raise AdvertisingAccountNotInitialized()

            raise TargetingFailedQuery(f"Couldn't query region of keyword {region}.")

    def search_city(
        self, city: str
    ) -> GeolocationTargeting.GeolocationTargetingResult | None:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        ret: list[TargetingProperty] = []

        try:
            response = self.targeting_search_object.search(
                params={
                    "q": city,
                    "type": "adgeolocation",
                    "location_types": ["city"],
                    "limit": self.search_configuration.limit,
                }
            )

            if not len(response):
                return None

            for _city in response:
                if _city["supports_city"] is True:
                    ret.append(
                        TargetingProperty(property_name=_city["name"], id=_city["key"])
                    )

            return GeolocationTargeting.GeolocationTargetingResult(
                result=ret,
                geolocation_type=GeolocationTargeting.GeolocationTargetingType.city,
            )
        except FacebookRequestError as e:
            if e.http_status() == 404:
                raise AdvertisingAccountNotInitialized()

            raise TargetingFailedQuery(f"Couldn't query region of keyword {city}.")

    @staticmethod
    def transform_city_result(
        result: GeolocationTargeting.GeolocationTargetingResult,
        radius: int,
        unit="mile",
    ):
        if type(result.result) == list:
            for option in result.result:
                option.extra["radius"] = radius
                option.extra["distance_unit"] = unit
        else:
            result.result.extra["radius"] = radius
            result.result.extra["distance_unit"] = unit

        return result

    def search_zip_code(
        self, zip_code: int
    ) -> GeolocationTargeting.GeolocationTargetingResult | None:
        # TODO: Implement targeting search by ZIP code.
        pass


class FacebookInterestBehaviorTargeting(InterestBehaviorTargeting):
    def __init__(
        self,
        account: Account,
        search_configuration: SearchConfiguration = SearchConfiguration(limit=1000),
    ) -> None:
        super().__init__(account, search_configuration)
        self.targeting_search_object = TargetingSearch()

    def search_interests_by_keywords(
        self, keywords: list[str]
    ) -> InterestBehaviorTargeting.InterestBehaviorTargetingResult:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        interests: list[TargetingProperty] = []

        def search_interests():
            for keyword in keywords:
                result = self.targeting_search_object.search(
                    params={
                        "type": "adinterest",
                        "q": keyword,
                        "limit": self.search_configuration.limit,
                    }
                )

                for _property in result:
                    interests.append(
                        TargetingProperty(
                            property_name=_property["name"],
                            id=_property["id"],
                            extra={
                                "topic": (
                                    _property["topic"] if "topic" in _property else None
                                ),
                                "audience_size_lower_bound": (
                                    _property["audience_size_lower_bound"]
                                    if "audience_size_lower_bound" in _property
                                    else None
                                ),
                                "audience_size_upper_bound": (
                                    _property["audience_size_upper_bound"]
                                    if "audience_size_upper_bound" in _property
                                    else None
                                ),
                            },
                        )
                    )

        try:
            search_interests()

            return InterestBehaviorTargeting.InterestBehaviorTargetingResult(
                result=interests,
                targeting_type=InterestBehaviorTargeting.TargetingType.interest,
            )
        except FacebookRequestError as e:
            raise FailedOperation(code="facebook_targeting_search_by_keywords")

    def search_behaviors_by_keywords(
        self, keywords: List[str]
    ) -> InterestBehaviorTargeting.InterestBehaviorTargetingResult:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        behaviors: list[TargetingProperty] = []

        def search_behaviors():
            for keyword in keywords:
                result = self.targeting_search_object.search(
                    params={
                        "type": "adTargetingCategory",
                        "class": "behaviors",
                        "q": keyword,
                    }
                )

                if self.search_configuration.limit < len(result):
                    result = result[: self.search_configuration.limit]

                for _property in result:
                    behaviors.append(
                        TargetingProperty(
                            property_name=_property["name"], id=_property["id"]
                        )
                    )

        try:
            search_behaviors()

            return InterestBehaviorTargeting.InterestBehaviorTargetingResult(
                result=behaviors,
                targeting_type=InterestBehaviorTargeting.TargetingType.behavior,
            )
        except FacebookRequestError as e:
            raise FailedOperation(code="facebook_targeting_search_by_keywords")

    def suggestions_by_keywords(
        self, keywords: list[str]
    ) -> InterestBehaviorTargeting.InterestBehaviorTargetingResult:
        if not self.account.is_authenticated():
            raise AdvertisingAccountNotInitialized()

        interests: list[TargetingProperty] = []

        try:
            result = self.targeting_search_object.search(
                params={
                    "type": "adinterestsuggestion",
                    "interest_list": keywords,
                    "limit": self.search_configuration.limit,
                }
            )

            for _property in result:
                interests.append(
                    TargetingProperty(
                        property_name=_property["name"], id=_property["id"]
                    )
                )

            return InterestBehaviorTargeting.InterestBehaviorTargetingResult(
                result=interests,
                targeting_type=InterestBehaviorTargeting.TargetingType.interest,
            )
        except FacebookRequestError as e:
            raise FailedOperation(code="facebook_targeting_suggestions_by_keywords")

    @staticmethod
    def export_interest_behavior_targeting_result(
        result: InterestBehaviorTargeting.InterestBehaviorTargetingResult,
    ):
        if type(result.result) == list and len(result.result) > 0:
            ret = []
            for targeting_option in result.result:
                ret.append(
                    {"id": targeting_option.id, "name": targeting_option.property_name}
                )
            return ret
        else:
            return [{"id": result.result.id, "name": result.result.property_name}]


# https://developers.facebook.com/docs/marketing-api/audiences/reference/placement-targeting/


class FacebookPlacements(Placements):
    class Platforms:
        facebook = "facebook"
        instagram = "instagram"
        messenger = "messenger"
        audience_network = "audience_network"

    platforms = get_class_members(Platforms)

    class Facebook:
        feed = "feed"
        right_hand_column = "right_hand_column"
        marketplace = "marketplace"
        video_feeds = "video_feeds"
        story = "story"
        search = "search"
        instream_video = "instream_video"
        facebook_reels = "facebook_reels"
        facebook_reels_overlay = "facebook_reels_overlay"
        profile_feed = "profile_feed"

    facebook_placements = get_class_members(Facebook)

    class Instagram:
        stream = "stream"
        story = "story"
        explore = "explore"
        explore_home = "explore_home"
        reels = "reels"
        profile_feed = "profile_feed"
        ig_search = "ig_search"
        profile_reels = "profile_reels"

    instagram_placements = get_class_members(Instagram)

    class AudienceNetwork:
        classic = "classic"
        rewarded_video = "rewarded_video"

    audience_network_placements = get_class_members(AudienceNetwork)

    class Messenger:
        messenger_home = "messenger_home"
        sponsored_messages = "sponsored_messages"
        story = "story"

    messenger_placements = get_class_members(Messenger)

    def __init__(self, placements: dict[str, list[str]]) -> None:
        super().__init__(placements=placements)
