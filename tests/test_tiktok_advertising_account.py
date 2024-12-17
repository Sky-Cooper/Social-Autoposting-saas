import os
import sys

sys.path.append(os.getcwd())

from intelmarketer.tiktok_advertising_account import TiktokAdAccount
from intelmarketer.campaign import Campaign
from intelmarketer.money import Money
import unittest


class TiktokAdAccountTests(unittest.TestCase):
    def setUp(self) -> None:
        access_token = ""
        app_secret = ""
        app_id = ""
        ad_account_id = ""
