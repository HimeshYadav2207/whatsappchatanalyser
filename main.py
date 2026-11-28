import streamlit as st
import pandas as pd
import altair as alt
from textblob import TextBlob
import chat
import helper

st.set_page_config(page_title="ChatLens | Conversation Analytics", page_icon="💬", layout="wide")
st.markdown("""<style>
.stApp {background:#0b1018;color:#e5e7eb}
[data-testid="stSidebar"] {background:#111827}
[data-testid="stMetric"] {background:#131d2b;border:1px solid #263546;border-radius:16px;padding:18px}
[data-testid="stMetricValue"] {color:#34d399}
.block-container {max-width:1200px;padding-top:3rem}
h1,h2,h3 {color:#f1f5f9}
.stButton button {border-radius:10px}
</style>""", unsafe_allow_html=True)
st.title("ChatLens")
st.caption("CONVERSATION INTELLIGENCE  /  Beyond Messages. Into Insights.")
st.sidebar.header("ChatLens workspace")
source = st.sidebar.radio("Data source", ["Demo conversation", "Upload WhatsApp export"], index=0)
uploaded = None
if source == "Upload WhatsApp export":
    uploaded = st.sidebar.file_uploader("WhatsApp chat (.txt)", type=["txt"])
    if uploaded is None:
        st.info("Export a WhatsApp conversation without media and upload the TXT file in the sidebar.")
        st.stop()
    try:
        data = uploaded.getvalue().decode("utf-8-sig")
    except UnicodeDecodeError:
        st.error("Please upload a UTF-8 text export.")
        st.stop()
else:
    samples = ["Hello! How is the project going?", "Great progress today!", "Can we review the dashboard?", "Sure, let's meet tomorrow 😊", "Thanks for your help!", "I will send the notes soon.", "The design looks good 🚀", "We need to fix a bug."]
    data = "\n".join(f"[{day:02d}/11/26, {hour:02d}:15:00 PM] {'Alex' if i%2==0 else 'Sam'}: {samples[i%len(samples)]}" for day in range(1,15) for i,hour in enumerate(range(1,1+day%5+2)))
    st.info("Demo mode • Synthetic conversation, no personal chat required.")
try:
    df = chat.chat(data).dropna(subset=["date"])
except (ValueError, TypeError, AttributeError):
    st.error("This chat format is not supported by the current parser.")
    st.stop()
df = df[df["user"] != "group_notification"].copy()
if df.empty:
    st.warning("No supported messages found. The current parser expects bracketed day/month/year timestamps with AM/PM.")
    st.stop()
user = st.sidebar.selectbox("Participant", ["Overall"] + sorted(df["user"].unique().tolist()))
view = df if user == "Overall" else df[df["user"] == user]
st.sidebar.caption("Messages are processed by the hosted app. Only upload chats you have permission to analyze.")
st.caption(f"{view['date'].min():%d %b %Y} — {view['date'].max():%d %b %Y}")
n, words, _, links = helper.fetch_stats("Overall", view)
media = view["message"].str.strip().eq("<Media omitted>").sum()
for col, label, value in zip(st.columns(4), ["Messages", "Words", "Media omitted", "Links"], [n, words, media, links]):
    col.metric(label, f"{value:,}")

def chart_style(chart):
    return chart.properties(height=270).configure_view(stroke=None).configure_axis(labelColor="#a8b5c7", titleColor="#a8b5c7", gridColor="#263546").configure_legend(labelColor="#a8b5c7", titleColor="#a8b5c7").configure(background="transparent")

