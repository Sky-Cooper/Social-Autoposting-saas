import typing

# TODO: https://developers.facebook.com/docs/marketing-api/audiences/reference/advanced-targeting#demographic


class TargetingProperty:
    def __init__(
        self, property_name: str, id: any, extra: dict | None = None, **kwargs
    ):
        self.property_name = property_name
        self.id = id
        self.extra = kwargs


class SearchConfiguration:
    def __init__(self, limit: int = 0, table_size: int = 0, n_tables: int = 0) -> None:
        self.limit = limit
        self.table_size = table_size
        self.n_tables = n_tables


class GeolocationTargeting:
    class GeolocationTargetingType:
        region = "REGION"
        country = "COUNTRY"
        state = "STATE"
        city = "CITY"
        zip_code = "ZIP_CODE"
        address = "ADDRESS"

    class GeolocationTargetingResult:
        def __init__(
            self,
            result: list[TargetingProperty] | TargetingProperty,
            geolocation_type: str,
        ):
            self.result = result
            self.geolocation_type = geolocation_type

    def __init__(
        self,
        account: any,
        search_configuration: SearchConfiguration = SearchConfiguration(limit=1000),
    ):
        self.account = account
        self.search_configuration = search_configuration

    def get_all_available_continents_or_big_regions(self) -> GeolocationTargetingResult:
        pass

    def get_country_by_code(self, code: str) -> GeolocationTargetingResult | None:
        pass

    # def get_all_available_countries(self) -> list[TargetingProperty] | None:
    #     pass

    def search_country(self, country: str) -> GeolocationTargetingResult | None:
        pass

    def search_state(self, state: str) -> GeolocationTargetingResult | None:
        pass

    def search_region(self, region: str) -> GeolocationTargetingResult | None:
        pass

    def search_city(self, city: str) -> GeolocationTargetingResult | None:
        pass

    def search_address(self, address: str) -> GeolocationTargetingResult | None:
        pass

    def search_zip_code(self, zip_code: int) -> GeolocationTargetingResult | None:
        pass

    def set_search_configuration(self, search_configuration: SearchConfiguration):
        self.search_configuration = search_configuration


class InterestBehaviorTargeting:
    class TargetingType:
        interest = "INTEREST"
        behavior = "BEHAVIOR"

    class InterestBehaviorTargetingResult:
        def __init__(
            self,
            result: TargetingProperty | list[TargetingProperty],
            targeting_type: str,
        ) -> None:
            self.result = result
            self.targeting_type = targeting_type

    def __init__(
        self,
        account: typing.Any,
        search_configuration: SearchConfiguration = SearchConfiguration(limit=1000),
    ) -> None:
        self.account = account
        self.search_configuration = search_configuration

    def search_interests_by_keywords(
        self, keywords: list[str]
    ) -> InterestBehaviorTargetingResult:
        pass

    def search_interests_by_keywords_suggestions(
        self, keywords: list[str]
    ) -> InterestBehaviorTargetingResult:
        pass

    def search_behaviors_by_keywords(
        self, keywords: list[str]
    ) -> InterestBehaviorTargetingResult:
        pass


class Placements:
    def __init__(self, placements: dict[str, list[str]]) -> None:
        self.placements = placements


class Device:
    class InternetTypes:
        _2g = "2g"
        _3g = "3g"
        _4g = "4g"
        _5g = "5g"
        cellular = "cellular"
        wifi = "wifi"
        all = "all"

    class DevicesTypes:
        mobile = "MOBILE"
        desktop = "DESKTOP"
        both = "BOTH"

    class MobileOperatingSystems:
        ios = "IOS"
        android = "ANDROID"
        both = "BOTH"

    def __init__(
        self,
        device_type: str = DevicesTypes.both,
        mobile_operating_system: str = MobileOperatingSystems.both,
        internet_types: str = InternetTypes.all,
    ) -> None:
        self.device_type = device_type
        self.mobile_operating_system = mobile_operating_system
        self.internet_types = internet_types


class TargetingInterestBehaviorMixins:
    def __init__(self, mixins: list[dict[str, TargetingProperty]] | typing.Any):
        self.mixins = mixins

    def add_mixin(self, mixin: dict[str, TargetingProperty]):
        self.mixins.append(mixin)

    def remove_mixin(self, mixin: dict[str, TargetingProperty] | int):
        if type(mixin) == dict:
            self.mixins.remove(mixin)


class Targeting:
    class Genders:
        male = "MALE"
        female = "FEMALE"
        both = "BOTH"

    def __init__(
        self,
        age_range: tuple[int, int] | None = None,
        genders: str = Genders.both,
        locations: list[GeolocationTargeting.GeolocationTargetingResult] | None = None,
        excluded_locations: (
            GeolocationTargeting.GeolocationTargetingResult | None
        ) = None,
        interests: (
            InterestBehaviorTargeting.InterestBehaviorTargetingResult | None
        ) = None,
        excluded_interests: (
            InterestBehaviorTargeting.InterestBehaviorTargetingResult | None
        ) = None,
        behaviors: (
            InterestBehaviorTargeting.InterestBehaviorTargetingResult | None
        ) = None,
        excluded_behaviors: (
            InterestBehaviorTargeting.InterestBehaviorTargetingResult | None
        ) = None,
        placements: Placements | None = None,
        devices: Device | None = None,
        internet_type: str | None = None,
        automated_interest_and_behavior_targeting: bool = False,
        automated_placements: bool = False,
        reach_beyond_targeting: bool = False,
        mixins: TargetingInterestBehaviorMixins | None = None,
    ) -> None:
        self.genders = genders
        self.age_range = age_range
        self.locations = locations
        self.excluded_locations = excluded_locations
        self.interests = interests
        self.excluded_interests = excluded_interests
        self.behaviors = behaviors
        self.excluded_behaviors = excluded_behaviors
        self.placements = placements
        self.devices = devices
        self.internet_type = internet_type
        self.automated_interest_and_behavior_targeting = (
            automated_interest_and_behavior_targeting
        )
        self.automated_placements = automated_placements
        self.reach_beyond_targeting = reach_beyond_targeting
        self.mixins = mixins
