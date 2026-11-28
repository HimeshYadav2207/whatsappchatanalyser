from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji
import re
from pathlib import Path

extract = URLExtract()

def media_mask(df):
    return df["message"].str.strip().str.fullmatch(r"<?(?:media|image|video|audio|sticker|gif|document|contact|voice message) omitted>?", case=False, na=False)

def clean_messages(df):
    return df[~media_mask(df) & ~df["message"].str.strip().str.fullmatch(r"(?:this message was deleted|you deleted this message|message deleted)[.!]?", case=False, na=False)]

def tokens(df):
    stop = set(Path(__file__).with_name("stop_hinglish.txt").read_text(encoding="utf-8").lower().split())
    for message in clean_messages(df)["message"]:
        message = re.sub(r"https?://\S+|www\.\S+", "", message.lower())
        yield from (w for w in re.findall(r"[^\W\d_]+", message) if w not in stop)

def fetch_stats(selected_user, df):
    if selected_user != "Overall":
        df = df[df["user"] == selected_user]
    clean = clean_messages(df)
    return len(df), sum(len(m.split()) for m in clean["message"]), int(media_mask(df).sum()), sum(len(extract.find_urls(m)) for m in clean["message"])

def most_busy_users(df):
    x = df['user'].value_counts().head()
    df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'index': 'name', 'user': 'percent'})
    return x,df

def create_wordcloud(selected_user, df):
    if selected_user != "Overall":
        df = df[df["user"] == selected_user]
    return WordCloud(width=900,height=450,background_color="#0b1018",colormap="viridis",collocations=False).generate_from_frequencies(Counter(tokens(df)))

def most_common_words(selected_user, df):
    if selected_user != "Overall":
        df = df[df["user"] == selected_user]
    return pd.DataFrame(Counter(tokens(df)).most_common(20))

def emoji_helper(selected_user, df):
    if selected_user != "Overall":
        df = df[df["user"] == selected_user]
    counts = Counter(e["emoji"] for m in clean_messages(df)["message"] for e in emoji.emoji_list(m))
    return pd.DataFrame(counts.most_common())

def monthly_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()

    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))

    timeline['time'] = time

    return timeline

def daily_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()

    return daily_timeline

def week_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()

def activity_heatmap(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

    return user_heatmap














