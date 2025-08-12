# LinkedIn portal placeholder.
# LinkedIn is JS-heavy and often requires login. We plan to implement a Selenium/Playwright based fetcher here later.
class Portal:
    def __init__(self, config):
        self.config = config

    def fetch(self, keyword, location='All-Australia', max_pages=1):
        print('[linkedin] Placeholder fetch called. Implement Selenium-based fetcher when ready.')
        return []
