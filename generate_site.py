#!/usr/bin/env python3.11
"""
毎日の新聞サイト（HTML）自動生成スクリプト
収集したJSONデータから美しいHTMLニュースサイトを生成する
"""

import json
import os
import datetime
from pathlib import Path


def generate_html(data: dict) -> str:
    """JSONデータからHTMLを生成する"""
    
    date_str = data.get('date', '今日')
    twice_news = data.get('twice_news', [])
    ai_news = data.get('ai_news', [])
    sns_trends = data.get('sns_trends', [])
    world_news = data.get('world_news', [])
    buzz_analysis = data.get('buzz_analysis', {})
    youtube_updates = data.get('youtube_updates', [])
    
    x_buzz = buzz_analysis.get('x_buzz', [])
    threads_buzz = buzz_analysis.get('threads_buzz', [])
    note_tips = buzz_analysis.get('note_tips', [])
    
    def render_news_items(items: list, color: str = '#667eea') -> str:
        if not items:
            return '<p class="no-data">情報を取得中...</p>'
        
        html = ''
        for i, item in enumerate(items, 1):
            title = item.get('title', '').replace('<', '&lt;').replace('>', '&gt;')
            summary = item.get('summary', '').replace('<', '&lt;').replace('>', '&gt;')
            source = item.get('source', '').replace('<', '&lt;').replace('>', '&gt;')
            url = item.get('url', '')
            date = item.get('date', '').replace('<', '&lt;').replace('>', '&gt;')
            
            title_html = f'<a href="{url}" target="_blank" rel="noopener">{title}</a>' if url else title
            
            html += f'''
            <div class="news-item">
                <div class="news-number">{i}</div>
                <div class="news-content">
                    <h4 class="news-title">{title_html}</h4>
                    <p class="news-summary">{summary}</p>
                    <div class="news-meta">
                        <span class="news-source">📰 {source}</span>
                        {f'<span class="news-date">📅 {date}</span>' if date else ''}
                    </div>
                </div>
            </div>'''
        
        return html
    
    def render_buzz_items(items: list, platform: str) -> str:
        if not items:
            return '<p class="no-data">分析データを取得中...</p>'
        
        html = ''
        emoji = '𝕏' if platform == 'X' else '🧵'
        
        for i, item in enumerate(items, 1):
            theme = item.get('theme', '').replace('<', '&lt;').replace('>', '&gt;')
            pattern = item.get('pattern', '').replace('<', '&lt;').replace('>', '&gt;')
            hook = item.get('example_hook', '').replace('<', '&lt;').replace('>', '&gt;')
            why = item.get('why_buzz', '').replace('<', '&lt;').replace('>', '&gt;')
            note_app = item.get('note_application', '').replace('<', '&lt;').replace('>', '&gt;')
            
            html += f'''
            <div class="buzz-item">
                <div class="buzz-header">
                    <span class="buzz-platform">{emoji}</span>
                    <span class="buzz-theme">{theme}</span>
                </div>
                <div class="buzz-details">
                    <div class="buzz-detail">
                        <span class="buzz-label">📐 構成パターン</span>
                        <span class="buzz-value">{pattern}</span>
                    </div>
                    <div class="buzz-detail buzz-hook">
                        <span class="buzz-label">🎣 フック例</span>
                        <span class="buzz-value hook-text">「{hook}」</span>
                    </div>
                    <div class="buzz-detail">
                        <span class="buzz-label">🔥 バズった理由</span>
                        <span class="buzz-value">{why}</span>
                    </div>
                    <div class="buzz-detail buzz-note">
                        <span class="buzz-label">📝 noteへの応用</span>
                        <span class="buzz-value">{note_app}</span>
                    </div>
                </div>
            </div>'''
        
        return html
    
    def render_youtube_section(channels: list) -> str:
        if not channels:
            return '<p class="no-data">YouTube情報を取得中...</p>'
        
        html = ''
        for channel in channels:
            channel_name = channel.get('channel_name', '').replace('<', '&lt;').replace('>', '&gt;')
            handle = channel.get('handle', '')
            channel_url = channel.get('channel_url', f'https://www.youtube.com/{handle}')
            videos = channel.get('videos', [])
            
            html += f'''
            <div class="yt-channel">
                <div class="yt-channel-header">
                    <span class="yt-icon">▶</span>
                    <a href="{channel_url}" target="_blank" rel="noopener" class="yt-channel-name">{channel_name}</a>
                    <span class="yt-handle">{handle}</span>
                </div>'''
            
            if videos:
                for video in videos:
                    v_title = video.get('title', '').replace('<', '&lt;').replace('>', '&gt;')
                    v_url = video.get('url', '')
                    v_pub = video.get('published', '')
                    v_dur = video.get('duration', '')
                    v_views = video.get('view_count', 0)
                    
                    views_str = ''
                    if v_views and v_views > 0:
                        if v_views >= 10000:
                            views_str = f'{v_views // 10000}万回視聴'
                        else:
                            views_str = f'{v_views:,}回視聴'
                    
                    html += f'''
                <div class="yt-video">
                    <a href="{v_url}" target="_blank" rel="noopener" class="yt-video-title">{v_title}</a>
                    <div class="yt-video-meta">
                        {f'<span>⏱ {v_dur}</span>' if v_dur and v_dur != '不明' else ''}
                        {f'<span>👁 {views_str}</span>' if views_str else ''}
                        {f'<span>📅 {v_pub}</span>' if v_pub else ''}
                    </div>
                </div>'''
            else:
                html += '<p class="no-data">最近の更新なし</p>'
            
            html += '</div>'
        
        return html
    
    def render_note_tips(tips: list) -> str:
        if not tips:
            return '<p class="no-data">アドバイスを取得中...</p>'
        
        html = '<ul class="note-tips-list">'
        for tip in tips:
            tip_text = tip.replace('<', '&lt;').replace('>', '&gt;')
            html += f'<li>💡 {tip_text}</li>'
        html += '</ul>'
        return html
    
    # HTMLテンプレート
    html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>📰 デイリーニュース - {date_str}</title>
    <style>
        :root {{
            --primary: #667eea;
            --secondary: #764ba2;
            --twice-color: #ff6b9d;
            --ai-color: #4ecdc4;
            --sns-color: #45b7d1;
            --world-color: #96ceb4;
            --buzz-color: #ffeaa7;
            --yt-color: #ff0000;
            --bg: #0f0f1a;
            --card-bg: #1a1a2e;
            --card-border: #2d2d4e;
            --text: #e0e0f0;
            --text-muted: #9090b0;
            --text-light: #ffffff;
        }}
        
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: 'Hiragino Sans', 'Noto Sans JP', sans-serif;
            background: var(--bg);
            color: var(--text);
            min-height: 100vh;
        }}
        
        /* ヘッダー */
        .header {{
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            padding: 30px 20px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }}
        
        .header::before {{
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.05) 0%, transparent 70%);
            animation: pulse 4s ease-in-out infinite;
        }}
        
        @keyframes pulse {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.1); }}
        }}
        
        .header-title {{
            font-size: 2rem;
            font-weight: 900;
            color: white;
            text-shadow: 0 2px 10px rgba(0,0,0,0.3);
            position: relative;
            z-index: 1;
        }}
        
        .header-date {{
            font-size: 1rem;
            color: rgba(255,255,255,0.85);
            margin-top: 8px;
            position: relative;
            z-index: 1;
        }}
        
        .header-subtitle {{
            font-size: 0.85rem;
            color: rgba(255,255,255,0.7);
            margin-top: 5px;
            position: relative;
            z-index: 1;
        }}
        
        /* ナビゲーション */
        .nav {{
            background: var(--card-bg);
            border-bottom: 1px solid var(--card-border);
            padding: 12px 20px;
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            justify-content: center;
            position: sticky;
            top: 0;
            z-index: 100;
        }}
        
        .nav a {{
            color: var(--text-muted);
            text-decoration: none;
            font-size: 0.8rem;
            padding: 6px 12px;
            border-radius: 20px;
            border: 1px solid var(--card-border);
            transition: all 0.2s;
        }}
        
        .nav a:hover {{
            color: white;
            border-color: var(--primary);
            background: rgba(102, 126, 234, 0.2);
        }}
        
        /* メインコンテンツ */
        .container {{
            max-width: 900px;
            margin: 0 auto;
            padding: 20px 15px;
        }}
        
        /* セクション */
        .section {{
            margin-bottom: 30px;
            background: var(--card-bg);
            border-radius: 16px;
            border: 1px solid var(--card-border);
            overflow: hidden;
        }}
        
        .section-header {{
            padding: 18px 22px;
            display: flex;
            align-items: center;
            gap: 12px;
            border-bottom: 1px solid var(--card-border);
        }}
        
        .section-icon {{
            font-size: 1.5rem;
        }}
        
        .section-title {{
            font-size: 1.15rem;
            font-weight: 700;
            color: var(--text-light);
        }}
        
        .section-count {{
            margin-left: auto;
            font-size: 0.75rem;
            color: var(--text-muted);
            background: rgba(255,255,255,0.05);
            padding: 3px 8px;
            border-radius: 10px;
        }}
        
        .section-body {{
            padding: 16px 22px;
        }}
        
        /* セクション別カラー */
        .section-twice .section-header {{ background: linear-gradient(135deg, rgba(255,107,157,0.15), rgba(255,107,157,0.05)); border-left: 4px solid var(--twice-color); }}
        .section-ai .section-header {{ background: linear-gradient(135deg, rgba(78,205,196,0.15), rgba(78,205,196,0.05)); border-left: 4px solid var(--ai-color); }}
        .section-sns .section-header {{ background: linear-gradient(135deg, rgba(69,183,209,0.15), rgba(69,183,209,0.05)); border-left: 4px solid var(--sns-color); }}
        .section-world .section-header {{ background: linear-gradient(135deg, rgba(150,206,180,0.15), rgba(150,206,180,0.05)); border-left: 4px solid var(--world-color); }}
        .section-buzz .section-header {{ background: linear-gradient(135deg, rgba(255,234,167,0.15), rgba(255,234,167,0.05)); border-left: 4px solid #f9ca24; }}
        .section-yt .section-header {{ background: linear-gradient(135deg, rgba(255,0,0,0.15), rgba(255,0,0,0.05)); border-left: 4px solid var(--yt-color); }}
        
        /* ニュースアイテム */
        .news-item {{
            display: flex;
            gap: 14px;
            padding: 14px 0;
            border-bottom: 1px solid rgba(255,255,255,0.05);
        }}
        
        .news-item:last-child {{ border-bottom: none; }}
        
        .news-number {{
            width: 28px;
            height: 28px;
            border-radius: 50%;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.75rem;
            font-weight: 700;
            color: white;
            flex-shrink: 0;
            margin-top: 2px;
        }}
        
        .news-content {{ flex: 1; }}
        
        .news-title {{
            font-size: 0.95rem;
            font-weight: 600;
            color: var(--text-light);
            line-height: 1.4;
            margin-bottom: 6px;
        }}
        
        .news-title a {{
            color: inherit;
            text-decoration: none;
        }}
        
        .news-title a:hover {{
            color: var(--primary);
            text-decoration: underline;
        }}
        
        .news-summary {{
            font-size: 0.85rem;
            color: var(--text-muted);
            line-height: 1.6;
            margin-bottom: 6px;
        }}
        
        .news-meta {{
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
        }}
        
        .news-source, .news-date {{
            font-size: 0.75rem;
            color: rgba(144,144,176,0.7);
        }}
        
        /* バズ分析 */
        .buzz-tabs {{
            display: flex;
            gap: 8px;
            margin-bottom: 16px;
        }}
        
        .buzz-tab {{
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            cursor: pointer;
            border: none;
            transition: all 0.2s;
        }}
        
        .buzz-tab-x {{
            background: rgba(255,255,255,0.1);
            color: var(--text);
        }}
        
        .buzz-tab-x.active {{
            background: #1da1f2;
            color: white;
        }}
        
        .buzz-tab-threads {{
            background: rgba(255,255,255,0.1);
            color: var(--text);
        }}
        
        .buzz-tab-threads.active {{
            background: linear-gradient(135deg, #833ab4, #fd1d1d, #fcb045);
            color: white;
        }}
        
        .buzz-panel {{ display: none; }}
        .buzz-panel.active {{ display: block; }}
        
        .buzz-item {{
            background: rgba(255,255,255,0.03);
            border-radius: 12px;
            padding: 14px;
            margin-bottom: 12px;
            border: 1px solid rgba(255,255,255,0.06);
        }}
        
        .buzz-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }}
        
        .buzz-platform {{
            font-size: 1.1rem;
            font-weight: 700;
        }}
        
        .buzz-theme {{
            font-size: 0.95rem;
            font-weight: 700;
            color: #f9ca24;
        }}
        
        .buzz-details {{ display: flex; flex-direction: column; gap: 7px; }}
        
        .buzz-detail {{
            display: flex;
            gap: 8px;
            font-size: 0.82rem;
            line-height: 1.5;
        }}
        
        .buzz-label {{
            color: var(--text-muted);
            flex-shrink: 0;
            min-width: 120px;
        }}
        
        .buzz-value {{ color: var(--text); }}
        
        .hook-text {{
            color: #74b9ff;
            font-style: italic;
        }}
        
        .buzz-note .buzz-value {{
            color: #55efc4;
        }}
        
        /* note tips */
        .note-tips-list {{
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }}
        
        .note-tips-list li {{
            background: rgba(255,255,255,0.03);
            border-radius: 10px;
            padding: 12px 16px;
            font-size: 0.88rem;
            line-height: 1.6;
            border-left: 3px solid #f9ca24;
            color: var(--text);
        }}
        
        /* YouTube */
        .yt-channel {{
            margin-bottom: 20px;
            background: rgba(255,0,0,0.05);
            border-radius: 12px;
            padding: 14px;
            border: 1px solid rgba(255,0,0,0.15);
        }}
        
        .yt-channel:last-child {{ margin-bottom: 0; }}
        
        .yt-channel-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 12px;
            padding-bottom: 10px;
            border-bottom: 1px solid rgba(255,255,255,0.06);
        }}
        
        .yt-icon {{
            background: #ff0000;
            color: white;
            width: 30px;
            height: 22px;
            border-radius: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.7rem;
            font-weight: 700;
            flex-shrink: 0;
        }}
        
        .yt-channel-name {{
            font-size: 0.95rem;
            font-weight: 700;
            color: var(--text-light);
            text-decoration: none;
        }}
        
        .yt-channel-name:hover {{ color: #ff6b6b; }}
        
        .yt-handle {{
            font-size: 0.75rem;
            color: var(--text-muted);
            margin-left: auto;
        }}
        
        .yt-video {{
            padding: 10px 0;
            border-bottom: 1px solid rgba(255,255,255,0.04);
        }}
        
        .yt-video:last-child {{ border-bottom: none; padding-bottom: 0; }}
        
        .yt-video-title {{
            display: block;
            font-size: 0.88rem;
            font-weight: 600;
            color: #74b9ff;
            text-decoration: none;
            line-height: 1.4;
            margin-bottom: 5px;
        }}
        
        .yt-video-title:hover {{ color: #a29bfe; text-decoration: underline; }}
        
        .yt-video-meta {{
            display: flex;
            gap: 12px;
            font-size: 0.75rem;
            color: var(--text-muted);
        }}
        
        /* フッター */
        .footer {{
            text-align: center;
            padding: 30px 20px;
            color: var(--text-muted);
            font-size: 0.8rem;
            border-top: 1px solid var(--card-border);
            margin-top: 20px;
        }}
        
        .no-data {{
            color: var(--text-muted);
            font-size: 0.85rem;
            text-align: center;
            padding: 20px;
        }}
        
        /* レスポンシブ */
        @media (max-width: 600px) {{
            .header-title {{ font-size: 1.5rem; }}
            .nav {{ gap: 5px; }}
            .nav a {{ font-size: 0.72rem; padding: 5px 9px; }}
            .section-body {{ padding: 12px 15px; }}
            .buzz-label {{ min-width: 90px; }}
        }}
    </style>
</head>
<body>

<div class="header">
    <div class="header-title">📰 デイリーニュース</div>
    <div class="header-date">{date_str}</div>
    <div class="header-subtitle">SNSを見なくても情報キャッチアップ ✨</div>
</div>

<nav class="nav">
    <a href="#twice">🎵 TWICE</a>
    <a href="#ai">🤖 AI</a>
    <a href="#sns">📱 SNSトレンド</a>
    <a href="#world">🌍 世界ニュース</a>
    <a href="#buzz">🔥 バズ分析</a>
    <a href="#youtube">▶ YouTube</a>
</nav>

<div class="container">

    <!-- TWICE セクション -->
    <div class="section section-twice" id="twice">
        <div class="section-header">
            <span class="section-icon">🎵</span>
            <span class="section-title">TWICE 最新情報</span>
            <span class="section-count">{len(twice_news)}件</span>
        </div>
        <div class="section-body">
            {render_news_items(twice_news, '#ff6b9d')}
        </div>
    </div>

    <!-- AI セクション -->
    <div class="section section-ai" id="ai">
        <div class="section-header">
            <span class="section-icon">🤖</span>
            <span class="section-title">AI 最新情報</span>
            <span class="section-count">{len(ai_news)}件</span>
        </div>
        <div class="section-body">
            {render_news_items(ai_news, '#4ecdc4')}
        </div>
    </div>

    <!-- SNSトレンド セクション -->
    <div class="section section-sns" id="sns">
        <div class="section-header">
            <span class="section-icon">📱</span>
            <span class="section-title">SNS トレンド</span>
            <span class="section-count">{len(sns_trends)}件</span>
        </div>
        <div class="section-body">
            {render_news_items(sns_trends, '#45b7d1')}
        </div>
    </div>

    <!-- 世界ニュース セクション -->
    <div class="section section-world" id="world">
        <div class="section-header">
            <span class="section-icon">🌍</span>
            <span class="section-title">世界の大きなニュース</span>
            <span class="section-count">{len(world_news)}件</span>
        </div>
        <div class="section-body">
            {render_news_items(world_news, '#96ceb4')}
        </div>
    </div>

    <!-- バズ投稿分析 セクション -->
    <div class="section section-buzz" id="buzz">
        <div class="section-header">
            <span class="section-icon">🔥</span>
            <span class="section-title">バズ投稿分析（note副業向け）</span>
        </div>
        <div class="section-body">
            <div class="buzz-tabs">
                <button class="buzz-tab buzz-tab-x active" onclick="showBuzzTab('x')">𝕏 X（Twitter）</button>
                <button class="buzz-tab buzz-tab-threads" onclick="showBuzzTab('threads')">🧵 Threads</button>
                <button class="buzz-tab" style="background:rgba(255,255,255,0.1);color:var(--text);" onclick="showBuzzTab('tips')">📝 noteのコツ</button>
            </div>
            
            <div id="buzz-x" class="buzz-panel active">
                {render_buzz_items(x_buzz, 'X')}
            </div>
            
            <div id="buzz-threads" class="buzz-panel">
                {render_buzz_items(threads_buzz, 'Threads')}
            </div>
            
            <div id="buzz-tips" class="buzz-panel">
                {render_note_tips(note_tips)}
            </div>
        </div>
    </div>

    <!-- YouTube セクション -->
    <div class="section section-yt" id="youtube">
        <div class="section-header">
            <span class="section-icon">▶</span>
            <span class="section-title">YouTube 最新動画</span>
            <span class="section-count">AI発信者 3チャンネル</span>
        </div>
        <div class="section-body">
            {render_youtube_section(youtube_updates)}
        </div>
    </div>

</div>

<div class="footer">
    <p>自動生成 | {date_str} | SNSを見なくても情報キャッチアップ 📰</p>
</div>

<script>
function showBuzzTab(tab) {{
    // パネルを全て非表示
    document.querySelectorAll('.buzz-panel').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.buzz-tab').forEach(t => t.classList.remove('active'));
    
    // 選択したパネルを表示
    document.getElementById('buzz-' + tab).classList.add('active');
    
    // ボタンをアクティブに
    const buttons = document.querySelectorAll('.buzz-tab');
    const tabMap = {{'x': 0, 'threads': 1, 'tips': 2}};
    buttons[tabMap[tab]].classList.add('active');
}}

// スムーズスクロール
document.querySelectorAll('a[href^="#"]').forEach(anchor => {{
    anchor.addEventListener('click', function(e) {{
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {{
            target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
        }}
    }});
}});
</script>

</body>
</html>'''
    
    return html


def generate_site_from_json(json_path: str, output_dir: str = '/home/ubuntu/daily_news/sites') -> str:
    """JSONファイルからHTMLサイトを生成する"""
    
    # 出力ディレクトリを作成
    os.makedirs(output_dir, exist_ok=True)
    
    # JSONを読み込む
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # HTMLを生成
    html = generate_html(data)
    
    # ファイルに保存
    date_iso = data.get('date_iso', datetime.datetime.now().strftime('%Y-%m-%d'))
    output_path = os.path.join(output_dir, f'news_{date_iso}.html')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"HTMLサイトを生成しました: {output_path}")
    return output_path


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        json_path = sys.argv[1]
    else:
        # 最新のJSONファイルを使用
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        json_path = f'/home/ubuntu/daily_news/data_{today}.json'
    
    if not os.path.exists(json_path):
        print(f"JSONファイルが見つかりません: {json_path}")
        sys.exit(1)
    
    output_path = generate_site_from_json(json_path)
    print(f"生成完了: {output_path}")
