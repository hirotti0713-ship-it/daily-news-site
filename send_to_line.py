#!/usr/bin/env python3.11
"""
LINEへのサイトURL送信スクリプト
manus-upload-fileでHTMLをS3にアップロードし、URLをLINEで送信する
"""

import os
import sys
import json
import subprocess
import datetime


def upload_html_to_cdn(html_path: str) -> str:
    """HTMLファイルをCDNにアップロードしてURLを返す"""
    try:
        result = subprocess.run(
            ['manus-upload-file', html_path],
            capture_output=True, text=True, timeout=120
        )
        
        if result.returncode != 0:
            print(f"アップロードエラー: {result.stderr}")
            return None
        
        # URLを抽出
        for line in result.stdout.split('\n'):
            if 'CDN URL:' in line:
                url = line.split('CDN URL:')[1].strip()
                return url
        
        print(f"URLが見つかりません: {result.stdout}")
        return None
    except Exception as e:
        print(f"アップロード例外: {e}")
        return None


def send_line_flex_message(site_url: str, data: dict) -> bool:
    """LINEにFlexメッセージを送信する"""
    date_str = data.get('date', '今日')
    
    # 各セクションのサマリーを作成
    twice_count = len(data.get('twice_news', []))
    ai_count = len(data.get('ai_news', []))
    sns_count = len(data.get('sns_trends', []))
    world_count = len(data.get('world_news', []))
    
    # YouTube更新チャンネル数
    yt_updates = data.get('youtube_updates', [])
    yt_new_videos = sum(len(ch.get('videos', [])) for ch in yt_updates)
    
    # Flex Messageを構築
    flex_message = {
        "type": "flex",
        "altText": f"📰 デイリーニュース {date_str}",
        "contents": {
            "type": "bubble",
            "size": "mega",
            "header": {
                "type": "box",
                "layout": "vertical",
                "contents": [
                    {
                        "type": "text",
                        "text": "📰 デイリーニュース",
                        "weight": "bold",
                        "size": "xl",
                        "color": "#FFFFFF"
                    },
                    {
                        "type": "text",
                        "text": date_str,
                        "size": "sm",
                        "color": "#DDDDFF"
                    }
                ],
                "backgroundColor": "#667EEA",
                "paddingAll": "20px"
            },
            "body": {
                "type": "box",
                "layout": "vertical",
                "contents": [
                    {
                        "type": "text",
                        "text": "SNSを見なくても情報キャッチアップ ✨",
                        "size": "sm",
                        "color": "#666666",
                        "margin": "none"
                    },
                    {
                        "type": "separator",
                        "margin": "md"
                    },
                    {
                        "type": "box",
                        "layout": "vertical",
                        "margin": "md",
                        "spacing": "sm",
                        "contents": [
                            {
                                "type": "box",
                                "layout": "horizontal",
                                "contents": [
                                    {"type": "text", "text": "🎵 TWICE情報", "size": "sm", "color": "#FF6B9D", "weight": "bold", "flex": 3},
                                    {"type": "text", "text": f"{twice_count}件", "size": "sm", "color": "#666666", "align": "end", "flex": 1}
                                ]
                            },
                            {
                                "type": "box",
                                "layout": "horizontal",
                                "contents": [
                                    {"type": "text", "text": "🤖 AI最新情報", "size": "sm", "color": "#4ECDC4", "weight": "bold", "flex": 3},
                                    {"type": "text", "text": f"{ai_count}件", "size": "sm", "color": "#666666", "align": "end", "flex": 1}
                                ]
                            },
                            {
                                "type": "box",
                                "layout": "horizontal",
                                "contents": [
                                    {"type": "text", "text": "📱 SNSトレンド", "size": "sm", "color": "#45B7D1", "weight": "bold", "flex": 3},
                                    {"type": "text", "text": f"{sns_count}件", "size": "sm", "color": "#666666", "align": "end", "flex": 1}
                                ]
                            },
                            {
                                "type": "box",
                                "layout": "horizontal",
                                "contents": [
                                    {"type": "text", "text": "🌍 世界ニュース", "size": "sm", "color": "#96CEB4", "weight": "bold", "flex": 3},
                                    {"type": "text", "text": f"{world_count}件", "size": "sm", "color": "#666666", "align": "end", "flex": 1}
                                ]
                            },
                            {
                                "type": "box",
                                "layout": "horizontal",
                                "contents": [
                                    {"type": "text", "text": "🔥 バズ投稿分析", "size": "sm", "color": "#F9CA24", "weight": "bold", "flex": 3},
                                    {"type": "text", "text": "X/Threads", "size": "sm", "color": "#666666", "align": "end", "flex": 1}
                                ]
                            },
                            {
                                "type": "box",
                                "layout": "horizontal",
                                "contents": [
                                    {"type": "text", "text": "▶ YouTube更新", "size": "sm", "color": "#FF0000", "weight": "bold", "flex": 3},
                                    {"type": "text", "text": f"{yt_new_videos}本", "size": "sm", "color": "#666666", "align": "end", "flex": 1}
                                ]
                            }
                        ]
                    },
                    {
                        "type": "separator",
                        "margin": "md"
                    },
                    {
                        "type": "button",
                        "action": {
                            "type": "uri",
                            "label": "📰 今日のニュースを読む",
                            "uri": site_url
                        },
                        "style": "primary",
                        "color": "#667EEA",
                        "margin": "md",
                        "height": "sm"
                    }
                ]
            },
            "footer": {
                "type": "box",
                "layout": "vertical",
                "contents": [
                    {
                        "type": "text",
                        "text": "毎朝7時に自動配信 🌅",
                        "size": "xs",
                        "color": "#AAAAAA",
                        "align": "center"
                    }
                ]
            }
        }
    }
    
    # JSONファイルに保存してMCPで送信
    json_path = '/tmp/line_flex_message.json'
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(flex_message, f, ensure_ascii=False)
    
    # manus-mcp-cliでLINEに送信
    try:
        result = subprocess.run(
            ['manus-mcp-cli', 'tool', 'call', 'push_flex_message',
             '--server', 'line',
             '--input', json.dumps({"message": flex_message})],
            capture_output=True, text=True, timeout=60
        )
        
        if result.returncode == 0:
            print(f"LINE送信成功: {result.stdout[:200]}")
            return True
        else:
            print(f"LINE送信エラー: {result.stderr[:200]}")
            return False
    except Exception as e:
        print(f"LINE送信例外: {e}")
        return False


