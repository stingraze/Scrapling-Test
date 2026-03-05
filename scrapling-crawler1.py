from scrapling import Fetcher
import sys
url = sys.argv[1]
page = Fetcher.get(url)

links = page.css('a::attr(href)')
for link in links:
    print(link)
