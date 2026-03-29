#!/usr/bin/env python3.11
"""
毎日の情報収集スクリプト（リアルタイム検索対応版）
- AI関連の最新情報 (5件)
- SNSでかなり流行っているもの (5件)
- 世界の大きなニュース (5件)
- X/Threadsバズ投稿分析（note副業向け）
- YouTube更新情報 (3チャンネル)
"""

import os
import json
import time
import datetime
import subprocess
import warnings
import requests
import feedparser

warnings.filterwarnings('ignore')

try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS
from openai import OpenAI

# ===== 設定 =====
YOUTUBE_CHANNELS = [
    {"name": "にゃんたのAIチャンネル", "handle": "@aivtuber2866",
     "url": "https://www.youtube.com/@aivtuber2866/videos"},
    {"name": "Shin Coding Tutorial", "handle": "@programming_tutorial_youtube",
     "url": "https://www.youtube.com/@programming_tutorial_youtube/videos"},
    {"name": "#usutaku_channel", "handle": "@usutaku",
     "url": "https://www.youtube.com/@usutaku/videos"},
]

client = OpenAI()


# ===== DuckDuckGo リアルタイム検索 =====

def ddg_news_search(query: str, max_results: int = 8, region: str = 'jp-jp') -> list:
    """DuckDuckGoでリアルタイムニュースを検索する"""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(query, max_results=max_results, region=region))
        return results
    except Exception as e:
        print(f"DDG検索エラー ({query}): {e}")
        return []


def ddg_text_search(query: str, max_results: int = 5, region: str = 'jp-jp') -> list:
    """DuckDuckGoでテキスト検索する"""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results, region=region))
        return results
    except Exception as e:
        print(f"DDGテキスト検索エラー ({query}): {e}")
        return []


def format_date(date_str: str) -> str:
    """日付文字列を日本語形式に変換する"""
    if not date_str:
        return ''
    try:
        # ISO 8601形式
        from dateutil import parser as dateparser
        dt = dateparser.parse(date_str)
        return dt.strftime('%Y年%m月%d日')
    except:
        try:
            # YYYY-MM-DD形式
            dt = datetime.datetime.strptime(date_str[:10], '%Y-%m-%d')
            return dt.strftime('%Y年%m月%d日')
        except:
            return date_str[:10] if len(date_str) >= 10 else date_str


def summarize_with_ai(title: str, body: str, category: str) -> str:
    """AIで記事の要約を生成する"""
    try:
        prompt = f"""以下の{category}記事を日本語で2〜3文に要約してください。
タイトル: {title}
本文: {body[:500] if body else '（本文なし）'}

要約のみを返してください（箇条書き不要）。"""
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=200
        )
        return response.choices[0].message.content.strip()
    except:
        return body[:150] if body else title


