import os
import feedparser
import google.generativeai as genai
from datetime import datetime
import re

# 1. إعداد مفتاح Gemini API (واجهة برمجة تطبيقات جيميني) من الأسرار المحفوظة في جيت هب
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-3.5-flash-lite")

# 2. مصادر أخبار التكنولوجيا والذكاء الاصطناعي (روابط RSS)
RSS_FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"
]

ARTICLES_DIR = "articles"
os.makedirs(ARTICLES_DIR, exist_ok=True)

def slugify(text):
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '-', text).strip('-')
    return text[:60]

def generate_article_with_ai(title, summary, link):
    prompt = f"""
    You are an expert tech journalist writing for an English news website called 'PulseTech AI'.
    Based on the following news headline and brief summary, write a comprehensive, engaging, and SEO-friendly news article (around 450-600 words).
    Structure the article strictly with HTML tags (<h2>, <p>, <ul>, <li>) - do not include <html>, <head>, or <body> tags.
    Include:
    - An engaging introductory paragraph.
    - A 'Key Highlights' bulleted section.
    - A deeper analysis/context explaining why this matters for the future of Tech & AI.
    - A brief conclusion.
    
    Original Headline: {title}
    Brief Summary: {summary}
    """
    response = model.generate_content(prompt)
    return response.text

def save_article_page(filename, title, content, date_str, source_link):
    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | PulseTech AI</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f8fafc; color: #0f172a; line-height: 1.8; margin: 0; padding: 0; }}
        header {{ background: #0f172a; color: white; padding: 1rem 5%; }}
        header a {{ color: #60a5fa; text-decoration: none; font-size: 1.3rem; font-weight: bold; }}
        .container {{ max-width: 800px; margin: 2rem auto; background: white; padding: 2.5rem; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }}
        .meta {{ color: #64748b; font-size: 0.9rem; margin-bottom: 1.5rem; }}
        h1 {{ font-size: 2rem; line-height: 1.3; margin-top: 0; }}
        h2 {{ color: #1e293b; margin-top: 2rem; }}
        .ad-box {{ background: #e2e8f0; text-align: center; padding: 1rem; margin: 2rem 0; border-radius: 6px; color: #64748b; font-size: 0.85rem; }}
        .source {{ margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #e2e8f0; font-size: 0.9rem; color: #64748b; }}
    </style>
</head>
<body>
    <header><a href="../index.html">← PulseTech AI</a></header>
    <div class="container">
        <div class="meta">Published on {date_str} • Category: Tech & AI</div>
        <h1>{title}</h1>
        <div class="ad-box">Advertisement Space (Google AdSense)</div>
        {content}
        <div class="ad-box">Advertisement Space (Google AdSense)</div>
        <div class="source">Source reference: <a href="{source_link}" target="_blank" rel="nofollow">Original Report</a></div>
    </div>
</body>
</html>"""
    with open(os.path.join(ARTICLES_DIR, filename), "w", encoding="utf-8") as f:
        f.write(html_template)

def update_homepage(cards_html):
    with open("index.html", "r", encoding="utf-8") as f:
        index_content = f.read()
    
    placeholder = "<!-- ARTICLES_PLACEHOLDER -->"
    if placeholder in index_content:
        new_content = index_content.replace(placeholder, placeholder + "\n" + cards_html)
        with open("index.html", "w", encoding="utf-8") as f:
            f.write(new_content)

def main():
    new_cards_html = ""
    date_str = datetime.now().strftime("%B %d, %Y")
    count = 0

    for feed_url in RSS_FEEDS:
        feed = feedparser.parse(feed_url)
        # نأخذ أحدث خبر واحد فقط من كل مصدر في كل تشغيلة لتجنب تخطي الحدود المجانية
        for entry in feed.entries[:1]:
            title = entry.title
            slug = slugify(title) + ".html"
            filepath = os.path.join(ARTICLES_DIR, slug)

            if os.path.exists(filepath):
                continue

            print(f"Processing: {title}")
            summary = getattr(entry, "summary", "")
            ai_content = generate_article_with_ai(title, summary, entry.link)
            save_article_page(slug, title, ai_content, date_str, entry.link)

            card = f"""
            <div class="news-card">
                <div class="news-content">
                    <div class="news-date">{date_str}</div>
                    <a href="articles/{slug}" class="news-title">{title}</a>
                    <div class="news-summary">Read the full AI-analyzed report and key takeaways on this latest technology development.</div>
                    <a href="articles/{slug}" class="read-more">Read Full Article →</a>
                </div>
            </div>
            """
            new_cards_html += card
            count += 1

    if new_cards_html:
        update_homepage(new_cards_html)
        print(f"Successfully added {count} new articles.")
    else:
        print("No new articles found.")

if __name__ == "__main__":
    main()
