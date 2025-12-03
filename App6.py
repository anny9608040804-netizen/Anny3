import streamlit as st
import requests
import numpy as np
from PIL import Image
import io
import base64
import datetime

# === 設定頁面 ===
st.set_page_config(
    page_title="霓虹新聞速報產生器",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# === 常數與預設資料 ===
FOOTER_PRESETS = [
    "週末交易怕滑點？快用 OKX Wallet DEX 聚合，最優匯率一鍵換！",
    "OKX Wallet 支援百條公鏈，跨鏈交易一鍵搞定，省時又省力。",
    "Web3 入口首選 OKX Wallet，安全探索 DeFi 與 NFT 世界。",
    "擔心私鑰遺失？OKX MPC 錢包助你輕鬆管理，資產安全更升級。",
    "OKX Earn 提供多元理財方案，讓閒置資產也能穩健增值。",
    "隨時隨地，OKX App 讓你輕鬆掌握市場脈動，交易快人一步。",
    "OKX Web3 錢包，聚合全網流動性，是你衝土狗的最佳利器。",
    "鏈上交互多留心，不明連結千萬別點擊！",
    "行情波動劇烈，合約開單請務必設置止損。",
    "私鑰助記詞不離身，資產安全自己掌握。",
  
  "Gas Fee 波動大，建議避開壅塞時段操作。",
    "DEX 交易雖然自由，但也別忘了預留 Gas 費。",
    "DeFi 挖礦高收益伴隨高風險，無常損失要精算。",
    "跨鏈橋選擇多，盡量選擇官方橋樑最穩妥。",
    "迷因幣波動劇烈，投資前請做好功課 (DYOR)。",
    "牛市不言頂，熊市不言底，定期定額最安心。",
    "週末流動性較差，大額交易請注意滑點衝擊。"
]

TOKEN_MAPPING = {
    'btc': 'btc', 'bitcoin': 'btc', '比特幣': 'btc',
    'eth': 'eth', 'ethereum': 'eth', '以太坊': 'eth',
    'sol': 'sol', 'solana': 'sol',
    'doge': 'doge', 'dogecoin': 'doge',
    'usdt': 'usdt', 'usdc': 'usdc',
    'bnb': 'bnb', 'xrp': 'xrp',
    'trx': 'trx', 'tron': 'trx'
}

# === 全新設計的高質感 SVG 圖標庫 ===
# 這些 SVG 經過設計，帶有漸層和發光效果，更符合霓虹主題。
# **注意：這裡的 SVG 代碼保持不變，因為它們已經包含了豐富的風格和顏色。**
SVG_ICONS = {
  
  'bull': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="bull-grad" x1="0%" y1="100%" x2="100%" y2="0%">
                <stop offset="0%" style="stop-color:#4ade80;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#22c55e;stop-opacity:1" />
            </linearGradient>
            <filter id="bull-glow" x="-50%" y="-50%" 
width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.29 0 0 0 0 0.87 0 0 0 0 0.5 0 0 0 0.5 0" result="glow" />
                <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
       
 </defs>
        <g filter="url(#bull-glow)">
            <path d="M23 6L13.5 15.5L8.5 10.5L1 18" stroke="url(#bull-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M17 6H23V12" stroke="url(#bull-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'bear': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="bear-grad" x1="0%" y1="0%" x2="100%" y2="100%">
   
             <stop offset="0%" style="stop-color:#f87171;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#ef4444;stop-opacity:1" />
            </linearGradient>
            <filter id="bear-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                
<feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.97 0 0 0 0 0.44 0 0 0 0 0.44 0 0 0 0.5 0" result="glow" />
                <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#bear-glow)">
            <path d="M23 18L13.5 8.5L8.5 13.5L1 6" stroke="url(#bear-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      
      <path d="M17 18H23V12" stroke="url(#bear-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'alert': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="alert-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#facc15;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#eab308;stop-opacity:1" />
  
          </linearGradient>
            <filter id="alert-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.98 0 0 0 0 0.8 0 0 0 0 0.08 0 0 0 0.5 0" result="glow" />
             
   <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#alert-glow)">
            <path d="M10.29 3.86L1.82 18C1.64551 18.3024 1.55296 18.6453 1.55199 18.9945C1.55103 19.3437 1.64169 19.6871 1.81497 19.9905C1.98824 20.2939 2.23814 20.5467 2.53994 20.7239C2.84175 20.9012 3.18514 20.9968 3.535 21H20.465C20.8149 20.9968 21.1583 20.9012 21.4601 20.7239C21.7619 20.5467 22.0118 20.2939 22.185 19.9905C22.3583 19.6871 22.449 19.3437 22.448 18.9945C22.447 18.6453 22.3545 18.3024 22.18 18L13.71 3.86C13.5317 3.56613 13.2807 3.32314 12.9812 3.15449C12.6817 2.98585 12.3437 
2.89722 12 2.89722C11.6563 2.89722 11.3183 2.98585 11.0188 3.15449C10.7193 3.32314 10.4683 3.56613 10.29 3.86Z" stroke="url(#alert-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 9V13" stroke="url(#alert-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 17H12.01" stroke="url(#alert-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'lock': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="lock-grad" x1="0%" y1="0%" x2="100%" 
y2="100%">
                <stop offset="0%" style="stop-color:#c084fc;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#a855f7;stop-opacity:1" />
            </linearGradient>
            <filter id="lock-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
             
   <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.75 0 0 0 0 0.52 0 0 0 0 0.99 0 0 0 0.5 0" result="glow" />
                <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#lock-glow)">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke="url(#lock-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  
          <path d="M7 11V7C7 5.67392 7.52678 4.40215 8.46447 3.46447C9.40215 2.52678 10.6739 2 12 2C13.3261 2 14.5979 2.52678 15.5355 3.46447C16.4732 4.40215 17 5.67392 17 7V11" stroke="url(#lock-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 15V17" stroke="url(#lock-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'unlock': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="unlock-grad" x1="0%" 
y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#f472b6;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#ec4899;stop-opacity:1" />
            </linearGradient>
            <filter id="unlock-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
           
     <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.96 0 0 0 0 0.45 0 0 0 0 0.71 0 0 0 0.5 0" result="glow" />
                <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#unlock-glow)">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke="url(#unlock-grad)" stroke-width="2" stroke-linecap="round" 
stroke-linejoin="round"/>
            <path d="M7 11V7C7 5.67392 7.52678 4.40215 8.46447 3.46447C9.40215 2.52678 10.6739 2 12 2C13.3261 2 14.5979 2.52678 15.5355 3.46447C16.4732 4.40215 17 5.67392 17 7V8" stroke="url(#unlock-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 15V17" stroke="url(#unlock-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'tech': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient 
id="tech-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#60a5fa;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#3b82f6;stop-opacity:1" />
            </linearGradient>
            <filter id="tech-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
         
       <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.38 0 0 0 0 0.65 0 0 0 0 0.98 0 0 0 0.5 0" result="glow" />
                <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#tech-glow)">
            <rect x="4" y="4" width="16" height="16" rx="2" stroke="url(#tech-grad)" stroke-width="2" 
stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M9 9H15" stroke="url(#tech-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M9 15H15" stroke="url(#tech-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 12V12.01" stroke="url(#tech-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 4V2" stroke="url(#tech-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M20 12H22" stroke="url(#tech-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
         
   <path d="M12 20V22" stroke="url(#tech-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M4 12H2" stroke="url(#tech-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'swap': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="swap-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#818cf8;stop-opacity:1" />
      
          <stop offset="100%" style="stop-color:#6366f1;stop-opacity:1" />
            </linearGradient>
            <filter id="swap-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.5 0 0 0 0 0.55 0 0 0 0 0.97 0 0 0 0.5 
0" result="glow" />
                <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#swap-glow)">
            <path d="M20 17H4M4 17L8 13M4 17L8 21" stroke="url(#swap-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M4 7H20M20 7L16 3M20 7L16 11" stroke="url(#swap-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
     
   </g>
    </svg>''',
    'news': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="news-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#fb923c;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#f97316;stop-opacity:1" />
            </linearGradient>
       
     <filter id="news-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.98 0 0 0 0 0.57 0 0 0 0 0.24 0 0 0 0.5 0" result="glow" />
                <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
          
  </filter>
        </defs>
        <g filter="url(#news-glow)">
            <path d="M12 14C13.6569 14 15 12.6569 15 11C15 9.34315 13.6569 8 12 8C10.3431 8 9 9.34315 9 11C9 12.6569 10.3431 14 12 14Z" stroke="url(#news-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 2C14.3869 2 16.6761 2.94821 18.364 4.63604C20.0518 6.32387 21 8.61305 21 11V22H3V11C3 8.61305 3.94821 6.32387 5.63604 4.63604C7.32387 2.94821 9.61305 2 12 2Z" stroke="url(#news-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
     
       <path d="M12 18V18.01" stroke="url(#news-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'fund': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="fund-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#34d399;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#10b981;stop-opacity:1" />
 
           </linearGradient>
            <filter id="fund-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.2 0 0 0 0 0.83 0 0 0 0 0.6 0 0 0 0.5 0" result="glow" />
            
    <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#fund-glow)">
            <path d="M12 2V22" stroke="url(#fund-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M17 5H9.5C8.57174 5 7.6815 5.36875 7.02513 6.02513C6.36875 6.6815 6 7.57174 6 8.5C6 9.42826 6.36875 10.3185 7.02513 10.9749C7.6815 11.6313 8.57174 12 9.5 12H14.5C15.4283 12 16.3185 12.3687 16.9749 13.0251C17.6313 13.6815 18 14.5717 18 15.5C18 
16.4283 17.6313 17.3185 16.9749 17.9749C16.3185 18.6313 15.4283 19 14.5 19H6" stroke="url(#fund-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
    'event': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <defs>
            <linearGradient id="event-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#fde047;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#eab308;stop-opacity:1" />
 
           </linearGradient>
            <filter id="event-glow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.99 0 0 0 0 0.88 0 0 0 0 0.28 0 0 0 0.5 0" result="glow" />
            
    <feMerge><feMergeNode in="glow" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
        </defs>
        <g filter="url(#event-glow)">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" stroke="url(#event-grad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
    </svg>''',
}

# 狀態圖標配置：移除 Tailwind CSS 顏色類，讓風格由 SVG 自身控制
NEON_ICONS_CONFIG = [
    # 這裡的 'icon' 欄位現在存的是上面的 SVG 代碼
    {'id': 'bull', 'label': '上漲 Bull', 'icon': 
SVG_ICONS['bull'], 'bg': 'bg-green-400'},
    {'id': 'bear', 'label': '下跌 Bear', 'icon': SVG_ICONS['bear'], 'bg': 'bg-red-400'},
    {'id': 'alert', 'label': '警告 Alert', 'icon': SVG_ICONS['alert'], 'bg': 'bg-yellow-400'},
    {'id': 'lock', 'label': '鎖倉 Lock', 'icon': SVG_ICONS['lock'], 'bg': 'bg-purple-400'},
    {'id': 'unlock', 'label': '解鎖 Unlock', 'icon': SVG_ICONS['unlock'], 'bg': 'bg-pink-400'},
    {'id': 'tech', 'label': '技術 Tech', 'icon': SVG_ICONS['tech'], 'bg': 'bg-blue-400'},
    {'id': 'swap', 'label': '交易 Swap', 'icon': SVG_ICONS['swap'], 'bg': 'bg-indigo-400'},
    {'id': 'news', 'label': '公告 News', 'icon': SVG_ICONS['news'], 'bg': 
'bg-orange-400'},
    {'id': 'fund', 'label': '資金 Fund', 'icon': SVG_ICONS['fund'], 'bg': 'bg-emerald-400'},
    {'id': 'event', 'label': '活動 Event', 'icon': SVG_ICONS['event'], 'bg': 'bg-yellow-300'},
]
# 💡 為了未來整合 AI 繪圖預留的配置 (例如：設定 DALL-E/Stable Diffusion API 的風格提示詞)
AI_PROMPT_CONFIG = {
    'bull': "neon style, crypto bull run, dynamic green graph, futuristic",
    'bear': "neon style, crypto bear market, falling red graph, dark atmosphere",
    # ... 其他圖標的提示詞
}
# === 工具函式 ===

def remove_white_background_logic(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    data = np.array(image)
    r, g, b, a = data.T
    white_areas = (r > 240) & (g > 240) & (b > 240)
    data[..., 3][white_areas.T] = 0
    return Image.fromarray(data)

def image_to_base64(image: Image.Image) -> str:
    buffered = io.BytesIO()
    
image.save(buffered, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode()}"

def fetch_coingecko_image(query):
    try:
        url = f"https://api.coingecko.com/api/v3/search?query={query}"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=5)
        data = response.json()
        if data.get('coins') and len(data['coins']) > 0:
            best_match = data['coins'][0]
            image_url = best_match.get('large') or best_match.get('thumb')
   
         if image_url:
                img_resp = requests.get(image_url, headers=headers, timeout=5)
                img = Image.open(io.BytesIO(img_resp.content))
                return img, best_match.get('name')
        return None, None
    except Exception as e:
        print(f"Error fetching from CoinGecko: {e}")
     
   return None, None

def get_default_token_image(symbol):
    url = f"https://raw.githubusercontent.com/spothq/cryptocurrency-icons/master/128/color/{symbol.lower()}.png"
    try:
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            return Image.open(io.BytesIO(response.content))
    except:
        pass
    return None

# # === 💡 預留 AI 繪圖功能函式 (需要 API 金鑰和 SDK 才能實作) ===
# def generate_ai_image(prompt):
#     # 這裡將是呼叫 DALL-E/Stable Diffusion 等 API 的程式碼
#     # 由於沒有 API 金鑰和相關函式庫，此處僅為空殼
#     return None # 返回 PIL.Image.Image 或 None

# === 初始化 Session State ===
if 'news_data' not in st.session_state:
    st.session_state.news_data = [
        {
         
   "id": 1,
            "title": "HYPE 正式解鎖！",
            "content": "3.12 億美元代幣已進入流通，現貨與合約交易全面開啟。",
            "token_mode": "custom",
            "token_value": "HYPE", 
            "token_image_base64": None, 
            "status_mode": "auto",
            "status_value": None
 
       },
        {
            "id": 2,
            "title": "Solana 週末持續霸榜！",
            "content": "週末效應加持，鏈上交易熱度不減，DEX 依然穩居活躍榜首。",
            "token_mode": "auto",
            "token_value": None,
            "token_image_base64": None,
     
       "status_mode": "auto",
            "status_value": None
        },
        {
            "id": 3,
            "title": "Uniswap 跨鏈功能開通！",
            "content": "Monad 主網跨鏈兌換正式上線 (Live)，體驗全新生態流動性。",
            "token_mode": "auto",
        
    "token_value": None,
            "token_image_base64": None,
            "status_mode": "auto",
            "status_value": None
        },
        {
            "id": 4,
            "title": "週末行情波動提醒！",
            "content": "週末流動性變化較大，請留意交易滑點與市場風險。",
 
           "token_mode": "none",
            "token_value": None,
            "token_image_base64": None,
            "status_mode": "select",
            "status_value": "alert"
        }
    ]

if 'global_settings' not in st.session_state:
    st.session_state.global_settings = {
        "main_title": "DEX 速報",
    
    "sub_title": "社群小編獨家整理",
        "date": datetime.datetime.now().strftime("%m/%d"),
        "footer_text": FOOTER_PRESETS[0],
        "logo_base64": None 
    }

# === 介面邏輯 ===

st.title("⚡ 霓虹新聞速報產生器 (Streamlit 版)")
st.markdown("### 1. 全域設定")

# 上傳 Logo 的區塊
uploaded_logo = st.file_uploader("上傳左上角 Logo (若上傳則會取代「主標題」文字)", type=['png', 'jpg', 'jpeg', 'svg'])
if uploaded_logo:
    logo_img = Image.open(uploaded_logo)
    # 不強制去背，因為 Logo 可能需要保留背景，或使用者已經處理好了
    st.session_state.global_settings['logo_base64'] = image_to_base64(logo_img)
else:
    st.session_state.global_settings['logo_base64'] = None

col1, col2, col3 = st.columns([2, 1, 2])
with col1:
    # 只有在沒有上傳 Logo 時，這個輸入框才會有作用（視覺上提示使用者）
    
if st.session_state.global_settings['logo_base64']:
        st.info("已上傳 Logo，主標題文字將被隱藏。")
        st.session_state.global_settings['main_title'] = st.text_input("主標題 (目前被 Logo 取代)", st.session_state.global_settings['main_title'], disabled=True)
    else:
        st.session_state.global_settings['main_title'] = st.text_input("主標題 (如：DEX 速報)", st.session_state.global_settings['main_title'])

with col2:
    st.session_state.global_settings['date'] = st.text_input("日期", st.session_state.global_settings['date'])
with col3:
    st.session_state.global_settings['sub_title'] = st.text_input("副標題", st.session_state.global_settings['sub_title'])

st.markdown("---")
st.markdown("### 2. 新聞卡片編輯")

for idx, item in enumerate(st.session_state.news_data):
    with st.expander(f"新聞卡片 #{idx+1} - {item['title']}", expanded=False):
        c1, c2 = st.columns([1, 1])
        
       
 with c1:
            new_title = st.text_input(f"標題 #{idx+1}", item['title'], key=f"title_{idx}")
            new_content = st.text_area(f"內文 #{idx+1}", item['content'], key=f"content_{idx}")
            st.session_state.news_data[idx]['title'] = new_title
            st.session_state.news_data[idx]['content'] = new_content
        
        with c2:
            st.caption("代幣圖片設定 (Token)")
      
      token_mode = st.selectbox("模式", ["auto", "custom_search", "upload", "none"], key=f"t_mode_{idx}", index=["auto", "custom_search", "upload", "none"].index(item['token_mode'] if item['token_mode'] in ["auto", "custom_search", "upload", "none"] else "auto"))
            st.session_state.news_data[idx]['token_mode'] = token_mode
            current_img_b64 = st.session_state.news_data[idx]['token_image_base64']

            if token_mode == "auto":
                found_token = None
             
   search_text = (new_title + new_content).lower()
                for key, symbol in TOKEN_MAPPING.items():
                    if key in search_text:
                        found_token = symbol
                        
break
                if found_token:
                    st.info(f"偵測到: {found_token.upper()}")
                    if not current_img_b64:
                        pil_img = get_default_token_image(found_token)
              
          if pil_img:
                             st.session_state.news_data[idx]['token_image_base64'] = image_to_base64(pil_img)
                else:
                    st.warning("未自動偵測到代幣關鍵字")
            
          
  elif token_mode == "custom_search":
                search_query = st.text_input("輸入代幣名稱 (CoinGecko)", key=f"search_{idx}")
                if st.button("搜尋並去背", key=f"btn_search_{idx}") and search_query:
                    with st.spinner("搜尋中..."):
                        img, name = fetch_coingecko_image(search_query)
       
                 if img:
                            img = remove_white_background_logic(img)
                            st.session_state.news_data[idx]['token_image_base64'] = image_to_base64(img)
                      
      st.success(f"已載入: {name}")
                        else:
                            st.error("找不到代幣")

            elif token_mode == "upload":
                uploaded_file = st.file_uploader("上傳圖片", type=['png', 'jpg', 'jpeg'], key=f"up_{idx}")
    
            if uploaded_file:
                    img = Image.open(uploaded_file)
                    if st.checkbox("自動去除白色背景", value=True, key=f"rmbg_{idx}"):
                        img = remove_white_background_logic(img)
                
    st.session_state.news_data[idx]['token_image_base64'] = image_to_base64(img)
            
            # 💡 預留 AI 繪圖入口
            # elif token_mode == "ai_generate":
            #     prompt = st.text_input("輸入繪圖提示詞 (英文)", key=f"ai_prompt_{idx}")
            #     style_select = st.selectbox("選擇風格", list(AI_PROMPT_CONFIG.keys()), key=f"ai_style_{idx}")
            #     if st.button("AI 生成圖片", key=f"btn_ai_gen_{idx}") and prompt:
            #         with st.spinner("AI 正在繪製中..."):
            #             ai_img = generate_ai_image(prompt) 
            #             if ai_img:
            #                 st.session_state.news_data[idx]['token_image_base64'] = image_to_base64(ai_img)
            #                 st.success("AI 繪圖完成！")
            #             else:
            #                 st.error("AI 繪圖失敗，請檢查 API 設定或提示詞。")


            if st.session_state.news_data[idx]['token_image_base64']:
                st.image(st.session_state.news_data[idx]['token_image_base64'], width=64)
                if st.button("清除圖片", key=f"clr_{idx}"):
                     st.session_state.news_data[idx]['token_image_base64'] = None

            st.caption("狀態圖示 (Status)")
          
  status_options = ["auto", "none"] + [i['id'] for i in NEON_ICONS_CONFIG]
            current_status = item['status_mode'] if item['status_mode'] in ["auto", "none"] else item['status_value']
            
            display_index = 0
            if item['status_mode'] == 'select' and item['status_value'] in [i['id'] for i in NEON_ICONS_CONFIG]:
                 current_status = 
item['status_value']
            
            if current_status in status_options:
                 display_index = status_options.index(current_status)

            selected_status = st.selectbox("選擇狀態", status_options, index=display_index, key=f"st_{idx}", format_func=lambda x: next((i['label'] for i in NEON_ICONS_CONFIG if i['id'] == x), x))

            if selected_status in ["auto", "none"]:
         
       st.session_state.news_data[idx]['status_mode'] = selected_status
                st.session_state.news_data[idx]['status_value'] = None
            else:
                st.session_state.news_data[idx]['status_mode'] = "select"
                st.session_state.news_data[idx]['status_value'] = selected_status

st.markdown("---")
st.markdown("### 3. 底部跑馬燈 (Footer)")

footer_choice = st.selectbox("選擇常用金句", ["自訂"] + FOOTER_PRESETS)
if footer_choice == "自訂":
    final_footer = st.text_input("輸入自訂文字", st.session_state.global_settings['footer_text'])
else:
    final_footer = footer_choice
st.session_state.global_settings['footer_text'] 
= final_footer

# === HTML 生成核心 (修改點) ===
def generate_html_preview():
    news_items_html = ""
    
    for idx, item in enumerate(st.session_state.news_data):
        token_html = ""
        has_token = False
        if item['token_mode'] != 'none' and item['token_image_base64']:
            has_token = True
            token_html = f"""
            <div class="relative w-20 
h-20">
                <img src="{item['token_image_base64']}" class="w-full h-full object-contain" />
            </div>
            """
        
        status_config = None
        detected_status_id = 'activity' 
        text_content = (item['title'] + item['content']).lower()
        
     
   if item['status_mode'] == 'select' and item['status_value']:
             status_id = item['status_value']
             status_config = next((i for i in NEON_ICONS_CONFIG if i['id'] == status_id), None)
        elif item['status_mode'] == 'auto':
             if has_token:
                 status_config = None 
        
     else:
                 if any(k in text_content for k in ['上漲', '新高', 'bull']): detected_status_id = 'bull'
                 elif any(k in text_content for k in ['下跌', '暴跌', 'bear']): detected_status_id = 'bear'
                 elif any(k in text_content for k in ['警告', '風險', 'alert']): detected_status_id = 'alert'
                 # 💡 可以加入更多自動判斷邏輯，例如：
                 # elif any(k in text_content for k in ['解鎖', 'unlock']): detected_status_id = 'unlock'
        
         status_config = next((i for i in NEON_ICONS_CONFIG if i['id'] == detected_status_id), None)
        
        status_html = ""
        # **修改點 2: 標題顏色預設為白色，不被狀態圖標顏色改變。如果偵測到代幣，給予綠色提示。**
        title_color_class = "text-white"
        
        if status_config:
            # title_color_class = status_config['color'] # <-- 移除這行，鎖定標題顏色
            # 修改點：直接插入 SVG 字串，並移除 data-lucide 和不必要的 class
  
          status_html = f"""
            <div class="relative flex items-center justify-center w-24 h-24 -mb-2 -mr-2">
                <div class="absolute inset-0 blur-2xl opacity-40 {status_config['bg']}"></div>
                <div class="w-full h-full drop-shadow-[0_0_10px_rgba(255,255,255,0.3)]">
                    {status_config['icon']}
        
        </div>
            </div>
            """
        elif has_token:
            # 當有代幣圖片時，標題顏色設為綠色，作為有「焦點」的提示
            title_color_class = "text-green-300"
            
        border_colors = [
            "border-green-500/30 shadow-[0_0_15px_rgba(74,222,128,0.15)]",
          
  "border-purple-500/30 shadow-[0_0_15px_rgba(168,85,247,0.15)]",
            "border-indigo-500/30 shadow-[0_0_15px_rgba(99,102,241,0.15)]",
            "border-yellow-500/30 shadow-[0_0_15px_rgba(234,179,8,0.15)]"
        ]
        border_class = border_colors[idx % len(border_colors)]
        title_style = f'class="text-3xl font-bold leading-tight mb-4 {title_color_class}"'

        news_items_html += f"""
        <div class="relative bg-gray-900/80 rounded-2xl p-6 border {border_class} flex flex-col justify-between h-[280px] backdrop-blur-sm">
        
    <div class="relative z-10">
                <h3 {title_style}>{item['title']}</h3>
                <p class="text-gray-300 text-xl leading-relaxed font-medium">{item['content']}</p>
            </div>
            <div class="absolute bottom-4 right-4 z-0">
                <div class="flex items-end gap-3">
          
          {token_html}
                    {status_html}
                </div>
            </div>
        </div>
        """

    logo_or_title_html = ""
    if st.session_state.global_settings['logo_base64']:
        logo_or_title_html = f"""
     
   <img src="{st.session_state.global_settings['logo_base64']}" class="h-14 object-contain mr-4" />
        <span class="text-white text-3xl font-bold">{st.session_state.global_settings['date']}</span>
        """
    else:
        logo_or_title_html = f"""
        <h1 class="text-4xl font-black text-green-400 tracking-tight">
            {st.session_state.global_settings['main_title']} 
            <span class="text-white ml-2 text-3xl font-bold">{st.session_state.global_settings['date']}</span>
        </h1>
        """

  
  # 修改點：移除 Lucide 的 CDN script 和 lucide.createIcons() 呼叫
    html_content = f"""
    <!DOCTYPE html>
    <html lang="zh-TW">
    <head>
        <meta charset="UTF-8">
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
        <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Noto Sans TC', sans-serif;
background: transparent; }}
            /* 新增 SVG 的 CSS 樣式，使其在霓虹背景上更好看 */
            /* 保持 SVG 的發光效果 */
            svg {{ width: 100%;
height: 100%; filter: drop-shadow(0 0 5px rgba(255,255,255,0.3)); }}
        </style>
    </head>
    <body class="flex flex-col items-center justify-center min-h-screen py-10 gap-6">
        
        <div class="flex gap-4">
             <button onclick="downloadImage()" class="flex items-center gap-2 bg-green-500 hover:bg-green-600 text-black font-bold py-2 px-6 rounded-full shadow-lg transition-transform hover:scale-105 cursor-pointer">
                               <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>
                下載圖片 (PNG)
            </button>
        </div>

        <div id="capture-wrapper" class="p-2">
     
       <div id="capture-area" class="w-[800px] bg-black px-8 pt-8 pb-12 shadow-[0_0_50px_rgba(0,0,0,0.8)] overflow-visible relative">
                <div class="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-green-400 via-purple-500 to-pink-500"></div>
                
                <div class="flex items-end justify-between mb-6 pb-4 border-b border-gray-800">
                    
<div class="flex items-center gap-4">
                        {logo_or_title_html}
                        <div class="h-6 w-[1px] bg-gray-600"></div>
                        <h2 class="text-xl text-white font-medium tracking-wide">
                  
          {st.session_state.global_settings['sub_title']}
                        </h2>
                    </div>
                </div>

                <div class="grid grid-cols-2 gap-4">
           
         {news_items_html}
                </div>

                <div class="mt-6 pt-4 border-t border-gray-800">
                    <div class="flex items-start gap-2 mb-2">
                        <span class="text-green-400 font-bold text-lg whitespace-nowrap mt-0.5">One More 
Thing:</span>
                        <p class="text-white text-lg font-medium break-words leading-relaxed">{st.session_state.global_settings['footer_text']}</p>
                    </div>
                    
                    <div class="flex justify-between items-center mt-4 text-gray-500 text-sm">
     
                   <div class="w-16"></div> 
                        
                        <p class="mx-4">以上內容不構成任何投資建議，投資有風險，入市需謹慎。</p>
                        
      
                  <div class="flex gap-2 w-16 justify-end">
                            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-gray-500"><circle cx="12" cy="12" r="10"/><line x1="2" x2="22" 
y1="12" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
                        </div>
                    </div>
                </div>
            </div>
  
      </div>

        <script>
            function downloadImage() {{
                const element = document.getElementById('capture-area');
const btn = document.querySelector('button');
                const originalText = btn.innerHTML;
                btn.innerText = "生成中...";
html2canvas(element, {{
                    useCORS: true,
                    scale: 2,
                    backgroundColor: "#000000",
                    height: element.scrollHeight + 10,
             
       scrollY: 0,
                    windowHeight: element.scrollHeight + 100
                }}).then(canvas => {{
                    const link = document.createElement('a');
                    link.download = 'neon-news-{st.session_state.global_settings["date"].replace("/", "")}.png';
     
               link.href = canvas.toDataURL('image/png');
                    link.click();
                    btn.innerHTML = originalText;
                }}).catch(err => {{
                    console.error("截圖失敗:", err);
  
                  alert("圖片生成失敗，請檢查瀏覽器主控台。");
                    btn.innerHTML = originalText;
                }});
}}
        </script>
    </body>
    </html>
    """
    return html_content

st.markdown("### 4. 即時預覽")
st.info("💡 說明：圖標已全面升級為高質感 SVG，並移除 Lucide 依賴。**代幣圖片顏色不會被額外濾鏡影響。**")

preview_html = generate_html_preview()
st.components.v1.html(preview_html, height=1000, scrolling=True)