def get_twice_news(count: int = 5) -> list:
    """TWICEの最新情報をリアルタイムで取得する"""
    print("  TWICE情報を検索中...")
    queries = [
        "TWICE 最新情報 ニュース 2026",
        "TWICE 新曲 ライブ ツアー カムバック 2026",
        "TWICE メンバー 活動 インスタ 2026"
    ]
    
    all_results = []
    for q in queries:
        results = ddg_news_search(q, max_results=5)
        all_results.extend(results)
        time.sleep(3)
    
    # 重複除去（URLベース）
    seen_urls = set()
    unique_results = []
    for r in all_results:
        url = r.get('url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(r)
    
    unique_results.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    items = []
    for r in unique_results[:count]:
        title = r.get('title', '')
        body = r.get('body', '')
        url = r.get('url', '')
        source = r.get('source', '')
        date_raw = r.get('date', '')
        
        summary = summarize_with_ai(title, body, 'TWICE')
        
        items.append({
            'title': title,
            'summary': summary,
            'source': source,
            'url': url,
            'date': format_date(date_raw)
        })
    
    return items


def get_ai_news(count: int = 5) -> list:
    """AI関連の最新ニュースをリアルタイムで取得する"""
    print("  AI情報を検索中...")
    queries = [
        "AI 人工知能 最新 ChatGPT Claude Gemini 2026",
        "生成AI LLM 新機能 リリース 2026",
        "OpenAI Anthropic Google AI 発表 2026"
    ]
    
    all_results = []
    for q in queries:
        results = ddg_news_search(q, max_results=5)
        all_results.extend(results)
        time.sleep(3)
    
    # 重複除去（URLベース）
    seen_urls = set()
    unique_results = []
    for r in all_results:
        url = r.get('url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(r)
    
    # 最新順にソート
    unique_results.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    items = []
    for r in unique_results[:count]:
        title = r.get('title', '')
        body = r.get('body', '')
        url = r.get('url', '')
        source = r.get('source', '')
        date_raw = r.get('date', '')
        
        summary = summarize_with_ai(title, body, 'AI')
        
        items.append({
            'title': title,
            'summary': summary,
            'source': source,
            'url': url,
            'date': format_date(date_raw)
        })
    
    return items


def get_sns_trends(count: int = 5) -> list:
    """SNSトレンドをリアルタイムで取得する"""
    print("  SNSトレンドを検索中...")
    queries = [
        "SNS Twitter X トレンド バズ 流行 2026年3月",
        "TikTok Instagram 話題 バズ 2026",
        "X Twitter 炎上 話題 トレンド 最新"
    ]
    
    all_results = []
    for q in queries:
        results = ddg_news_search(q, max_results=4)
        all_results.extend(results)
        time.sleep(3)
    
    # 重複除去
    seen_urls = set()
    unique_results = []
    for r in all_results:
        url = r.get('url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(r)
    
    unique_results.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    items = []
    for r in unique_results[:count]:
        title = r.get('title', '')
        body = r.get('body', '')
        url = r.get('url', '')
        source = r.get('source', '')
        date_raw = r.get('date', '')
        
        summary = summarize_with_ai(title, body, 'SNSトレンド')
        
        items.append({
            'title': title,
            'summary': summary,
            'source': source,
            'url': url,
            'date': format_date(date_raw)
        })
    
    return items


def get_world_news(count: int = 5) -> list:
    """世界の大きなニュースをリアルタイムで取得する"""
    print("  世界ニュースを検索中...")
    queries = [
        "世界 国際ニュース 重要 政治 経済 2026年3月",
        "アメリカ 中国 ロシア ウクライナ ニュース 最新",
        "国連 G7 G20 国際 重要ニュース 2026"
    ]
    
    all_results = []
    for q in queries:
        results = ddg_news_search(q, max_results=4)
        all_results.extend(results)
        time.sleep(3)
    
    # 重複除去
    seen_urls = set()
    unique_results = []
    for r in all_results:
        url = r.get('url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(r)
    
    unique_results.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    items = []
    for r in unique_results[:count]:
        title = r.get('title', '')
        body = r.get('body', '')
        url = r.get('url', '')
        source = r.get('source', '')
        date_raw = r.get('date', '')
        
        summary = summarize_with_ai(title, body, '世界ニュース')
        
        items.append({
            'title': title,
            'summary': summary,
            'source': source,
            'url': url,
            'date': format_date(date_raw)
        })
    
    return items


def get_buzz_posts_analysis() -> dict:
    """X/Threadsのバズ投稿分析（note副業向け）- リアルタイム検索ベース"""
    print("  バズ投稿を分析中...")
    
    # リアルタイムでバズ投稿を検索
    x_buzz_raw = ddg_news_search("X Twitter バズ 投稿 話題 フォロワー増加 2026", max_results=5)
    threads_buzz_raw = ddg_news_search("Threads バズ 投稿 話題 2026", max_results=5)
    note_raw = ddg_news_search("note 副業 バズ 記事 収益 2026", max_results=5)
    
    time.sleep(0.5)
    
    # 収集した情報をAIで分析
    x_titles = '\n'.join([r.get('title', '') + ' - ' + r.get('body', '')[:100] for r in x_buzz_raw[:5]])
    threads_titles = '\n'.join([r.get('title', '') + ' - ' + r.get('body', '')[:100] for r in threads_buzz_raw[:5]])
    note_titles = '\n'.join([r.get('title', '') + ' - ' + r.get('body', '')[:100] for r in note_raw[:5]])
    
    today = datetime.datetime.now().strftime('%Y年%m月%d日')
    
    prompt = f"""今日は{today}です。
以下のリアルタイムの検索結果を基に、note副業を行いたいユーザーのためにSNSバズ投稿を分析してください。

【X（Twitter）の最新バズ情報】
{x_titles if x_titles else '（情報なし）'}

【Threadsの最新バズ情報】
{threads_titles if threads_titles else '（情報なし）'}

【noteの最新トレンド】
{note_titles if note_titles else '（情報なし）'}

以下の形式でJSONとして返してください（コードブロックなし）：
{{
  "x_buzz": [
    {{
      "theme": "バズテーマ・トピック",
      "pattern": "投稿の構成パターン（例：問題提起→解決策→行動促進）",
      "example_hook": "フック文の例（実際に使えるもの）",
      "why_buzz": "なぜバズったか（分析）",
      "note_application": "noteへの応用方法"
    }}
  ],
  "threads_buzz": [
    {{
      "theme": "バズテーマ・トピック",
      "pattern": "投稿の構成パターン",
      "example_hook": "フック文の例（実際に使えるもの）",
      "why_buzz": "なぜバズったか（分析）",
      "note_application": "noteへの応用方法"
    }}
  ],
  "note_tips": [
    "今日のnote執筆のコツ・アドバイス（具体的に）"
  ]
}}

X/Threadsで実際にバズっているジャンル（AI、副業、ライフハック、健康、お金、自己啓発など）を分析し、
note副業に活かせる具体的なアドバイスを提供してください。3件ずつ返してください。
JSONのみを返してください。"""

    try:
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": "あなたはSNSマーケティングとコンテンツ分析の専門家です。JSONのみを返してください。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            max_tokens=2500
        )
        
        content = response.choices[0].message.content.strip()
        if '```json' in content:
            content = content.split('```json')[1].split('```')[0].strip()
        elif '```' in content:
            content = content.split('```')[1].split('```')[0].strip()
        
        return json.loads(content)
    except Exception as e:
        print(f"バズ分析エラー: {e}")
        return {"x_buzz": [], "threads_buzz": [], "note_tips": []}


def get_youtube_latest_videos(channel_url: str, channel_name: str, max_results: int = 3) -> list:
    """yt-dlpを使って最新動画を取得（ショート動画除外）"""
    try:
        result = subprocess.run(
            ['yt-dlp', '--flat-playlist', '--dump-json',
             '--playlist-items', f'1-{max_results * 3}', channel_url],
            capture_output=True, text=True, timeout=60
        )
        
        lines = [l for l in result.stdout.split('\n') if l.strip()]
        videos = []
        
        for line in lines:
            try:
                d = json.loads(line)
                title = d.get('title', '')
                url = d.get('url', '')
                duration = d.get('duration', 0) or 0
                
                # ショート動画を除外（60秒以下 or タイトルに#Shorts）
                if duration > 0 and duration <= 60:
                    continue
                if '#shorts' in title.lower() or '#short' in title.lower():
                    continue
                
                # 公開日を取得
                timestamp = d.get('timestamp') or d.get('release_timestamp')
                if timestamp:
                    pub_date = datetime.datetime.fromtimestamp(timestamp)
                    pub_str = pub_date.strftime('%Y年%m月%d日')
                else:
                    pub_str = '最近'
                
                # 動画時間を整形
                if duration > 0:
                    minutes = int(duration // 60)
                    seconds = int(duration % 60)
                    duration_str = f"{minutes}:{seconds:02d}"
                else:
                    duration_str = "不明"
                
                videos.append({
                    'title': title,
                    'url': url,
                    'published': pub_str,
                    'duration': duration_str,
                    'channel': channel_name,
                    'view_count': d.get('view_count', 0)
                })
                
                if len(videos) >= max_results:
                    break
                    
            except json.JSONDecodeError:
                continue
        
        return videos
    except Exception as e:
        print(f"YouTube取得エラー ({channel_name}): {e}")
        return []


def collect_all_info() -> dict:
    """全情報を収集してまとめる"""
    print("情報収集を開始します...")
    today = datetime.datetime.now()
    today_str = today.strftime('%Y年%m月%d日')
    
    result = {
        "date": today_str,
        "date_iso": today.strftime('%Y-%m-%d'),
        "twice_news": [],
        "ai_news": [],
        "sns_trends": [],
        "world_news": [],
        "buzz_analysis": {},
        "youtube_updates": []
    }
    
    # 0. TWICE最新情報（リアルタイム）
    print("\n[1/5] TWICE情報を収集中...")
    result["twice_news"] = get_twice_news(5)
    time.sleep(5)
    
    # 1. AI関連最新情報（リアルタイム）
    print("\n[2/5] AI情報を収集中...")
    result["ai_news"] = get_ai_news(5)
    time.sleep(5)
    
    # 2. SNSトレンド（リアルタイム）
    print("\n[3/5] SNSトレンドを収集中...")
    result["sns_trends"] = get_sns_trends(5)
    time.sleep(5)
    
    # 3. 世界の大きなニュース（リアルタイム）
    print("\n[4/5] 世界ニュースを収集中...")
    result["world_news"] = get_world_news(5)
    time.sleep(5)
    
    # 4. バズ投稿分析（リアルタイム検索 + AI分析）
    print("\n[5/5] バズ投稿を分析中...")
    result["buzz_analysis"] = get_buzz_posts_analysis()
    time.sleep(5)
    
    # 5. YouTube更新情報（yt-dlp使用）
    print("\n[6/6] YouTube更新情報を収集中...")
    for channel in YOUTUBE_CHANNELS:
        print(f"  - {channel['name']} を取得中...")
        videos = get_youtube_latest_videos(
            channel["url"],
            channel["name"],
            max_results=3
        )
        result["youtube_updates"].append({
            "channel_name": channel["name"],
            "handle": channel["handle"],
            "channel_url": f"https://www.youtube.com/{channel['handle']}",
            "videos": videos
        })
        time.sleep(5)
    
    print("\n情報収集完了！")
    return result


if __name__ == "__main__":
    # dateutil をインストール
    try:
        from dateutil import parser as dateparser
    except ImportError:
        import subprocess
        subprocess.run(['sudo', 'pip3', 'install', 'python-dateutil', '-q'])
        from dateutil import parser as dateparser
    
    data = collect_all_info()
    
    # 結果をJSONファイルに保存
    output_path = f"/home/ubuntu/daily_news/data_{data['date_iso']}.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\nデータを保存しました: {output_path}")
    print(f"\n=== 収集データ概要 ===")
    print(f"日付: {data['date']}")
    print(f"AI情報: {len(data['ai_news'])}件")
    print(f"SNSトレンド: {len(data['sns_trends'])}件")
    print(f"世界ニュース: {len(data['world_news'])}件")
    print(f"バズ分析 X: {len(data['buzz_analysis'].get('x_buzz', []))}件")
    print(f"バズ分析 Threads: {len(data['buzz_analysis'].get('threads_buzz', []))}件")
    print(f"YouTube更新: {len(data['youtube_updates'])}チャンネル")
    for ch in data['youtube_updates']:
        print(f"  - {ch['channel_name']}: {len(ch['videos'])}件")