overview, language, insights, history = st.tabs(["Overview", "Words & emojis", "Insights", "Chat history"])
with overview:
    st.subheader("Conversation activity")
    daily = view.groupby("only_date").size().reset_index(name="Messages")
    daily["only_date"] = pd.to_datetime(daily["only_date"])
    line = alt.Chart(daily).mark_line(color="#34d399", point=True).encode(x=alt.X("only_date:T", title="Date"), y="Messages:Q", tooltip=["only_date:T","Messages:Q"]).interactive()
    st.altair_chart(chart_style(line), use_container_width=True, theme=None)
    left,right = st.columns(2)
    with left:
        st.subheader("Participant activity")
        counts = view["user"].value_counts().rename_axis("Participant").reset_index(name="Messages")
        st.altair_chart(chart_style(alt.Chart(counts).mark_bar(color="#34d399").encode(x="Messages:Q",y=alt.Y("Participant:N",sort="-x"),tooltip=["Participant","Messages"])),use_container_width=True,theme=None)
    with right:
        st.subheader("Weekly activity")
        heat = view.groupby(["day_name","hour"]).size().reset_index(name="Messages")
        st.altair_chart(chart_style(alt.Chart(heat).mark_rect().encode(x=alt.X("hour:O",title="Hour"),y=alt.Y("day_name:N",title="Day",sort=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]),color=alt.Color("Messages:Q",scale=alt.Scale(scheme="greens")),tooltip=["day_name","hour","Messages"])),use_container_width=True,theme=None)
    st.subheader("Monthly timeline")
    monthly = view.groupby(view["date"].dt.to_period("M")).size().reset_index(name="Messages")
    monthly["date"] = monthly["date"].dt.to_timestamp()
    st.altair_chart(chart_style(alt.Chart(monthly).mark_bar(color="#34d399").encode(x=alt.X("date:T",title="Month"),y="Messages:Q",tooltip=["date:T","Messages"])),use_container_width=True,theme=None)
with language:
    st.subheader("Frequently used words")
    clean = view[~view["message"].str.strip().eq("<Media omitted>")]
    common = helper.most_common_words("Overall", clean)
    if not common.empty:
        common.columns = ["Word","Count"]
        st.altair_chart(chart_style(alt.Chart(common).mark_bar(color="#34d399").encode(x="Count:Q",y=alt.Y("Word:N",sort="-x"),tooltip=["Word","Count"])),use_container_width=True,theme=None)
        try:
            wc = helper.create_wordcloud("Overall", clean)
            st.image(wc.to_array(), caption="Word cloud")
        except ValueError:
            st.caption("Not enough words for a word cloud.")
    else:
        st.info("No eligible words found.")
    st.subheader("Emoji usage")
    emojis = helper.emoji_helper("Overall", view)
    if not emojis.empty:
        emojis.columns = ["Emoji","Count"]
        st.dataframe(emojis, hide_index=True, use_container_width=True)
    else:
        st.caption("No emojis found.")
with insights:
    st.subheader("Conversation insights")
    polarity = view["message"].map(lambda m: TextBlob(str(m)).sentiment.polarity)
    labels = polarity.map(lambda p: "Positive" if p>0 else ("Negative" if p<0 else "Neutral"))
    sentiment = labels.value_counts().rename_axis("Sentiment").reset_index(name="Messages")
    st.altair_chart(chart_style(alt.Chart(sentiment).mark_arc(innerRadius=65).encode(theta="Messages:Q",color=alt.Color("Sentiment:N",scale=alt.Scale(domain=["Positive","Neutral","Negative"],range=["#34d399","#64748b","#f87171"])),tooltip=["Sentiment","Messages"])),use_container_width=True,theme=None)
    st.caption("TextBlob is a basic English sentiment estimator; Hinglish, sarcasm and context may be misclassified.")
    st.write(f"Most active participant: **{view['user'].value_counts().idxmax()}**")
    st.metric("Average message length", f"{view['message'].str.len().mean():.1f} characters")
    st.caption("These are descriptive statistics, not personality or relationship assessments.")
with history:
    st.subheader("Explore messages")
    search = st.text_input("Search messages")
    filtered = view[view["message"].str.contains(search,case=False,regex=False,na=False)] if search else view
    st.dataframe(filtered[["date","user","message"]],hide_index=True,use_container_width=True)
    st.download_button("Export filtered messages (CSV)",filtered[["date","user","message"]].to_csv(index=False).encode("utf-8"),"chatlens_messages.csv","text/csv")
st.divider()
st.caption("ChatLens • Python · Streamlit · Pandas · Altair · TextBlob")
