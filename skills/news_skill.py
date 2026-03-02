import urllib.request
from xml.etree import ElementTree

def execute(context=None):
    """
    Fetches the top news headlines using the BBC World News RSS feed.
    """
    url = "http://feeds.bbci.co.uk/news/world/rss.xml"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            xml_data = response.read()
            
        root = ElementTree.fromstring(xml_data)
        
        headlines = []
        # Find all 'item' elements and extract 'title'
        for item in root.findall('./channel/item')[:5]:
            title = item.find('title').text
            if title:
                headlines.append(title)
                
        if not headlines:
            return "I couldn't find any recent headlines."
            
        news_report = "Here are the top world news headlines:\n"
        for i, headline in enumerate(headlines, 1):
            news_report += f"{i}. {headline}\n"
            
        return news_report
        
    except Exception as e:
        return f"I encountered an error while fetching the news: {e}"
