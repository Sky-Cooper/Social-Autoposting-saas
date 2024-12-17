from intelmarketer.adgroup import AdGroup

class Ad:
    def __init__(self, name: str, adgroup: AdGroup, ad_id: str, status: str):
        self.name = name
        self.adgroup = adgroup
        self.ad_id = ad_id
        self.status = status

    def delete(self):
        pass

    def activate_ad(self):
        pass

    def pause_ad(self):
        pass
