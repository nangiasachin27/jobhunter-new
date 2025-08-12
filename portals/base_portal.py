class PortalBase:
    def __init__(self, config):
        self.config = config

    def fetch(self, keyword, location='All-Australia', max_pages=1):
        raise NotImplementedError('fetch must be implemented by portal plugins')
