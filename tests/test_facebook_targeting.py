import os
import sys

sys.path.append(os.getcwd())

from intelmarketer.facebook_advertising_account import FacebookAdAccount
from intelmarketer.account import Account
from intelmarketer.facebook_targeting import (
    FacebookGeolocationTargeting,
    FacebookInterestBehaviorTargeting,
    SearchConfiguration,
)
import unittest
from dotenv import load_dotenv
import os

load_dotenv(".env")

access_token = os.environ.get("ACCESS_TOKEN")
app_secret = os.environ.get("APP_SECRET")
app_id = os.environ.get("APP_ID")
ad_account_id = os.environ.get("AD_ACCOUNT_ID")


class FacebookGeolocationTargetingTests(unittest.TestCase):
    def setUp(self):
        self.account: Account = FacebookAdAccount(
            access_token=access_token,
            app_secret=app_secret,
            app_id=app_id,
            ad_account_id=ad_account_id,
        )

        self.account.authenticate_account()
        self.targeting = FacebookGeolocationTargeting(self.account)

    def test_get_all_available_continents_or_big_regions(self):
        continents = self.targeting.get_all_available_continents_or_big_regions()

        self.assertIsNotNone(continents)

        for continent in continents.result:
            self.assertTrue(len(continent.property_name))
            self.assertTrue(len(continent.id))

    def test_get_country_by_code(self):
        country = self.targeting.get_country_by_code("US")

        self.assertEqual(country.result.property_name, "United States")
        self.assertIsNotNone(country.result.id)

    def test_search_countries(self):
        countries = self.targeting.search_country("Morocco")

        self.assertIsNotNone(countries)

        exists = False

        for country in countries.result:
            if country.id == "MA":
                exists = True

        self.assertTrue(exists)

    def test_search_state(self):
        states = self.targeting.search_state("Casablanca")

        self.assertIsNotNone(states)

        exists = False

        for state in states.result:
            if "Casablanca" in state.property_name:
                exists = True

        self.assertTrue(exists)

    def test_search_region(self):
        regions = self.targeting.search_region("Grand Casa")

        self.assertIsNotNone(regions)

        exists = False

        for region in regions.result:
            if "Grand Casablanca" in region.property_name:
                exists = True

        self.assertTrue(exists)

    def test_search_city(self):
        # TODO: Look up more into this.
        cities = self.targeting.search_city("Casablanca")

        self.assertIsNotNone(cities)

        exists = False

        for city in cities.result:
            if "Casablanca" in city.property_name:
                exists = True

        self.assertTrue(exists)


class FacebookInterestBehaviorTargetingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.account: Account = FacebookAdAccount(
            access_token=access_token,
            app_secret=app_secret,
            app_id=app_id,
            ad_account_id=ad_account_id,
        )

        self.account.authenticate_account()
        self.targeting = FacebookInterestBehaviorTargeting(self.account)

    def test_search_interests_by_keywords(self) -> None:
        interests = self.targeting.search_interests_by_keywords(
            ["Luxury", "Night life"]
        )

        # TODO: Deep dive into https://developers.facebook.com/docs/marketing-api/audiences/reference/targeting-search/
        # And provide implementation for the details.

        # TODO: Add an extra parameter to allow the user specify more informations.

        self.assertTrue(len(interests.result))

    def test_interests_suggestions_by_keywords(self) -> None:
        interests = self.targeting.suggestions_by_keywords(["Luxury", "Night life"])
        self.assertTrue(len(interests.result))

    def test_search_behaviors_by_keywords(self) -> None:
        targeting = FacebookInterestBehaviorTargeting(
            self.account, search_configuration=SearchConfiguration(limit=2)
        )
        behaviors = targeting.search_behaviors_by_keywords(["Luxury", "Night life"])

        self.assertTrue(len(behaviors.result))


if __name__ == "__main__":
    unittest.main()