def run_daily_pipeline():
    """毎日の処理パイプラインを実行する"""
    today = datetime.datetime.now()
    today_iso = today.strftime('%Y-%m-%d')
    
    print(f"=== デイリーニュース生成開始: {today.strftime('%Y年%m月%d日')} ===")
    
    # Step 1: 情報収集
    print("\n[Step 1] 情報収集中...")
    result = subprocess.run(
        ['python3.11', '/home/ubuntu/daily_news/collect_info.py'],
        capture_output=True, text=True, timeout=300
    )
    if result.returncode != 0:
        print(f"情報収集エラー: {result.stderr[:500]}")
        return False
    print(result.stdout[-500:] if result.stdout else "完了")
    
    # Step 2: HTMLサイト生成
    print("\n[Step 2] HTMLサイト生成中...")
    json_path = f'/home/ubuntu/daily_news/data_{today_iso}.json'
    result = subprocess.run(
        ['python3.11', '/home/ubuntu/daily_news/generate_site.py', json_path],
        capture_output=True, text=True, timeout=60
    )
    if result.returncode != 0:
        print(f"サイト生成エラー: {result.stderr[:500]}")
        return False
    print(result.stdout)
    
    # Step 3: CDNにアップロード
    print("\n[Step 3] CDNにアップロード中...")
    html_path = f'/home/ubuntu/daily_news/sites/news_{today_iso}.html'
    site_url = upload_html_to_cdn(html_path)
    if not site_url:
        print("アップロード失敗")
        return False
    print(f"サイトURL: {site_url}")
    
    # Step 4: LINEに送信
    print("\n[Step 4] LINEに送信中...")
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    success = send_line_flex_message(site_url, data)
    if success:
        print("LINE送信完了！")
    else:
        print("LINE送信失敗")
        return False
    
    # URLを記録
    url_log_path = '/home/ubuntu/daily_news/url_log.json'
    url_log = {}
    if os.path.exists(url_log_path):
        with open(url_log_path, 'r') as f:
            url_log = json.load(f)
    url_log[today_iso] = site_url
    with open(url_log_path, 'w') as f:
        json.dump(url_log, f, indent=2)
    
    print(f"\n=== 完了！ ===")
    print(f"今日のニュースURL: {site_url}")
    return True


if __name__ == "__main__":
    success = run_daily_pipeline()
    sys.exit(0 if success else 1)
