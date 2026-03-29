#!/usr/bin/env python3.11
"""
毎日の情報収集スクリプト
- TWICE最新情報 (5件)
- AI関連最新情報 (5件)
- SNSトレンド (5件)
- 世界の大きなニュース (5件)
- X/Threadsバズ投稿分析
- YouTube更新情報 (3チャンネル)
"""

import os
import json
import time
import datetime
import subprocess
import requests
import feedparser
from openai import OpenAI

# ===== 設定 =====
YOUTUBE_CHANNELS = [
    {"name": "にゃんたのAIチャンネル", "handle": "@aivtuber2866", "url": "https://www.youtube.com/@aivtuber2866/videos"},
    {"name": "Shin Coding Tutorial", "handle": "@programming_tutorial_youtube", "url": "https://www.youtube.com/@programming_tutorial_youtube/videos"},
    {"name": "#usutaku_channel", "handle": "@usutaku", "url": "https://www.youtube.com/@usutaku/videos"},
]

# OpenAI クライアント（検索・情報収集に使用）
client = OpenAI()


def get_youtube_latest_videos_ytdlp(channel_url: str, channel_name: str, max_results: int = 3) -> list:
    """yt-dlpを使って最新動画を取得（ショート動画除外）"""
    try:
        result = subprocess.run(
            ['yt-dlp', '--flat-playlist', '--dump-json', '--playlist-items', f'1-{max_results * 3}', channel_url],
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


def get_youtube_latest_videos_rss(channel_id: str, channel_name: str, handle: str, max_results: int = 3) -> list:
    """YouTube RSS feedから最新動画を取得（フォールバック用）"""
    rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; Feedfetcher-Google; +http://www.google.com/feedfetcher.html)'
        }
        response = requests.get(rss_url, headers=headers, timeout=15)
        if response.status_code != 200:
            return []
        
        feed = feedparser.parse(response.content)
        videos = []
        
        for entry in feed.entries[:max_results * 2]:
            title = entry.get('title', '')
            link = entry.get('link', '')
            published = entry.get('published', '')
            
            if '#shorts' in title.lower() or '#short' in title.lower():
                continue
            
            try:
                pub_date = datetime.datetime.strptime(published, '%Y-%m-%dT%H:%M:%S%z')
                pub_str = pub_date.strftime('%Y年%m月%d日')
            except:
                pub_str = published[:10] if published else '最近'
            
            videos.append({
                'title': title,
                'url': link,
                'published': pub_str,
                'duration': '不明',
                'channel': channel_name,
                'view_count': 0
            })
            
            if len(videos) >= max_results:
                break
        
        return videos
    except Exception as e:
        print(f"RSS取得エラー ({channel_name}): {e}")
        return []


def search_with_ai(query: str, category: str, count: int = 5) -> list:
    """OpenAI APIを使って情報を検索・収集する"""
    today = datetime.datetime.now().strftime('%Y年%m月%d日')
    
    prompt = f"""今日は{today}です。
以下のカテゴリについて、最新の情報を{count}件提供してください。

カテゴリ: {category}
検索クエリ: {query}

各情報について以下の形式でJSONとして返してください：
{{
  "items": [
    {{
      "title": "タイトル（日本語）",
      "summary": "概要（2-3文、日本語）",
      "source": "情報源・メディア名",
      "url": "関連URL（あれば、なければ空文字）",
      "date": "日付（わかれば、例: 2026年3月28日）"
    }}
  ]
}}

重要：
- 必ず最新・最近の情報を提供してください（2025年〜2026年の情報を優先）
- 日本語で回答してください
- URLは実際に存在するものを記載してください（不明な場合は空文字）
- JSONのみを返してください（コードブロックなし）"""

    try:
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": "あなたは最新情報を収集・整理するアシスタントです。正確で最新の情報を提供してください。JSONのみを返してください。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        
        content = response.choices[0].message.content.strip()
        # JSONブロックを抽出
        if '```json' in content:
            content = content.split('```json')[1].split('```')[0].strip()
        elif '```' in content:
            content = content.split('```')[1].split('```')[0].strip()
        
        data = json.loads(content)
        return data.get('items', [])
    except Exception as e:
        print(f"AI検索エラー ({category}): {e}")
        return []


