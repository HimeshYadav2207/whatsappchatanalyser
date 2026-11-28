# ChatLens Pro

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-34d399) ![Gemini](https://img.shields.io/badge/AI-Gemini-6366f1) ![Version](https://img.shields.io/badge/version-1.1-16836b)

**Beyond Messages. Into Insights.**

An AI-powered WhatsApp conversation analytics dashboard built with Python and Streamlit.

[Launch live demo](https://chatlens-pro.streamlit.app/)

## Project highlights

Tested interactively with a WhatsApp export containing 16,398 messages spanning over two years. A built-in synthetic demo lets visitors explore the app without uploading private conversations.

## Features

- Android and iOS text export parsing, including multiline messages
- Participant and date filters
- Daily and monthly activity, participant rankings and weekly heatmaps
- Word clouds, frequent words and emoji statistics
- Estimated reply gaps, session initiators and basic English sentiment analysis
- Searchable message history and CSV export
- Opt-in Gemini conversation summaries
- PDF analytics reports with optional AI insights
- Synthetic demo mode

## Architecture

```mermaid
flowchart TD
 A[WhatsApp TXT or demo] --> B[Parser: chat.py]
 B --> C[Pandas dataframe]
 C --> D[Filters and analytics]
 D --> E[Streamlit and Altair dashboard]
 D --> F[CSV and PDF exports]
 D --> G[Consent and limited message sample]
 G --> H[Gemini API]
 H --> I[AI insights]
 I --> F
```

## Technology stack

Python, Streamlit, Pandas, Altair, Matplotlib, TextBlob, WordCloud, Requests and Google Gemini API.

## Run locally

```bash
git clone -b chatlens-ui https://github.com/HimeshYadav2207/whatsappchatanalyser.git
cd whatsappchatanalyser
python -m venv .venv
# Activate the virtual environment for your OS
pip install -r requirements.txt
streamlit run main.py
```

For optional AI features, create `.streamlit/secrets.toml` locally or use Streamlit Cloud Secrets:

```toml
GEMINI_API_KEY = "your-key"
```

Never commit this file or share your key. The optional `GEMINI_MODEL` setting overrides the default model if availability changes.

## Usage

Export a WhatsApp chat without media, upload the TXT file, select participants and dates, and explore the dashboard. Alternatively, use the synthetic demo. Generate AI insights only with permission, then optionally include them in the PDF export.

## Privacy and limitations

Uploaded messages are processed by the hosted app. AI analysis sends up to 200 recent selected messages and 16,000 characters to Google Gemini only after consent. V1.1 additionally masks detected participant names, common phone numbers, emails and web links. This is best-effort redaction, not guaranteed anonymization. PDF charts use anonymous participant rankings, but AI output may contain personal information. Do not upload or publish private chats without permission.

Reply gaps and session starts are heuristics, not direct-reply detection. TextBlob may misclassify Hinglish and sarcasm. AI summaries cover a limited sample and can be inaccurate. Export formats vary; media contents are not analyzed.

## Project status

The redesigned app is maintained on `chatlens-ui`. Live deployment includes the dashboard and Gemini integration. V1.1 introduces improved media detection, text cleaning, emoji counting, a dark word cloud, richer synthetic data and persistent AI results. These latest changes are committed; deployment regression testing remains pending. Public screenshots are intentionally omitted until privacy-safe images can be uploaded.
