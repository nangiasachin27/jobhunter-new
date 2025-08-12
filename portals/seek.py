import requests, time, re, urllib.parse
from bs4 import BeautifulSoup
from portals.base_portal import PortalBase

BASE_URL = 'https://www.seek.com.au'

class Portal(PortalBase):
    def __init__(self, config):
        super().__init__(config)

    def fetch(self, keyword, location='All-Australia', max_pages=1, delay=1.0):
        results = []
        headers = {'User-Agent': 'Mozilla/5.0 (compatible; JobHunter/1.0)'}
        search_term = urllib.parse.quote_plus(keyword)
        for page in range(1, max_pages+1):
            url = f"{BASE_URL}/{search_term}-jobs/in-{urllib.parse.quote_plus(location)}?page={page}&sortmode=ListedDate"
            try:
                r = requests.get(url, headers=headers, timeout=15)
                if r.status_code != 200:
                    break
                soup = BeautifulSoup(r.text, 'html.parser')
                cards = soup.find_all('article')
                if not cards:
                    # fallback to links
                    cards = soup.find_all('a', href=True)
                for c in cards:
                    title_tag = c.find('a', attrs={'data-automation':'jobTitle'}) or c.find('a', href=True)
                    if not title_tag:
                        continue
                    link = title_tag.get('href')
                    if link and not link.startswith('http'):
                        link = urllib.parse.urljoin(BASE_URL, link)
                    title = title_tag.get_text(strip=True)
                    company_tag = c.find(attrs={'data-automation':'jobCompany'})
                    company = company_tag.get_text(strip=True) if company_tag else None
                    loc_tag = c.find(attrs={'data-automation':'jobLocation'})
                    location = loc_tag.get_text(strip=True) if loc_tag else None
                    summary_tag = c.find('span', attrs={'data-automation':'jobShortDescription'})
                    summary = summary_tag.get_text(strip=True) if summary_tag else ''
                    job_id = None
                    if link:
                        m = re.search(r"/(?:job/)?(\d+)", link)
                        job_id = m.group(1) if m else link
                    results.append({'id': job_id or link, 'title': title, 'company': company, 'location': location, 'summary': summary, 'link': link})
                time.sleep(delay)
            except Exception as e:
                print('[seek] error', e)
                break
        # dedupe
        seen = set()
        unique = []
        for r in results:
            jid = r.get('id') or r.get('link')
            if jid not in seen:
                unique.append(r)
                seen.add(jid)
        return unique