def get_buzz_posts_analysis() -> dict:
    """X/Threadsのバズ投稿分析（note副業向け）"""
    today = datetime.datetime.now().strftime('%Y年%m月%d日')
    
    prompt = f"""今日は{today}です。
note副業を行いたいユーザーのために、XとThreadsで最近バズっている投稿のパターンを分析してください。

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
note副業に活かせる具体的なアドバイスを提供してください。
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
        print(f"バズ投稿分析エラー: {e}")
        return {"x_buzz": [], "threads_buzz": [], "note_tips": []}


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
    
    # 1. TWICE最新情報
    print("TWICE情報を収集中...")
    result["twice_news"] = search_with_ai(
        "TWICE K-POP 最新情報 活動 リリース 2025 2026",
        "TWICE（K-POPグループ）の最新情報・活動情報・リリース情報・ツアー情報",
        5
    )
    time.sleep(1)
    
    # 2. AI関連最新情報
    print("AI情報を収集中...")
    result["ai_news"] = search_with_ai(
        "AI 人工知能 最新ニュース ChatGPT Claude Gemini 生成AI 2026",
        "AI・生成AI・LLMの最新ニュース・リリース情報・重要な発表",
        5
    )
    time.sleep(1)
    
    # 3. SNSトレンド
    print("SNSトレンドを収集中...")
    result["sns_trends"] = search_with_ai(
        "SNS Twitter X Instagram TikTok トレンド バズ 流行 2026",
        "SNS（X/Twitter、Instagram、TikTok等）で現在流行・バズっているトレンド・話題",
        5
    )
    time.sleep(1)
    
    # 4. 世界の大きなニュース
    print("世界ニュースを収集中...")
    result["world_news"] = search_with_ai(
        "世界 国際ニュース 重要 政治 経済 社会 2026",
        "世界の重要な最新ニュース（政治・経済・社会・科学・環境）",
        5
    )
    time.sleep(1)
    
    # 5. バズ投稿分析
    print("バズ投稿を分析中...")
    result["buzz_analysis"] = get_buzz_posts_analysis()
    time.sleep(1)
    
    # 6. YouTube更新情報（yt-dlp使用）
    print("YouTube更新情報を収集中...")
    for channel in YOUTUBE_CHANNELS:
        print(f"  - {channel['name']} を取得中...")
        videos = get_youtube_latest_videos_ytdlp(
            channel["url"],
            channel["name"],
            max_results=3
        )
        if videos:
            result["youtube_updates"].append({
                "channel_name": channel["name"],
                "handle": channel["handle"],
                "channel_url": f"https://www.youtube.com/{channel['handle']}",
                "videos": videos
            })
        else:
            print(f"    -> 取得失敗、空リストを設定")
            result["youtube_updates"].append({
                "channel_name": channel["name"],
                "handle": channel["handle"],
                "channel_url": f"https://www.youtube.com/{channel['handle']}",
                "videos": []
            })
    
    print("情報収集完了！")
    return result


if __name__ == "__main__":
    data = collect_all_info()
    
    # 結果をJSONファイルに保存
    output_path = f"/home/ubuntu/daily_news/data_{data['date_iso']}.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\nデータを保存しました: {output_path}")
    
    # サマリー表示
    print(f"\n=== 収集データ概要 ===")
    print(f"日付: {data['date']}")
    print(f"TWICE情報: {len(data['twice_news'])}件")
    print(f"AI情報: {len(data['ai_news'])}件")
    print(f"SNSトレンド: {len(data['sns_trends'])}件")
    print(f"世界ニュース: {len(data['world_news'])}件")
    print(f"バズ分析 X: {len(data['buzz_analysis'].get('x_buzz', []))}件")
    print(f"バズ分析 Threads: {len(data['buzz_analysis'].get('threads_buzz', []))}件")
    print(f"YouTube更新: {len(data['youtube_updates'])}チャンネル")
    for ch in data['youtube_updates']:
        print(f"  - {ch['channel_name']}: {len(ch['videos'])}件")
