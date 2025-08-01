import streamlit as st
import snscrape.modules.twitter as sntwitter
import ollama
from PIL import Image, ImageDraw, ImageFont
import tempfile
import requests

st.set_page_config(page_title="ShadowMe", page_icon="👤", layout="centered")
st.title("ShadowMe: Twitter Persona Analyzer 👤")

def fetch_tweets(handle, count=20):
    tweets = []
    for i, tweet in enumerate(sntwitter.TwitterUserScraper(handle).get_items()):
        if i >= count:
            break
        tweets.append(tweet.content)
    return tweets

def analyze_with_mixtral(tweets):
    prompt = f"""Analyze the following tweets for persona, tone, topics, style, and suggest branding improvements.
Tweets:
{tweets}

Return a summary in this format:
- Persona: 
- Tone: 
- Common Themes: 
- Suggested Improvements: 
"""
    response = ollama.chat(model="mixtral", messages=[{"role": "user", "content": prompt}])
    return response['message']['content']

def fetch_news(handle):
    # Use Twitter handle to guess name, search news via Bing API or similar
    # (You can replace this with your news API)
    name = handle.lstrip('@')
    query = f"{name} news"
    try:
        bing_key = st.secrets["BING_API_KEY"]
        url = f"https://api.bing.microsoft.com/v7.0/news/search?q={query}&count=3"
        headers = {"Ocp-Apim-Subscription-Key": bing_key}
        r = requests.get(url, headers=headers)
        data = r.json()
        news_items = [
            f"[{item['name']}]({item['url']}) - {item.get('description','')}"
            for item in data.get("value", [])
        ]
        return "\n".join(news_items) if news_items else "No recent news found."
    except Exception:
        return "News search unavailable."

def create_report_image(summary, handle):
    # Simple text image for sharing
    W, H = 600, 400
    img = Image.new('RGB', (W, H), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    y = 10
    for line in [f"Report for {handle}"] + summary.split('\n'):
        draw.text((10, y), line, font=font, fill=(30, 30, 30))
        y += 20
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
    img.save(tmp.name)
    return tmp.name

st.write("Enter a Twitter handle to analyze their persona, tone, and branding based on recent tweets.")
handle = st.text_input("Twitter Handle", value="@elonmusk")
if handle and handle.startswith('@'):
    if st.button("Analyze"):
        with st.spinner("Fetching tweets and analyzing..."):
            tweets = fetch_tweets(handle)
            if not tweets:
                st.error("Couldn't fetch tweets. Is the handle correct/public?")
            else:
                summary = analyze_with_mixtral(tweets)
                st.subheader("AI Persona Summary")
                st.markdown(summary)
                st.subheader("Latest News")
                st.markdown(fetch_news(handle))
                # Branding guidance based on persona
                st.subheader("Branding Guidance")
                guidance = f"Consider your persona and tone for your audience. If you are a public figure, balance boldness with relatability. {summary.split('Suggested Improvements:')[-1]}"
                st.markdown(guidance)
                if st.button("Generate Shareable Report Image"):
                    img_path = create_report_image(summary, handle)
                    st.image(img_path, caption="Shareable Report")
                    st.success("Report image generated! Right-click to save.")

st.caption("Powered by snscrape, Mixtral (Ollama), and Bing News. For best results, use public Twitter handles.")