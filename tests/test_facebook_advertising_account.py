import os
import sys

from intelmarketer.post import Post

from intelmarketer.instagram_post import InstagramPost

sys.path.append(os.getcwd())

from facebook_business.api import FacebookAdsApi

from intelmarketer.facebook_advertising_account import FacebookAdAccount
from intelmarketer.campaign import Campaign
from intelmarketer.money import Money
from intelmarketer.status import Status
from intelmarketer.facebook_campaign import FacebookCampaign
from intelmarketer.targeting import (
    SearchConfiguration,
    Targeting,
    GeolocationTargeting,
    TargetingInterestBehaviorMixins,
)
from intelmarketer.facebook_adgroup import FacebookAdgroup, ObjectiveOptimizations
from intelmarketer.facebook_targeting import (
    FacebookGeolocationTargeting,
    FacebookInterestBehaviorTargeting,
    FacebookPlacements,
)
from intelmarketer.targeting import Device
import unittest
from intelmarketer.media_source import MediaType, MediaSource
from dotenv import load_dotenv
import os

load_dotenv()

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


class FacebookAdAccountTests(unittest.TestCase):
    def test_authentication(self):
        self.assertTrue(account.authenticate_account())
        self.assertIsNotNone(account.get_account_id())
        self.assertIsNotNone(account.get_account())
        self.assertEqual(account.get_number_of_running_campaigns(), 0)

    def test_create_campaign(self):
        campaign, params = account.create_campaign(
            campaign_name="TESTING_CAMPAIGN",
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            daily_budget=Money(amount=10, currency="USD"),
            status=Status.paused,
        )

        self.assertIsNotNone(campaign.campaign_id)

        account.delete_campaign_by_name("TESTING_CAMPAIGN")

    def test_generate_new_long_lived_access_token(self):
        ret = account.generate_new_long_lived_access_token(access_token)

        self.assertIsNotNone(ret)

        new_access_token, expiry_date = ret

        self.assertIsNotNone(new_access_token)
        self.assertIsNotNone(expiry_date)

    def test_delete_campaigns_by_names(self):
        names = [f"TESTING_CAMPAIGN{i}" for i in range(5)]

        campaigns = [
            account.create_campaign(
                campaign_name=name,
                objective=FacebookCampaign.CampaignObjective.outcome_awareness,
                daily_budget=Money(amount=10, currency="USD"),
                status=Status.paused,
            )[0]
            for name in names
        ]

        for campaign in campaigns:
            self.assertIsNotNone(campaign.campaign_id)
            self.assertGreater(len(campaign.campaign_id), 0)

        account.delete_campaigns_by_names(names)

    def test_delete_campaigns_by_ids(self):
        names = [f"TESTING_CAMPAIGN{i}" for i in range(5)]

        campaigns = [
            account.create_campaign(
                campaign_name=name,
                objective=FacebookCampaign.CampaignObjective.outcome_awareness,
                daily_budget=Money(amount=10, currency="USD"),
                status=Status.paused,
            )[0]
            for name in names
        ]

        for campaign in campaigns:
            self.assertIsNotNone(campaign)
            self.assertGreater(len(campaign.campaign_id), 0)

        campaigns_ids = [campaign.campaign_id for campaign in campaigns]
        account.delete_campaigns_by_ids(campaigns_ids)

    def test_get_all_existing_campaigns(self):
        campaigns = account.get_all_existing_campaigns()

        self.assertTrue(len(campaigns))

    def test_create_adgroup(self):
        campaign, _ = account.create_campaign(
            campaign_name="TESTING_CAMPAIGN_WITH_ADGROUP",
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            daily_budget=Money(amount=10, currency="USD"),
            status=Status.paused,
        )

        self.assertIsNotNone(campaign.campaign_id)

        geo = FacebookGeolocationTargeting(
            account=account, search_configuration=SearchConfiguration(limit=100)
        )

        geo_locations: list = [
            geo.search_country("Morocco"),
            # GeolocationTargeting.GeolocationTargetingResult(result=geo.available_continents_or_big_regions["europe"], geolocation_type=GeolocationTargeting.GeolocationTargetingType.region),
            # geo.transform_city_result(geo.search_city("Fez"), radius=10)
        ]

        search = FacebookInterestBehaviorTargeting(
            account, search_configuration=SearchConfiguration(limit=100)
        )

        interests = search.search_interests_by_keywords(
            ["Camera", "DSLR", "Mirrorless", "Film"]
        )

        behaviors = search.search_behaviors_by_keywords(
            ["Camera", "DSLR", "Mirrorless", "Film"]
        )

        targeting = Targeting(
            age_range=(18, 65),
            locations=geo_locations,
            genders=Targeting.Genders.male,
            interests=interests,
            behaviors=behaviors,
            automated_interest_and_behavior_targeting=False,
            automated_placements=True,
            reach_beyond_targeting=False,
        )

        adgroup, _ = account.create_adgroup(
            campaign=campaign,
            adgroup_name="tech",
            targeting=targeting,
            daily_budget=Money(amount=1),
            status=Status.paused,
            optimization=ObjectiveOptimizations.OutcomeAwareness.OptimizationGoals.reach,
            extra={
                FacebookAdgroup.ExtraFields.billing_event: FacebookAdgroup.BillingEvents.impressions,
                FacebookAdgroup.ExtraFields.bid_strategy: FacebookAdgroup.BidStrategy.LOWEST_COST_WITHOUT_CAP,
                # TODO: Add automatic bid amount.
                FacebookAdgroup.ExtraFields.bid_amount: 2 * 100,
                # FacebookAdgroup.ExtraFields.promoted_object: {
                #     ObjectiveOptimizations.OutcomeAwareness.PromotedObjects.page_id: ""
                # },
            },
        )

    def test_create_adgroup_with_mixins(self):
        campaign, _ = account.create_campaign(
            campaign_name="TESTING_CAMPAIGN_WITH_ADGROUP",
            objective=FacebookCampaign.CampaignObjective.outcome_sales,
            daily_budget=Money(amount=10, currency="USD"),
            status=Status.paused,
        )

        self.assertIsNotNone(campaign.campaign_id)

        geo = FacebookGeolocationTargeting(
            account=account, search_configuration=SearchConfiguration(limit=10)
        )

        geo_locations: list = [
            geo.search_country("Morocco"),
            # GeolocationTargeting.GeolocationTargetingResult(result=geo.available_continents_or_big_regions["europe"], geolocation_type=GeolocationTargeting.GeolocationTargetingType.region),
            # geo.transform_city_result(geo.search_city("Fez"), radius=10)
        ]

        search = FacebookInterestBehaviorTargeting(
            account, search_configuration=SearchConfiguration(limit=2)
        )

        targeting = Targeting(
            age_range=(18, 65),
            locations=geo_locations,
            genders=Targeting.Genders.male,
            automated_interest_and_behavior_targeting=False,
            automated_placements=True,
            reach_beyond_targeting=True,
            placements=FacebookPlacements(
                placements={
                    FacebookPlacements.Platforms.facebook: [
                        FacebookPlacements.Facebook.marketplace,
                        FacebookPlacements.Facebook.feed,
                    ],
                    FacebookPlacements.Platforms.instagram: [
                        FacebookPlacements.Instagram.story,
                        FacebookPlacements.Instagram.reels,
                        FacebookPlacements.Instagram.stream,
                    ],
                }
            ),
            devices=Device(
                device_type=Device.DevicesTypes.mobile,
                internet_types=Device.InternetTypes.wifi,
                mobile_operating_system=Device.MobileOperatingSystems.android,
            ),
            mixins=TargetingInterestBehaviorMixins(
                [
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(
                                ["Camera", "DSLR", "Mirrorless", "Film"]
                            )
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(
                                ["Adobe", "Photographer", "Film Maker"]
                            )
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Adobe"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Lens"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Alcohol"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Drinks"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Travel"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Wealth"])
                        ),
                    },
                ],
            ),
        )

        adgroup, _ = account.create_adgroup(
            campaign=campaign,
            adgroup_name="tech",
            targeting=targeting,
            daily_budget=Money(amount=1),
            status=Status.paused,
            optimization=ObjectiveOptimizations.OutcomeSales.OptimizationGoals.conversations,
            extra={
                FacebookAdgroup.ExtraFields.billing_event: FacebookAdgroup.BillingEvents.impressions,
                FacebookAdgroup.ExtraFields.bid_strategy: FacebookAdgroup.BidStrategy.LOWEST_COST_WITHOUT_CAP,
                # TODO: Add automatic bid amount.
                FacebookAdgroup.ExtraFields.bid_amount: 2 * 100,
            },
        )

        targeting = Targeting(
            age_range=(18, 22),
            locations=geo_locations,
            genders=Targeting.Genders.both,
            automated_interest_and_behavior_targeting=False,
            automated_placements=True,
            reach_beyond_targeting=True,
            placements=FacebookPlacements(
                placements={
                    FacebookPlacements.Platforms.facebook: [
                        FacebookPlacements.Facebook.marketplace,
                        FacebookPlacements.Facebook.feed,
                        FacebookPlacements.Facebook.right_hand_column,
                    ],
                    FacebookPlacements.Platforms.instagram: [
                        FacebookPlacements.Instagram.story,
                        FacebookPlacements.Instagram.reels,
                        FacebookPlacements.Instagram.stream,
                        FacebookPlacements.Instagram.profile_feed,
                    ],
                }
            ),
            devices=Device(
                device_type=Device.DevicesTypes.both,
                internet_types=Device.InternetTypes.cellular,
                mobile_operating_system=Device.MobileOperatingSystems.ios,
            ),
            mixins=TargetingInterestBehaviorMixins(
                [
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Bars"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Alcohol"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Adobe"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Lens"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Alcohol"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Drinks"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Travel"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Wealth"])
                        ),
                    },
                ],
            ),
        )

        adgroup.update_targeting(targeting=targeting)

    def test_get_all_instagram_pages(self):
        accounts = account.get_all_instagram_pages()

        self.assertGreater(len(accounts), 0)

    def test_create_instagram_photo_post(self):
        instagram_page = account.get_all_instagram_pages()[0]

        post, _ = instagram_page.create_photo_post(
            "https://i.pinimg.com/736x/f1/f7/17/f1f717f5de3bbf5b377457f0c3991dba.jpg",
            "Find me another way",
        )

        self.assertIsNotNone(post.post_id)

    def test_create_instagram_reel_post(self):
        instagram_page = account.get_all_instagram_pages()[0]

        post, _ = instagram_page.create_reels_post(
            "https://77be-105-66-4-29.ngrok-free.app/media/reels/2024-12-31_20-14-04_UTC_JMFJqjR.mp4",
            240.0,
            2,
            "Testing this video",
        )

        self.assertIsNotNone(post.post_id)

    def test_create_instagram_carousel_post(self):
        instagram_page = account.get_all_instagram_pages()[0]

        media_urls = [
            {
                "url": "https://pbs.twimg.com/profile_images/1539389003/Squirell_On_Fence_400x400.jpg",
                "media_type": MediaType.image,
            },
            {
                "url": "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerMeltdowns.mp4",
                "media_type": MediaType.video,
            },
        ]

        post, _ = instagram_page.create_carousel_posts(
            media_urls,
            300.00,
            4,
            "Testing this carousel",
        )

        self.assertIsNotNone(post.post_id)

    def test_create_instagram_story_post(self):
        instagram_page = account.get_all_instagram_pages()[0]

        media_type_url = {
            "url": "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/WeAreGoingOnBullrun.mp4",
            "media_type": MediaType.video,
        }

        post, _ = instagram_page.create_story_post(media_type_url, 60.0, 6)

        self.assertIsNotNone(post.post_id)

    def test_get_instagram_post_insights(self):

        post_id = "17995862033726752"

        instagram_post = InstagramPost(post_id, account.access_token)

        instagram_post.fetch_numerical_insights()

        likes = instagram_post.get_likes()
        comments = instagram_post.get_comments()
        reach = instagram_post.get_reach()
        # views = instagram_post.get_views()
        print(reach)
        for insight in [likes, comments, reach]:
            self.assertIsNotNone(insight)

    def test_get_instagram_post_content(self):
        post_id = "18046349137932096"

        instagram_post = InstagramPost(post_id, account.access_token)

        instagram_post.fetch_post_content(reel=True)

        self.assertIsNotNone(instagram_post.permalink)
        self.assertIsNotNone(instagram_post.caption)
        self.assertIsNotNone(instagram_post.thumbnail)
        self.assertIsNotNone(instagram_post.media_type)
        self.assertIsNotNone(instagram_post.media_url)

    def test_get_instagram_posts(self):

        instagram_page = account.get_all_instagram_pages()[0]

        limit = 100

        posts = instagram_page.get_all_posts(limit)

        for post in posts:
            print(post.post_id)

        self.assertIsNotNone(posts)

    def test_create_ad(self):
        campaign, _ = account.create_campaign(
            campaign_name="TESTING_CAMPAIGN_WITH_ADGROUP",
            objective=FacebookCampaign.CampaignObjective.outcome_sales,
            daily_budget=Money(amount=10, currency="USD"),
            status=Status.paused,
        )

        self.assertIsNotNone(campaign.campaign_id)

        geo = FacebookGeolocationTargeting(
            account=account, search_configuration=SearchConfiguration(limit=10)
        )

        geo_locations: list = [
            geo.search_country("Morocco"),
        ]

        search = FacebookInterestBehaviorTargeting(
            account, search_configuration=SearchConfiguration(limit=2)
        )

        targeting = Targeting(
            age_range=(18, 65),
            locations=geo_locations,
            genders=Targeting.Genders.male,
            automated_interest_and_behavior_targeting=False,
            automated_placements=True,
            reach_beyond_targeting=True,
            placements=FacebookPlacements(
                placements={
                    FacebookPlacements.Platforms.instagram: [
                        FacebookPlacements.Instagram.story,
                        FacebookPlacements.Instagram.reels,
                        FacebookPlacements.Instagram.stream,
                    ],
                }
            ),
            devices=Device(
                device_type=Device.DevicesTypes.mobile,
                internet_types=Device.InternetTypes.wifi,
                mobile_operating_system=Device.MobileOperatingSystems.android,
            ),
            mixins=TargetingInterestBehaviorMixins(
                [
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(
                                ["Camera", "DSLR", "Mirrorless", "Film"]
                            )
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(
                                ["Adobe", "Photographer", "Film Maker"]
                            )
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Adobe"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Lens"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Alcohol"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Drinks"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Travel"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Wealth"])
                        ),
                    },
                ],
            ),
        )

        instagram_page = account.get_all_instagram_pages()[0]
        facebook_page = account.get_all_facebook_pages()[0]

        adgroup, _ = account.create_adgroup(
            campaign=campaign,
            adgroup_name="tech",
            targeting=targeting,
            daily_budget=Money(amount=1),
            status=Status.paused,
            optimization=ObjectiveOptimizations.OutcomeSales.OptimizationGoals.conversations,
            extra={
                FacebookAdgroup.ExtraFields.billing_event: FacebookAdgroup.BillingEvents.impressions,
                FacebookAdgroup.ExtraFields.bid_strategy: FacebookAdgroup.BidStrategy.LOWEST_COST_WITHOUT_CAP,
                FacebookAdgroup.ExtraFields.destination_type: FacebookAdgroup.DestinationType.instagram_direct,
                FacebookAdgroup.ExtraFields.instagram_actor_id: instagram_page.business_account_id,
                FacebookAdgroup.ExtraFields.promoted_object: {
                    "page_id": instagram_page.page_id
                },
                # TODO: Add automatic bid amount.
                FacebookAdgroup.ExtraFields.bid_amount: 2 * 100,
            },
        )

        post = Post(post_id="18077710798608360")

        self.assertIsNotNone(post.post_id)

        self.creative = account.create_adcreative_from_post(
            "any name",
            instagram_page,
            facebook_page,
            post,
            destination=None,
            call_to_action_type=FacebookAdAccount.CallToActionTypes.instagram_message,
            link="https://www.instagram.com",
        )

        self.assertIsNotNone(self.creative)

        ad, _ = account.create_ad("any ad", adgroup, self.creative, Status.paused)

        self.assertIsNotNone(ad.ad_id)

    def test_create_engagement_ad(self):
        campaign, _ = account.create_campaign(
            campaign_name="TESTING_CAMPAIGN_WITH_ADGROUP",
            objective=FacebookCampaign.CampaignObjective.outcome_awareness,
            status=Status.active,
        )

        self.assertIsNotNone(campaign.campaign_id)

        geo = FacebookGeolocationTargeting(
            account=account, search_configuration=SearchConfiguration(limit=10)
        )

        geo_locations: list = [
            geo.search_country("Morocco"),
        ]

        search = FacebookInterestBehaviorTargeting(
            account, search_configuration=SearchConfiguration(limit=2)
        )

        targeting = Targeting(
            age_range=(18, 32),
            locations=geo_locations,
            genders=Targeting.Genders.male,
            automated_interest_and_behavior_targeting=False,
            placements=FacebookPlacements(
                placements={
                    FacebookPlacements.Platforms.instagram: [
                        FacebookPlacements.Instagram.story,
                        FacebookPlacements.Instagram.reels,
                        FacebookPlacements.Instagram.stream,
                    ],
                }
            ),
            mixins=TargetingInterestBehaviorMixins(
                [
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(
                                ["Camera", "DSLR", "Mirrorless", "Film"]
                            )
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(
                                ["Adobe", "Photographer", "Film Maker"]
                            )
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Adobe"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Lens"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Alcohol"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Drinks"])
                        ),
                    },
                    {
                        "interests": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_interests_by_keywords(["Travel"])
                        ),
                        "behaviors": FacebookInterestBehaviorTargeting.export_interest_behavior_targeting_result(
                            search.search_behaviors_by_keywords(["Wealth"])
                        ),
                    },
                ],
            ),
        )

        instagram_page = account.get_all_instagram_pages()[0]
        facebook_page = account.get_all_facebook_pages()[0]

        adgroup, _ = account.create_adgroup(
            campaign=campaign,
            adgroup_name="tech",
            targeting=targeting,
            daily_budget=Money(amount=20),
            status=Status.active,
            optimization=ObjectiveOptimizations.OutcomeAwareness.OptimizationGoals.reach,
            extra={
                FacebookAdgroup.ExtraFields.billing_event: FacebookAdgroup.BillingEvents.impressions,
                FacebookAdgroup.ExtraFields.bid_strategy: FacebookAdgroup.BidStrategy.LOWEST_COST_WITHOUT_CAP,
                FacebookAdgroup.ExtraFields.destination_type: FacebookAdgroup.DestinationType.instagram_direct,
                FacebookAdgroup.ExtraFields.instagram_actor_id: instagram_page.business_account_id,
                FacebookAdgroup.ExtraFields.promoted_object: {
                    "page_id": instagram_page.page_id
                },
                # TODO: Add automatic bid amount.
                # FacebookAdgroup.ExtraFields.bid_amount: 2 * 100,
            },
        )

        post = instagram_page.create_photo_post(
            "https://images.visualelectric.com/28e38221-62fb-49c6-a327-efbff65cb334/large",
            "Find me another way",
        )

        self.assertIsNotNone(post.post_id)

        self.creative = account.create_adcreative_from_post(
            "any name",
            instagram_page,
            facebook_page,
            post,
            destination=FacebookAdgroup.DestinationType.instagram_direct,
            call_to_action_type=FacebookAdAccount.CallToActionTypes.shop_now,
            link=None,
        )

        self.assertIsNotNone(self.creative)

        ad, _ = account.create_ad("any ad", adgroup, self.creative, Status.active)

        self.assertIsNotNone(ad.ad_id)

    def doCleanups(self) -> None:
        # account.delete_campaign_by_name("TESTING_CAMPAIGN_WITH_ADGROUP")
        pass


if __name__ == "__main__":
    unittest.main()
