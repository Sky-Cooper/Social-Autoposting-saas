class APIAmountOfRequestsExceeded(Exception):
    def __init__(self, *args: object):
        super().__init__(*args)


class MediaIsLocal(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(
            "The path you're providing exists locally, please provide an external path.",
            *args,
        )


class MediaFailedLoad(Exception):
    def __init__(self, *args: object, media: str) -> None:
        super().__init__(f"Media {media} can't be loaded.", *args)


class AdvertisingAccountFailedAuthentication(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__("Failed to authenticate AD Account.", *args)


class AdvertisingAccountNotInitialized(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__("Advertising account not initialized.", *args)


class NotAllowedCampaignObjective(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class FailedDeleteCampaign(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class CampaignDoesNotExist(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class CampaignFailedFetchInsights(Exception):
    def __init__(self, campaign_id: any, *args: object) -> None:
        super().__init__(
            f"Failed to fetch amount spent of campaign '{campaign_id}'.", *args
        )


class CampaignFieldFetchDailyBudget(Exception):
    def __init__(self, campaign_id: any, *args: object) -> None:
        super().__init__(
            f"Failed to fetch daily budget of campaign '{campaign_id}'.", *args
        )


class CampaignFieldFetchABTesting(Exception):
    def __init__(self, campaign_id: any, *args: object) -> None:
        super().__init__(f"Failed to fetch AB testing details. '{campaign_id}'.", *args)


class TargetingFailedQuery(Exception):
    def __init__(self, *args: object):
        super().__init__(*args)


class FailedOperation(Exception):
    def __init__(self, code: str, *args: object) -> None:
        super().__init__(*args)
        self.code = code


class AdSetNotAllowedAttribute(Exception):
    pass


class PlatformIsNotSupported(Exception):
    def __init__(self, platform: list | str, *args: object) -> None:
        super().__init__(f"This '{platform}' platform(s) are not supported.")
