import streamlit as st
import socket
import time
import html
import urllib.parse

try:
    from streamlit_autorefresh import st_autorefresh
except ImportError:
    st_autorefresh = None

# Import modul soal dari folder modules/
try:
    from modules import (
        level1_password,
        level2_pattern,
        level3_emoji,
        level4_math,
        level5_price,
    )
except ImportError:
    level1_password = level2_pattern = level3_emoji = level4_math = level5_price = None

# ==============================================================================
# 1. KONFIGURASI HALAMAN & ROLE
# ==============================================================================
st.set_page_config(
    page_title="Cyber Heist Arena",
    layout="wide",
    page_icon="🕵️",
    initial_sidebar_state="collapsed",
)

# Deteksi Role dari Query Params / Session State
if "role" not in st.session_state:
    q_role = st.query_params.get("role", "").lower()
    if q_role in ["player", "hp"]:
        st.session_state["role"] = "📱 HP Pemain"
    else:
        st.session_state["role"] = "🖥️ Host / Proyektor"

current_role = st.session_state["role"]

# ==============================================================================
# 2. STYLING GLOBAL & SOUND EFFECTS (WEB AUDIO API)
# ==============================================================================
HIDE_STREAMLIT_UI_CSS = """
<style>
/* Sembunyikan Sidebar & Button Sidebar */
[data-testid="stSidebar"], [data-testid="stSidebarCollapseButton"] {
    display: none !important;
}

/* Sembunyikan Streamlit Header Bar */
header[data-testid="stHeader"], [data-testid="stHeader"], .stAppHeader, [data-testid="stToolbar"] {
    display: none !important;
}

/* Container Padding Seimbang */
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 1rem !important;
    padding-left: 1.2rem !important;
    padding-right: 1.2rem !important;
    max-width: 100% !important;
}
</style>
"""

GLOBAL_CSS = """
<style>
/* ── Scanline overlay ───────────────────────────────────────────── */
body::after {
    content: "";
    position: fixed;
    top: 0; left: 0;
    width: 100vw; height: 100vh;
    background: repeating-linear-gradient(
        0deg,
        rgba(0, 255, 136, 0.02) 0px,
        rgba(0, 255, 136, 0.02) 1px,
        transparent 1px,
        transparent 4px
    );
    pointer-events: none;
    z-index: 9999;
}

/* ── Custom Button Styling Standard ────────────────────────────── */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #00FF88, #00CCAA) !important;
    color: #0A0E1A !important;
    font-weight: 900 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    box-shadow: 0 0 20px rgba(0,255,136,0.4) !important;
    border: none !important;
    border-radius: 14px !important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow: 0 0 32px rgba(0,255,136,0.85) !important;
    transform: translateY(-1px) !important;
}

.stButton > button[kind="secondary"] {
    border: 1.5px solid #00FF88 !important;
    color: #00FF88 !important;
    background: rgba(0,255,136,0.06) !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
    transition: all 0.2s ease !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(0,255,136,0.18) !important;
    box-shadow: 0 0 18px rgba(0,255,136,0.4) inset !important;
}

/* ── Dot Loader ─────────────────────────────────────────────────── */
.dot-loader {
    display: inline-flex;
    gap: 6px;
    align-items: center;
}
.dot-loader span {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #00FF88;
    box-shadow: 0 0 8px #00FF88;
    animation: dotBlink 1.4s ease-in-out infinite both;
}
.dot-loader span:nth-child(2) { animation-delay: 0.2s; }
.dot-loader span:nth-child(3) { animation-delay: 0.4s; }
@keyframes dotBlink {
    0%, 80%, 100% { transform: scale(0.6); opacity: 0.3; }
    40%           { transform: scale(1.2); opacity: 1; }
}
</style>
"""

# JavaScript Synthesizer untuk Sound Effects tanpa dependensi external file
SFX_CORRECT_JS = """
<script>
(function() {
    try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return;
        const ctx = new AudioCtx();
        const notes = [523.25, 659.25, 783.99, 1046.50]; // Arpeggio C Major
        notes.forEach((freq, idx) => {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sine';
            osc.frequency.value = freq;
            const startTime = ctx.currentTime + (idx * 0.08);
            gain.gain.setValueAtTime(0.25, startTime);
            gain.gain.exponentialRampToValueAtTime(0.001, startTime + 0.22);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(startTime);
            osc.stop(startTime + 0.22);
        });
    } catch(e) {}
})();
</script>
"""

SFX_WRONG_JS = """
<script>
(function() {
    try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return;
        const ctx = new AudioCtx();
        const notes = [280, 240, 200, 160]; // Low Sawtooth Tone
        notes.forEach((freq, idx) => {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sawtooth';
            osc.frequency.value = freq;
            const startTime = ctx.currentTime + (idx * 0.12);
            gain.gain.setValueAtTime(0.2, startTime);
            gain.gain.exponentialRampToValueAtTime(0.001, startTime + 0.25);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(startTime);
            osc.stop(startTime + 0.25);
        });
    } catch(e) {}
})();
</script>
"""

SFX_VICTORY_JS = """
<script>
(function() {
    try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return;
        const ctx = new AudioCtx();
        const fanfare = [
            {f: 523.25, t: 0.0}, {f: 523.25, t: 0.12}, {f: 523.25, t: 0.24},
            {f: 659.25, t: 0.36}, {f: 783.99, t: 0.60}, {f: 1046.50, t: 0.84}
        ];
        fanfare.forEach(n => {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'triangle';
            osc.frequency.value = n.f;
            const startTime = ctx.currentTime + n.t;
            gain.gain.setValueAtTime(0.3, startTime);
            gain.gain.exponentialRampToValueAtTime(0.001, startTime + 0.35);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(startTime);
            osc.stop(startTime + 0.35);
        });
    } catch(e) {}
})();
</script>
"""

PLAYER_CSS = """
<style>
/* Paksa st.columns agar TIDAK menumpuk (stack) di layar HP kecil */
[data-testid="stHorizontalBlock"] {
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 8px !important;
}
[data-testid="stColumn"], [data-testid="column"] {
    width: auto !important;
    min-width: 0 !important;
    flex: 1 1 0% !important;
}

.stButton > button {
    min-height: 64px !important;
    padding: 10px 8px !important;
    border-radius: 14px !important;
    margin-bottom: 6px !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    line-height: 1.2 !important;
}

.stButton > button div[data-testid="stMarkdownContainer"] {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
}

.stButton > button p {
    margin: 0 !important;
    padding: 0 !important;
    text-align: center !important;
    word-break: break-word !important;
    white-space: pre-line !important;
}

/* Jika button hanya 1 baris */
.stButton > button p:only-child {
    font-size: 1.05rem !important;
    font-weight: 800 !important;
    line-height: 1.3 !important;
}

/* Jika button 2 baris */
.stButton > button p:not(:only-child):first-child {
    font-size: 1.85rem !important;
    line-height: 1.1 !important;
    margin-bottom: 2px !important;
}
.stButton > button p:not(:only-child):last-child {
    font-size: 0.95rem !important;
    font-weight: 800 !important;
    letter-spacing: 0.02em !important;
}

.stTextInput input {
    font-size: 1.3rem !important;
    font-weight: 800 !important;
    text-transform: uppercase !important;
    text-align: center !important;
    letter-spacing: 0.15em !important;
    border: 2px solid #00FF88 !important;
    border-radius: 12px !important;
    background: #0A1E14 !important;
    color: #00FF88 !important;
    padding: 12px !important;
}
</style>
"""

HOST_CSS = """
<style>
.stButton > button {
    min-height: 54px !important;
    padding: 10px 18px !important;
    font-size: 1.02rem !important;
    font-weight: 800 !important;
    border-radius: 12px !important;
}
hr {
    margin: 0.8rem 0 !important;
}
</style>
"""

st.html(GLOBAL_CSS)
st.html(HIDE_STREAMLIT_UI_CSS)

if current_role == "📱 HP Pemain":
    st.html(PLAYER_CSS)
else:
    st.html(HOST_CSS)

# ==============================================================================
# 3. MEMORI BERSAMA & UTILITIES
# ==============================================================================
@st.cache_resource
def get_global_game_data():
    return {"rooms": {}}

game_data = get_global_game_data()

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def get_qr_url(data_str, size=280):
    encoded = urllib.parse.quote(data_str)
    return f"https://api.qrserver.com/v1/create-qr-code/?size={size}x{size}&data={encoded}&color=00FF88&bgcolor=0A0E1A"

def fetch_level_data(lvl, ronde=1):
    level_modules = {
        1: ("Level 1 — Password Decrypter (Ketik Jawaban)", level1_password),
        2: ("Level 2 — Memory & Pattern Matcher (Susun Urutan Warna)", level2_pattern),
        3: ("Level 3 — Emoji Cipher", level3_emoji),
        4: ("Level 4 — Reflex Math & Logic", level4_math),
        5: ("Level 5 — The Ultimate Price Auction (Tebak Harga Lelang)", level5_price),
    }
    title, mod = level_modules.get(lvl, (f"Level {lvl}", None))
    if mod and hasattr(mod, "get_level_data"):
        try:
            res = mod.get_level_data(ronde=ronde)
            if res and len(res) == 3:
                soal, opsi, kunci = res
                return title, soal, opsi, kunci
        except Exception:
            pass
            
    fallback_data = {
        1: ("PYTHON", ["PYTHON", "SYSTEM", "SERVER", "BINARY"], "PYTHON"),
        2: ("🔴 🟢 🟡 🔵", ["🔴 Merah - 🟢 Hijau - 🟡 Kuning - 🔵 Biru"], "🔴 Merah - 🟢 Hijau - 🟡 Kuning - 🔵 Biru"),
        3: ("🕷️ 🦸 🕸️  —  Superhero dengan jaring laba-laba adalah...", ["Spider-Man", "Batman", "Iron Man", "Superman"], "Spider-Man"),
        4: ("25 × 4 + 5 = ?", ["105", "100", "95", "110"], "105"),
        5: ({"nama": "Sony PlayStation 5 Slim 1TB", "kategori": "Konsol Game", "harga": 7800000, "min": 3000000, "max": 12000000, "step": 100000, "gambar": "https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=600&auto=format&fit=crop"}, [3000000, 12000000, 100000], "Rp 7.800.000"),
    }
    f_soal, f_opsi, f_kunci = fallback_data.get(lvl, ("Pertanyaan Simulasi", ["A", "B"], "A"))
    return title, f_soal, f_opsi, f_kunci

# Inisialisasi room default ROOM1 jika belum ada
if "ROOM1" not in game_data["rooms"]:
    title, soal, opsi, kunci = fetch_level_data(1, 1)
    game_data["rooms"]["ROOM1"] = {
        "status": "LOBBY",
        "level": 1,
        "ronde": 1,
        "start_time": time.time(),
        "current_question": {"title": title, "soal": soal, "opsi": opsi, "kunci": kunci},
        "players": {},
    }

# ==============================================================================
# 4. LAYAR HOST / PROYEKTOR
# ==============================================================================
if current_role == "🖥️ Host / Proyektor":
    if st_autorefresh:
        st_autorefresh(interval=1000, key="host_autorefresh")

    # Header Proyektor Host
    st.html("""
    <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">
        <div style="display:flex; align-items:center; gap:12px;">
            <span style="font-size:1.5rem; color:#00FF88; font-weight:900; letter-spacing:0.12em;">⚡ CYBER HEIST ARENA</span>
            <span style="background:rgba(0,255,136,0.15); border:1px solid #00FF88; color:#00FF88; padding:3px 10px; border-radius:18px; font-size:0.75rem; letter-spacing:0.1em; font-family:monospace;">
                PROSESSOR HOST
            </span>
        </div>
    </div>
    """)

    room_id = st.session_state.get("host_room_id", "ROOM1").upper().strip()
    if room_id not in game_data["rooms"]:
        title, soal, opsi, kunci = fetch_level_data(1, 1)
        game_data["rooms"][room_id] = {
            "status": "LOBBY",
            "level": 1,
            "ronde": 1,
            "start_time": time.time(),
            "current_question": {"title": title, "soal": soal, "opsi": opsi, "kunci": kunci},
            "players": {},
        }

    room = game_data["rooms"][room_id]

    # Host Control Toolbar
    ctrl_bar1, ctrl_bar2, ctrl_bar3, ctrl_bar4, ctrl_bar5 = st.columns([2, 2, 2, 2, 2])
    with ctrl_bar1:
        st.caption(f"📍 KODE ROOM: **{room_id}**")
    with ctrl_bar2:
        status_colors = {"LOBBY": "orange", "PLAYING": "green", "REVEAL": "blue", "FINISHED": "red"}
        st.badge(f"STATUS: {room['status']}", color=status_colors.get(room['status'], "gray"))
    with ctrl_bar3:
        st.caption(f"🎮 LEVEL: **{room['level']} / 5**")
    with ctrl_bar4:
        st.caption(f"🔄 RONDE: **{room.get('ronde', 1)} / 3**")
    with ctrl_bar5:
        if st.button("🔄 Reset Room", key="host_reset_btn", width="stretch"):
            title, soal, opsi, kunci = fetch_level_data(1, 1)
            room["status"] = "LOBBY"
            room["level"] = 1
            room["ronde"] = 1
            room["start_time"] = time.time()
            room["current_question"] = {"title": title, "soal": soal, "opsi": opsi, "kunci": kunci}
            room["players"] = {}
            st.toast("Room berhasil di-reset!", icon="🔄")
            st.rerun()

    # ── LOBBY MODE ON PROJECTOR ──────────────────────────────────────────────
    if room["status"] == "LOBBY":
        local_ip = get_local_ip()
        player_join_url = f"http://{local_ip}:8501?role=player&room={room_id}"
        qr_img_url = get_qr_url(player_join_url, size=280)

        col_qr, col_players = st.columns([1, 1], gap="large")

        with col_qr:
            st.html(f"""
            <div style="background:linear-gradient(135deg, #0A1E14, #050D10); border:2px solid #00FF88; border-radius:20px; padding:22px; text-align:center; box-shadow:0 0 30px rgba(0,255,136,0.25); margin-top:8px;">
                <div style="font-size:0.8rem; color:#4DFFD2; letter-spacing:0.25em; font-family:monospace; margin-bottom:10px;">
                    SCAN QR CODE UNTUK BERGABUNG
                </div>
                <div style="background:#0A0E1A; padding:12px; border-radius:16px; display:inline-block; border:1px solid #00FF88;">
                    <img src="{qr_img_url}" style="width:210px; height:210px; border-radius:10px; display:block;" alt="QR Join"/>
                </div>
                <div style="margin-top:14px; font-size:2.1rem; font-weight:900; color:#00FF88; letter-spacing:0.2em;">
                    KODE: <span style="color:#FFF; text-shadow:0 0 15px #00FF88;">{room_id}</span>
                </div>
                <div style="margin-top:4px; color:#8AFFD5; font-size:0.78rem; font-family:monospace;">
                    URL: {player_join_url}
                </div>
            </div>
            """)

        with col_players:
            n_players = len(room["players"])
            st.html(f"""
            <div style="margin-top:8px; margin-bottom:12px; display:flex; align-items:center; justify-content:space-between;">
                <div>
                    <span style="font-size:1.4rem; font-weight:900; color:#00FF88;">HACKERS TERHUBUNG</span>
                    <span style="color:#4DFFD2; font-size:1.1rem; margin-left:10px;">({n_players})</span>
                </div>
                <div class="dot-loader"><span></span><span></span><span></span></div>
            </div>
            """)

            if room["players"]:
                p_cols = st.columns(3)
                for idx, (p_name, p_data) in enumerate(room["players"].items()):
                    with p_cols[idx % 3]:
                        st.html(f"""
                        <div style="background:rgba(0,255,136,0.08); border:1px solid #00FF88; border-radius:14px; padding:12px; text-align:center; margin-bottom:8px;">
                            <div style="font-size:1.5rem;">👾</div>
                            <div style="font-weight:700; color:#00FF88; font-size:0.88rem; margin-top:2px;">{html.escape(p_name)}</div>
                            <div style="color:#4DFFD2; font-size:0.68rem; letter-spacing:0.1em;">READY</div>
                        </div>
                        """)
            else:
                st.html("""
                <div style="border:1px dashed #1A3A2A; border-radius:16px; padding:40px 20px; text-align:center; margin-top:8px;">
                    <div style="font-size:2.8rem; margin-bottom:10px;">📱</div>
                    <div style="color:#8AFFD5; font-size:1rem; letter-spacing:0.12em;">MENUNGGU PESERTA SCAN QR CODE...</div>
                </div>
                """)

            st.space("small")
            if n_players > 0:
                if st.button("⚡ MULAI PERMAINAN SEKARANG", type="primary", key="host_start_game", width="stretch"):
                    room["status"] = "PLAYING"
                    room["start_time"] = time.time()
                    st.rerun()

    # ── PLAYING MODE ON PROJECTOR ─────────────────────────────────────────────
    elif room["status"] == "PLAYING":
        curr_q = room["current_question"]
        lvl = room["level"]
        rnd = room.get("ronde", 1)

        elapsed_soal = time.time() - room.get("start_time", time.time())

        if lvl == 2:
            show_duration = max(2.0, 6.0 - float(rnd))
            is_pattern_visible = elapsed_soal <= show_duration
            if is_pattern_visible:
                rem_sec = max(0.0, show_duration - elapsed_soal)
                soal_html_content = f"""
                <div style="font-size:clamp(2.2rem, 4.5vw, 3.4rem); font-weight:900; color:#00FF88; letter-spacing:0.08em; text-shadow:0 0 25px rgba(0,255,136,0.8);">
                    {html.escape(str(curr_q['soal']))}
                </div>
                <div style="margin-top:10px; font-size:1.15rem; font-weight:800; color:#FFCC00; font-family:monospace; background:rgba(255,204,0,0.15); border:1px solid #FFCC00; display:inline-block; padding:4px 18px; border-radius:20px;">
                    ⏱️ HAFALKAN! POLA MENGHILANG DALAM: {rem_sec:.1f} DETIK
                </div>
                """
            else:
                soal_html_content = """
                <div style="font-size:clamp(2.5rem, 5vw, 4rem); font-weight:900; color:#FF4444; letter-spacing:0.2em; text-shadow:0 0 25px rgba(255,68,68,0.7);">
                    ❓ ❓ ❓ ❓
                </div>
                <div style="margin-top:10px; font-size:1.15rem; font-weight:800; color:#FF6666; font-family:monospace; background:rgba(255,68,68,0.15); border:1px solid #FF4444; display:inline-block; padding:4px 18px; border-radius:20px;">
                    🔒 POLA DITUTUP! SUSUN URUTAN WARNA DI HP KAMU SEKARANG!
                </div>
                """
        elif lvl == 3:
            parts = str(curr_q['soal']).split("\n", 1)
            emoji_part = parts[0].strip()
            hint_part = parts[1].strip() if len(parts) > 1 else ""
            
            hint_html = f'<div style="margin-top:14px; font-size:1.25rem; font-weight:700; color:#8AFFD5; background:rgba(0,255,136,0.08); border:1px solid rgba(0,255,136,0.3); display:inline-block; padding:6px 22px; border-radius:18px;">💡 HINT: {html.escape(hint_part)}</div>' if hint_part else ''

            # Countdown Progress Bar Level 3 (Durasi 15 detik)
            max_l3_time = 15.0
            rem_l3_time = max(0.0, max_l3_time - elapsed_soal)
            pct_l3 = max(0.0, min(100.0, (rem_l3_time / max_l3_time) * 100.0))

            if pct_l3 > 50:
                bar_color = "linear-gradient(90deg, #00FF88, #00CCAA)"
                text_color = "#00FF88"
                shadow_color = "rgba(0,255,136,0.6)"
            elif pct_l3 > 20:
                bar_color = "linear-gradient(90deg, #FFCC00, #FFAA00)"
                text_color = "#FFCC00"
                shadow_color = "rgba(255,204,0,0.6)"
            else:
                bar_color = "linear-gradient(90deg, #FF4444, #CC0000)"
                text_color = "#FF4444"
                shadow_color = "rgba(255,68,68,0.6)"

            timer_bar_html = f"""
            <div style="margin-top:18px; width:100%; max-width:650px; margin-left:auto; margin-right:auto;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; font-family:monospace; font-weight:800; font-size:0.92rem; color:{text_color};">
                    <span>⏱️ WAKTU TERSISA</span>
                    <span>{rem_l3_time:.1f}s / {max_l3_time:.0f}s</span>
                </div>
                <div style="width:100%; height:14px; background:rgba(0,0,0,0.5); border:1.5px solid {text_color}; border-radius:10px; padding:2px; box-shadow:0 0 10px {shadow_color} inset;">
                    <div style="width:{pct_l3:.1f}%; height:100%; background:{bar_color}; border-radius:6px; transition:width 1s linear, background 0.5s ease; box-shadow:0 0 12px {text_color};"></div>
                </div>
            </div>
            """

            soal_html_content = f"""
            <div style="font-size:clamp(3.2rem, 6.5vw, 4.8rem); font-weight:900; letter-spacing:0.12em; line-height:1.2; text-shadow:0 0 30px rgba(0,255,136,0.5); margin-bottom:4px;">
                {html.escape(emoji_part)}
            </div>
            {hint_html}
            {timer_bar_html}
            """
        elif lvl == 5:
            item_info = curr_q['soal']
            if isinstance(item_info, dict):
                nama_item = item_info.get("nama", "Barang Lelang")
                kat_item = item_info.get("kategori", "Umum")
                min_p = item_info.get("min", 1000000)
                max_p = item_info.get("max", 50000000)
                img_url = item_info.get("gambar", "")
            else:
                nama_item = str(item_info)
                kat_item = "Barang Lelang"
                min_p, max_p = 1000000, 50000000
                img_url = ""
                
            img_html = f'''
            <div style="margin:10px auto 14px; text-align:center;">
                <img src="{img_url}" style="max-width:340px; max-height:220px; width:auto; height:auto; border-radius:16px; border:2.5px solid #00FF88; box-shadow:0 0 25px rgba(0,255,136,0.35); display:inline-block;" alt="{html.escape(nama_item)}" />
            </div>
            ''' if img_url else ''

            soal_html_content = f"""
            <div style="font-size:clamp(0.95rem, 1.8vw, 1.2rem); font-weight:800; color:#00E5FF; letter-spacing:0.15em; font-family:monospace; margin-bottom:6px;">
                🏷️ KATEGORI: {html.escape(kat_item.upper())}
            </div>
            <div style="font-size:clamp(2.2rem, 4.5vw, 3.4rem); font-weight:900; color:#00FF88; letter-spacing:0.04em; line-height:1.25; text-shadow:0 0 25px rgba(0,255,136,0.6); margin-bottom:8px;">
                {html.escape(nama_item)}
            </div>
            {img_html}
            <div style="font-size:clamp(1.1rem, 2vw, 1.4rem); font-weight:800; color:#FFCC00; background:rgba(255,204,0,0.12); border:1px solid #FFCC00; display:inline-block; padding:8px 24px; border-radius:20px;">
                💰 RENTANG LELANG SLIDER: Rp {min_p:,.0f} s/d Rp {max_p:,.0f}
            </div>
            """
        else:
            soal_html_content = f"""
            <div style="font-size:clamp(1.7rem, 3.4vw, 2.6rem); font-weight:900; color:#00FF88; letter-spacing:0.04em; line-height:1.25; text-shadow:0 0 20px rgba(0,255,136,0.6);">
                {html.escape(str(curr_q['soal']))}
            </div>
            """

        # Kartu Soal Utama Proyektor
        st.html(f"""
        <div style="border:2px solid #00FF88; border-radius:20px; padding:24px 20px; background:linear-gradient(135deg, #05100B, #0A1E14); text-align:center; box-shadow:0 0 30px rgba(0,255,136,0.25); margin-top:6px; margin-bottom:16px;">
            <div style="display:inline-flex; gap:10px; align-items:center; margin-bottom:10px;">
                <span style="background:rgba(0,255,136,0.2); border:1px solid #00FF88; color:#00FF88; padding:2px 12px; border-radius:12px; font-size:0.78rem; font-weight:800; font-family:monospace;">
                    LEVEL {lvl} / 5
                </span>
                <span style="background:rgba(0,229,255,0.2); border:1px solid #00E5FF; color:#00E5FF; padding:2px 12px; border-radius:12px; font-size:0.78rem; font-weight:800; font-family:monospace;">
                    RONDE {rnd} / 3 — {html.escape(str(curr_q['title']))}
                </span>
            </div>
            {soal_html_content}
        </div>
        """)

        # Teks Petunjuk Khusus Per Level
        if lvl == 1:
            st.html("""
            <div style="font-weight:800; color:#00FF88; font-size:1.02rem; letter-spacing:0.05em; margin-bottom:10px;">
                ⌨️ KETIK DEKRIPSI KATA PASSWORD DI HP (PILIHAN KATA TERSEDIA):
            </div>
            """)
        elif lvl == 2:
            st.html("""
            <div style="font-weight:800; color:#00FF88; font-size:1.02rem; letter-spacing:0.05em; margin-bottom:10px;">
                🧩 INGAT URUTAN WARNA YANG TAMPIL! TEKAN TOMBOL WARNA DI HP SETELAH POLA DITUTUP!
            </div>
            """)
        elif lvl == 5:
            st.html("""
            <div style="font-weight:800; color:#00FF88; font-size:1.02rem; letter-spacing:0.05em; margin-bottom:10px;">
                💰 GESER SLIDER DI HP UNTUK MENEBAK HARGA ASLI BARANG (SEMAKIN KECIL SELISIH TEBAKAN, SEMAKIN BESAR POINNYA!):
            </div>
            """)
        else:
            st.html("""
            <div style="font-weight:800; color:#00FF88; font-size:1.02rem; letter-spacing:0.05em; margin-bottom:10px;">
                📌 PILIHAN JAWABAN (LIHAT KODE OPSI DI PROYEKTOR):
            </div>
            """)

        # Kartu Opsi Pilihan Ganda HANYA untuk Level selain Level 2 & 5 (Level 1, 3, 4)
        if lvl not in [2, 5]:
            opt_cols = st.columns(len(curr_q["opsi"]))
            colors = ["#00FF88", "#00E5FF", "#FF8840", "#CC66FF"]
            bgs = ["#0A1810", "#05141A", "#1A0C08", "#100A1A"]

            for i, (col, op) in enumerate(zip(opt_cols, curr_q["opsi"])):
                with col:
                    st.html(f"""
                    <div style="border:1.8px solid {colors[i%4]}; background:{bgs[i%4]}; border-radius:16px; padding:18px 12px; text-align:center; height:100%; min-height:110px; display:flex; flex-direction:column; justify-content:center;">
                        <div style="font-size:1.6rem; font-weight:900; color:{colors[i%4]}; line-height:1;">{chr(65+i)}</div>
                        <div style="font-size:1.05rem; color:#E0F4FF; font-weight:700; margin-top:6px;">{html.escape(str(op))}</div>
                    </div>
                    """)

        answered = sum(1 for p in room["players"].values() if p["answered"])
        total = len(room["players"])
        pct = answered / total if total > 0 else 0

        st.html("<div style='margin-top:18px;'></div>")
        p_col1, p_col2 = st.columns([5, 1])
        with p_col1:
            st.progress(pct)
        with p_col2:
            st.markdown(f"<div style='text-align:right; font-size:0.92rem; font-weight:700;'>Jawaban: <b>{answered} / {total}</b></div>", unsafe_allow_html=True)

        st.html("<div style='margin-top:10px;'></div>")
        if st.button("🔒 KUNCI JAWABAN & TAMPILKAN HASIL RONDE", type="primary", key="host_lock_btn", width="stretch"):
            if lvl == 5:
                item_info = curr_q["soal"]
                harga_asli = item_info.get("harga", 0) if isinstance(item_info, dict) else 0
                
                player_bids = []
                for p_name, p_data in room["players"].items():
                    raw_ans = p_data.get("answer")
                    try:
                        bid = int(raw_ans)
                    except (ValueError, TypeError):
                        bid = 0
                        
                    t = p_data.get("answered_time")
                    if t is None:
                        t = 15.0
                    p_data["last_bid"] = bid
                    p_data["last_time_sec"] = round(t, 2)
                    
                    gap = abs(bid - harga_asli)
                    p_data["last_gap"] = gap
                    
                    # Poin dasar berbasis proporsi selisih deviasi terhadap harga asli
                    if harga_asli > 0:
                        error_ratio = gap / harga_asli
                        base_pts = max(0, int(100 * (1.0 - error_ratio)))
                    else:
                        base_pts = 0
                        
                    p_data["last_earned"] = base_pts
                    player_bids.append((gap, p_name))

                if player_bids:
                    # Urutkan berdasarkan gap terkecil (paling mendekati harga asli)
                    player_bids.sort(key=lambda x: x[0])
                    min_gap = player_bids[0][0]
                    
                    for gap, p_name in player_bids:
                        pd = room["players"][p_name]
                        if gap == min_gap:
                            pd["is_closest"] = True
                            pd["last_earned"] += 50
                        else:
                            pd["is_closest"] = False
                            
                        if gap == 0:
                            pd["is_exact"] = True
                            pd["last_earned"] += 100
                        else:
                            pd["is_exact"] = False
                            
                for pd in room["players"].values():
                    pd["score"] += pd.get("last_earned", 0)
            else:
                for p_name, p_data in room["players"].items():
                    user_ans = str(p_data["answer"] or "").strip().upper()
                    target_ans = str(curr_q["kunci"]).strip().upper()
                    
                    if user_ans == target_ans:
                        t = p_data.get("answered_time")
                        if t is None:
                            t = 15.0
                        speed_bonus = max(0, int(100 * (1 - (t / 15.0))))
                        earned = 50 + speed_bonus
                        p_data["score"] += earned
                        p_data["last_earned"] = earned
                        p_data["last_time_sec"] = round(t, 2)
                    else:
                        p_data["last_earned"] = 0
                        p_data["last_time_sec"] = None
                        
            room["status"] = "REVEAL"
            st.rerun()

    # ── REVEAL MODE ON PROJECTOR ─────────────────────────────────────────────
    elif room["status"] == "REVEAL":
        st.html(SFX_CORRECT_JS)
        
        curr_q = room["current_question"]
        lvl = room["level"]
        rnd = room.get("ronde", 1)

        if lvl == 5:
            st.html(f"""
            <div style="border:2px solid #00FF88; border-radius:20px; padding:20px; background:linear-gradient(135deg, #0A1E14, #050D10); text-align:center; margin-top:6px; margin-bottom:16px;">
                <div style="font-size:0.8rem; color:#4DFFD2; letter-spacing:0.25em; font-family:monospace;">💰 HARGA ASLI BARANG LELANG (LEVEL 5 · RONDE {rnd})</div>
                <div style="font-size:2.4rem; font-weight:900; color:#00FF88; text-shadow:0 0 20px rgba(0,255,136,0.8); margin-top:4px;">
                    {html.escape(str(curr_q['kunci']))}
                </div>
            </div>
            """)
        else:
            st.html(f"""
            <div style="border:2px solid #00FF88; border-radius:20px; padding:20px; background:linear-gradient(135deg, #0A1E14, #050D10); text-align:center; margin-top:6px; margin-bottom:16px;">
                <div style="font-size:0.8rem; color:#4DFFD2; letter-spacing:0.25em; font-family:monospace;">✅ JAWABAN BENAR (LEVEL {lvl} · RONDE {rnd})</div>
                <div style="font-size:2.2rem; font-weight:900; color:#00FF88; text-shadow:0 0 20px rgba(0,255,136,0.8); margin-top:4px;">
                    {html.escape(str(curr_q['kunci']))}
                </div>
            </div>
            """)

        st.markdown(f"### 🏆 Klasemen Sementara (Setelah Level {lvl} Ronde {rnd})")
        sorted_p = sorted(room["players"].items(), key=lambda x: x[1]["score"], reverse=True)

        for rank, (pn, pd) in enumerate(sorted_p, 1):
            if lvl == 5:
                earned_pts = pd.get("last_earned", 0)
                bid_val = pd.get("last_bid", pd.get("answer", 0))
                gap_val = pd.get("last_gap", 0)
                try:
                    bid_formatted = f"Rp {int(bid_val):,.0f}".replace(",", ".")
                    gap_formatted = f"Rp {int(gap_val):,.0f}".replace(",", ".")
                except Exception:
                    bid_formatted = str(bid_val)
                    gap_formatted = str(gap_val)
                    
                badge_color = "green" if earned_pts > 0 else "red"
                extra_tag = " 👑 TEBAKAN TERDEKAT!" if pd.get("is_closest") else ""
                if pd.get("is_exact"):
                    extra_tag = " 🎯 PERFEK TEPAT 100%!"
                res_str = f"TEBAKAN: {bid_formatted} (Selisih: {gap_formatted}) — +{earned_pts} pts{extra_tag}"
            else:
                user_ans = str(pd["answer"] or "").strip().upper()
                target_ans = str(curr_q["kunci"]).strip().upper()
                is_correct = user_ans == target_ans
                badge_color = "green" if is_correct else "red"
                earned_pts = pd.get("last_earned", 0)
                time_str = f"{pd.get('last_time_sec', 0)} detik" if pd.get('last_time_sec') else "—"
                if is_correct:
                    res_str = f"BENAR (+{earned_pts} pts · ⚡ {time_str})"
                else:
                    res_str = f"SALAH ({pd['answer'] or 'Tidak menjawab'})"
                    
            st.markdown(f"**{rank}. {pn}** — `{pd['score']} pts` — :{badge_color}[{res_str}]")

        st.space("medium")
        if rnd < 3:
            btn_label = f"➡️ LANJUT KE RONDE {rnd + 1} (LEVEL {lvl})"
        else:
            if lvl < 5:
                btn_label = f"🚀 LANJUT KE LEVEL {lvl + 1} (RONDE 1)"
            else:
                btn_label = "🏆 SELESAIKAN ARENA & TAMPILKAN JUARA AKHIR"

        if st.button(btn_label, type="primary", key="host_next_btn", width="stretch"):
            if rnd < 3:
                room["ronde"] = rnd + 1
            else:
                room["level"] = lvl + 1
                room["ronde"] = 1
                
            if room["level"] <= 5:
                title, soal, opsi, kunci = fetch_level_data(room["level"], room["ronde"])
                room["current_question"] = {"title": title, "soal": soal, "opsi": opsi, "kunci": kunci}
                for p in room["players"].values():
                    p["answer"] = None
                    p["answered"] = False
                    p["answered_time"] = None
                room["status"] = "PLAYING"
                room["start_time"] = time.time()
            else:
                room["status"] = "FINISHED"
                
            st.rerun()

    # ── FINISHED MODE ON PROJECTOR ───────────────────────────────────────────
    elif room["status"] == "FINISHED":
        st.html(SFX_VICTORY_JS)
        st.balloons()
        sorted_p = sorted(room["players"].items(), key=lambda x: x[1]["score"], reverse=True)
        if sorted_p:
            winner_name, winner_data = sorted_p[0]
            st.html(f"""
            <div style="text-align:center; padding:2.5rem 1rem; border:2px solid #00FF88; border-radius:24px; background:linear-gradient(135deg,#0A1A10,#0D2820); margin-top:12px;">
                <div style="font-size:3.8rem;">🏆</div>
                <div style="font-size:2.4rem; font-weight:900; color:#00FF88; letter-spacing:0.15em;">{html.escape(winner_name)}</div>
                <div style="color:#4DFFD2; font-size:1.3rem; font-weight:700; margin-top:6px;">ULTIMATE CHAMPION — {winner_data['score']} PTS</div>
            </div>
            """)

        st.space("medium")
        st.subheader("📋 Leaderboard Akhir Seluruh Peserta")
        for rank, (pn, pd) in enumerate(sorted_p, 1):
            st.markdown(f"**{rank}. {pn}** — `{pd['score']} pts`")

        st.space("medium")
        if st.button("🔄 KEMBALI KE LOBBY / UTAMA", type="primary", key="host_restart_btn", width="stretch"):
            title, soal, opsi, kunci = fetch_level_data(1, 1)
            room["status"] = "LOBBY"
            room["level"] = 1
            room["ronde"] = 1
            room["start_time"] = time.time()
            room["current_question"] = {"title": title, "soal": soal, "opsi": opsi, "kunci": kunci}
            for p in room["players"].values():
                p["score"] = 0
                p["answer"] = None
                p["answered"] = False
                p["answered_time"] = None
            st.rerun()

# ==============================================================================
# 5. LAYAR HP PESERTA
# ==============================================================================
else:
    if st_autorefresh:
        st_autorefresh(interval=1000, key="player_autorefresh")

    if "my_room" not in st.session_state:
        st.session_state["my_room"] = ""
        st.session_state["my_name"] = ""

    # Form Login di HP Peserta
    if not st.session_state["my_room"]:
        st.html("""
        <div style="text-align:center; padding:1rem 0 0.5rem;">
            <div style="font-size:1.8rem; font-weight:900; color:#00FF88;">📱 GAME CONTROLLER</div>
            <div style="color:#4DFFD2; font-size:0.8rem; letter-spacing:0.15em;">CYBER HEIST ARENA</div>
        </div>
        """)

        with st.container(border=True):
            q_room = st.query_params.get("room", "ROOM1").upper()
            room_code = st.text_input("Kode Room", value=q_room).upper().strip()
            player_name = st.text_input("Nama Kamu", placeholder="Ketik nama kamu...").strip()

            st.space("small")
            if st.button("🚀 GABUNG SEKARANG", type="primary", width="stretch"):
                if not player_name:
                    st.error("Nama tidak boleh kosong!")
                elif room_code not in game_data["rooms"]:
                    st.error(f"Room {room_code} belum aktif!")
                else:
                    if player_name not in game_data["rooms"][room_code]["players"]:
                        game_data["rooms"][room_code]["players"][player_name] = {
                            "score": 0, "answer": None, "answered": False, "answered_time": None
                        }
                    st.session_state["my_room"] = room_code
                    st.session_state["my_name"] = player_name
                    st.toast(f"Selamat datang, {player_name}!", icon="🎮")
                    st.rerun()

    # Tampilan Aktif di HP Peserta
    else:
        room_code = st.session_state["my_room"]
        player_name = st.session_state["my_name"]

        if room_code not in game_data["rooms"]:
            st.error("Room telah ditutup oleh host.")
            if st.button("Keluar", width="stretch"):
                st.session_state["my_room"] = ""
                st.session_state["my_name"] = ""
                st.rerun()
            st.stop()

        room = game_data["rooms"][room_code]
        player_data = room["players"].get(player_name, {"score": 0, "answer": None, "answered": False, "answered_time": None})

        # Mini HUD Ringkas Peserta
        st.html(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; background:rgba(0,255,136,0.06); border:1px solid #00FF88; border-radius:14px; padding:10px 14px; margin-bottom:12px;">
            <div>
                <span style="font-weight:900; color:#00FF88; font-size:1.1rem;">👾 {html.escape(player_name)}</span>
                <span style="color:#4DFFD2; font-size:0.8rem; margin-left:6px;">({room_code} · Lvl {room['level']} R{room.get('ronde', 1)})</span>
            </div>
            <div style="background:#00FF88; color:#0A0E1A; font-weight:900; padding:3px 10px; border-radius:10px; font-size:0.85rem;">
                {player_data['score']} pts
            </div>
        </div>
        """)

        # ── MOBILE LOBBY ──────────────────────────────────────────────────────
        if room["status"] == "LOBBY":
            st.html(f"""
            <div style="text-align:center; padding:3rem 1rem;">
                <div style="font-size:3.5rem; margin-bottom:12px;">👾</div>
                <div style="color:#00FF88; font-size:1.2rem; font-weight:900; letter-spacing:0.1em;">
                    TERHUBUNG KE ARENA!
                </div>
                <div style="color:#4DFFD2; font-size:0.9rem; margin-top:6px;">
                    Lihat layar proyektor host. Game akan segera dimulai.
                </div>
                <div style="margin-top:20px;" class="dot-loader">
                    <span></span><span></span><span></span>
                </div>
            </div>
            """)

        # ── MOBILE PLAYING ────────────────────────────────────────────────────
        elif room["status"] == "PLAYING":
            curr_q = room["current_question"]
            lvl = room["level"]
            rnd = room.get("ronde", 1)

            if not player_data["answered"]:
                # -------------------------------------------------------------
                # MODUS LEVEL 1: MENGETIK JAWABAN (TEXT INPUT)
                # -------------------------------------------------------------
                if lvl == 1:
                    st.html("""
                    <div style="background:rgba(0,255,136,0.12); border:1px solid #00FF88; border-radius:12px; padding:10px; text-align:center; margin-bottom:12px;">
                        <div style="color:#00FF88; font-weight:800; font-size:0.98rem;">⌨️ KETIK DEKRIPSI KATA PASSWORD</div>
                        <div style="color:#8AFFD5; font-size:0.75rem; margin-top:2px;">Pilihan Kata Referensi:</div>
                    </div>
                    """)

                    opsi_html = " &nbsp;|&nbsp; ".join([f"<b style='color:#00FF88;'>{html.escape(op)}</b>" for op in curr_q["opsi"]])
                    st.html(f"""
                    <div style="background:#0A1E14; border:1px dashed #00FF88; border-radius:10px; padding:10px; text-align:center; font-size:0.95rem; margin-bottom:14px;">
                        {opsi_html}
                    </div>
                    """)

                    typed_input = st.text_input(
                        "Jawaban Kamu",
                        key=f"input_l1_{lvl}_{rnd}",
                        placeholder="KETIK KATA DI SINI...",
                        label_visibility="collapsed"
                    )

                    st.space("small")
                    if st.button("🚀 SUBMIT PASSWORD", type="primary", key=f"sub_l1_{lvl}_{rnd}", width="stretch"):
                        val_clean = typed_input.strip().upper()
                        if not val_clean:
                            st.error("Ketik jawabanmu terlebih dahulu!")
                        else:
                            elapsed = time.time() - room.get("start_time", time.time())
                            player_data["answer"] = val_clean
                            player_data["answered_time"] = elapsed
                            player_data["answered"] = True
                            st.toast(f"Jawaban '{val_clean}' terkirim ({elapsed:.2f}s)!", icon="🔒")
                            st.rerun()

                # -------------------------------------------------------------
                # MODUS LEVEL 2: BUTTON WARNA GRID 2x2 (MENYUSUN URUTAN POLA WARNA)
                # -------------------------------------------------------------
                elif lvl == 2:
                    show_duration = max(2.0, 6.0 - float(rnd))
                    elapsed_soal = time.time() - room.get("start_time", time.time())
                    is_memorizing = elapsed_soal <= show_duration

                    if is_memorizing:
                        rem_sec = max(0.0, show_duration - elapsed_soal)
                        st.html(f"""
                        <div style="text-align:center; padding:2rem 1rem; border:2px dashed #FFCC00; border-radius:20px; background:rgba(255,204,0,0.06);">
                            <div style="font-size:3.2rem;">👀</div>
                            <div style="color:#FFCC00; font-weight:900; font-size:1.25rem; margin-top:8px;">PERHATIKAN PROYEKTOR!</div>
                            <div style="color:#FFE066; font-size:0.9rem; margin-top:4px;">Ingat urutan warna yang muncul di layar.</div>
                            <div style="margin-top:12px; font-size:1.05rem; font-weight:900; color:#00FF88; font-family:monospace;">
                                ⏱️ TAMPILAN TERKUNCI ({rem_sec:.1f}s)
                            </div>
                        </div>
                        """)
                    else:
                        st.html("""
                        <div style="background:rgba(0,255,136,0.12); border:1px solid #00FF88; border-radius:10px; padding:8px 10px; text-align:center; margin-bottom:8px;">
                            <div style="color:#00FF88; font-weight:800; font-size:0.95rem;">🎨 TEKAN TOMBOL WARNA SESUAI URUTAN</div>
                            <div style="color:#8AFFD5; font-size:0.72rem; margin-top:2px;">Susun pola warna yang tadi kamu ingat:</div>
                        </div>
                        """)

                        draft_key = f"draft_pattern_{lvl}_{rnd}"
                        if draft_key not in st.session_state:
                            st.session_state[draft_key] = []

                        current_draft = st.session_state[draft_key]
                        
                        WARNA_DICT = {"Merah": "🔴", "Hijau": "🟢", "Kuning": "🟡", "Biru": "🔵"}
                        if current_draft:
                            pola_str_display = " - ".join([f"{WARNA_DICT[w]} {w}" for w in current_draft])
                        else:
                            pola_str_display = "<i style='color:#777;'>(Belum ada warna dipilih)</i>"

                        st.html(f"""
                        <div style="background:#0A1E14; border:1.8px solid #00FF88; border-radius:12px; padding:10px; text-align:center; margin-bottom:10px;">
                            <div style="font-size:0.75rem; color:#8AFFD5; letter-spacing:0.1em; font-family:monospace;">URUTAN POLA KAMU:</div>
                            <div style="font-size:1.1rem; font-weight:900; color:#00FF88; margin-top:2px;">
                                {pola_str_display}
                            </div>
                        </div>
                        """)

                        grid_row1_col1, grid_row1_col2 = st.columns(2)
                        with grid_row1_col1:
                            if st.button("🔴\n\nMerah", key=f"btn_red_{lvl}_{rnd}", width="stretch"):
                                st.session_state[draft_key].append("Merah")
                                st.rerun()
                        with grid_row1_col2:
                            if st.button("🟢\n\nHijau", key=f"btn_green_{lvl}_{rnd}", width="stretch"):
                                st.session_state[draft_key].append("Hijau")
                                st.rerun()

                        grid_row2_col1, grid_row2_col2 = st.columns(2)
                        with grid_row2_col1:
                            if st.button("🟡\n\nKuning", key=f"btn_yellow_{lvl}_{rnd}", width="stretch"):
                                st.session_state[draft_key].append("Kuning")
                                st.rerun()
                        with grid_row2_col2:
                            if st.button("🔵\n\nBiru", key=f"btn_blue_{lvl}_{rnd}", width="stretch"):
                                st.session_state[draft_key].append("Biru")
                                st.rerun()

                        st.space("small")
                        if st.button("🚀 SUBMIT POLA WARNA", key=f"btn_submit_pattern_{lvl}_{rnd}", type="primary", width="stretch"):
                            if not current_draft:
                                st.error("Pilih warna terlebih dahulu!")
                            else:
                                formatted_ans = " - ".join([f"{WARNA_DICT[w]} {w}" for w in current_draft])
                                elapsed = time.time() - room.get("start_time", time.time())
                                player_data["answer"] = formatted_ans
                                player_data["answered_time"] = elapsed
                                player_data["answered"] = True
                                st.toast(f"Pola terkirim ({elapsed:.2f}s)!", icon="🔒")
                                st.rerun()

                        if st.button("❌ Reset Pilihan", key=f"btn_reset_pattern_{lvl}_{rnd}", type="secondary", width="stretch"):
                            st.session_state[draft_key] = []
                            st.rerun()

                # -------------------------------------------------------------
                # MODUS LEVEL 3: PILIHAN GANDA DENGAN COUNTDOWN PROGRESS BAR
                # -------------------------------------------------------------
                elif lvl == 3:
                    max_l3_time = 15.0
                    elapsed = time.time() - room.get("start_time", time.time())
                    rem_l3_time = max(0.0, max_l3_time - elapsed)
                    pct_l3 = max(0.0, min(100.0, (rem_l3_time / max_l3_time) * 100.0))

                    if pct_l3 > 50:
                        bar_color = "linear-gradient(90deg, #00FF88, #00CCAA)"
                        text_color = "#00FF88"
                        shadow_color = "rgba(0,255,136,0.6)"
                    elif pct_l3 > 20:
                        bar_color = "linear-gradient(90deg, #FFCC00, #FFAA00)"
                        text_color = "#FFCC00"
                        shadow_color = "rgba(255,204,0,0.6)"
                    else:
                        bar_color = "linear-gradient(90deg, #FF4444, #CC0000)"
                        text_color = "#FF4444"
                        shadow_color = "rgba(255,68,68,0.6)"

                    st.html(f"""
                    <div style="background:rgba(0,255,136,0.12); border:1px solid #00FF88; border-radius:12px; padding:10px 12px; text-align:center; margin-bottom:14px;">
                        <div style="color:#00FF88; font-weight:800; font-size:0.98rem;">👀 TEBAK EMOJI DI PROYEKTOR HOST</div>
                        <div style="margin-top:8px; width:100%;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; font-family:monospace; font-weight:800; font-size:0.78rem; color:{text_color};">
                                <span>⏱️ WAKTU TERSISA</span>
                                <span>{rem_l3_time:.1f}s / {max_l3_time:.0f}s</span>
                            </div>
                            <div style="width:100%; height:12px; background:rgba(0,0,0,0.4); border:1.5px solid {text_color}; border-radius:8px; padding:2px; box-shadow:0 0 8px {shadow_color} inset;">
                                <div style="width:{pct_l3:.1f}%; height:100%; background:{bar_color}; border-radius:4px; transition:width 1s linear, background 0.5s ease; box-shadow:0 0 10px {text_color};"></div>
                            </div>
                        </div>
                    </div>
                    """)

                    for i, op in enumerate(curr_q["opsi"]):
                        lbl = f"{chr(65+i)}.  {op}"
                        if st.button(lbl, key=f"mob_ans_{i}_{lvl}_{rnd}", width="stretch"):
                            elapsed_ans = time.time() - room.get("start_time", time.time())
                            player_data["answer"] = op
                            player_data["answered_time"] = elapsed_ans
                            player_data["answered"] = True
                            st.toast(f"Jawaban terkirim dalam {elapsed_ans:.2f} detik!", icon="🔒")
                            st.rerun()

                # -------------------------------------------------------------
                # MODUS LEVEL 5: SLIDER HARGA LELANG
                # -------------------------------------------------------------
                elif lvl == 5:
                    item_info = curr_q["soal"]
                    if isinstance(item_info, dict):
                        item_nama = item_info.get("nama", "Barang Lelang")
                        item_kat = item_info.get("kategori", "Umum")
                        min_val = int(item_info.get("min", 1000000))
                        max_val = int(item_info.get("max", 50000000))
                        step_val = int(item_info.get("step", 250000))
                        img_url = item_info.get("gambar", "")
                    else:
                        item_nama = str(item_info)
                        item_kat = "Barang Lelang"
                        min_val, max_val, step_val = 1000000, 50000000, 250000
                        img_url = ""

                    img_html_mob = f'''
                    <div style="margin:8px auto; text-align:center;">
                        <img src="{img_url}" style="width:100%; max-height:160px; object-fit:cover; border-radius:14px; border:1.8px solid #00FF88; box-shadow:0 0 15px rgba(0,255,136,0.25);" alt="{html.escape(item_nama)}" />
                    </div>
                    ''' if img_url else ''

                    st.html(f"""
                    <div style="background:rgba(0,255,136,0.12); border:1px solid #00FF88; border-radius:12px; padding:10px; text-align:center; margin-bottom:10px;">
                        <div style="color:#00FF88; font-weight:800; font-size:0.98rem;">💰 TEBAK HARGA BARANG LELANG</div>
                        <div style="color:#8AFFD5; font-size:0.8rem; margin-top:2px;"><b>{html.escape(item_nama)}</b> ({html.escape(item_kat)})</div>
                    </div>
                    {img_html_mob}
                    """)

                    default_val = min_val + ((max_val - min_val) // (2 * step_val)) * step_val

                    selected_price = st.slider(
                        "Pilih Harga Tebakan Kamu:",
                        min_value=min_val,
                        max_value=max_val,
                        step=step_val,
                        value=default_val,
                        key=f"slider_l5_{lvl}_{rnd}"
                    )

                    formatted_selected = f"Rp {selected_price:,.0f}".replace(",", ".")
                    st.html(f"""
                    <div style="background:#0A1E14; border:1.8px solid #00FF88; border-radius:14px; padding:12px; text-align:center; margin-top:8px; margin-bottom:14px; box-shadow:0 0 15px rgba(0,255,136,0.2);">
                        <div style="font-size:0.75rem; color:#8AFFD5; letter-spacing:0.12em; font-family:monospace;">TEBAKAN HARGA KAMU:</div>
                        <div style="font-size:1.6rem; font-weight:900; color:#00FF88; margin-top:2px; text-shadow:0 0 10px rgba(0,255,136,0.5);">
                            {formatted_selected}
                        </div>
                    </div>
                    """)

                    st.space("small")
                    if st.button("🚀 KUNCI & SUBMIT HARGA", type="primary", key=f"sub_l5_{lvl}_{rnd}", width="stretch"):
                        elapsed = time.time() - room.get("start_time", time.time())
                        player_data["answer"] = selected_price
                        player_data["answered_time"] = elapsed
                        player_data["answered"] = True
                        st.toast(f"Tebakan harga {formatted_selected} terkirim ({elapsed:.2f}s)!", icon="🔒")
                        st.rerun()

                # -------------------------------------------------------------
                # MODUS LEVEL 4: PILIHAN GANDA TOMBOL TAKTIL
                # -------------------------------------------------------------
                else:
                    st.html("""
                    <div style="background:rgba(0,255,136,0.12); border:1px solid #00FF88; border-radius:12px; padding:12px; text-align:center; margin-bottom:16px;">
                        <div style="color:#00FF88; font-weight:800; font-size:1.05rem;">👀 LIHAT SOAL DI PROYEKTOR HOST</div>
                        <div style="color:#8AFFD5; font-size:0.8rem; margin-top:2px;">Cepat tekan pilihan jawabanmu!</div>
                    </div>
                    """)

                    for i, op in enumerate(curr_q["opsi"]):
                        lbl = f"{chr(65+i)}.  {op}"
                        if st.button(lbl, key=f"mob_ans_{i}_{lvl}_{rnd}", width="stretch"):
                            elapsed = time.time() - room.get("start_time", time.time())
                            player_data["answer"] = op
                            player_data["answered_time"] = elapsed
                            player_data["answered"] = True
                            st.toast(f"Jawaban terkirim dalam {elapsed:.2f} detik!", icon="🔒")
                            st.rerun()

            else:
                t_val = player_data.get("answered_time", 0.0)
                ans_display = str(player_data['answer'])
                if lvl == 5:
                    try:
                        ans_display = f"Rp {int(player_data['answer']):,.0f}".replace(",", ".")
                    except Exception:
                        pass
                st.html(f"""
                <div style="text-align:center; padding:2.5rem 1rem; border:1.8px solid #00FF88; border-radius:20px; background:rgba(0,255,136,0.08);">
                    <div style="font-size:3.5rem;">🔒</div>
                    <div style="color:#00FF88; font-weight:900; font-size:1.3rem; margin-top:8px;">JAWABAN TERKUNCI</div>
                    <div style="color:#8AFFD5; font-size:1rem; margin-top:6px;">Pilihan Kamu: <b>{html.escape(ans_display)}</b></div>
                    <div style="color:#4DFFD2; font-size:0.85rem; margin-top:6px;">Waktu Jawab: ⚡ <b>{t_val:.2f} detik</b></div>
                    <div style="color:#8AFFD5; font-size:0.75rem; margin-top:14px;">Menunggu host mengunci jawaban di proyektor...</div>
                </div>
                """)

        # ── MOBILE REVEAL ─────────────────────────────────────────────────────
        elif room["status"] == "REVEAL":
            curr_q = room["current_question"]
            lvl = room["level"]
            rnd = room.get("ronde", 1)
            if lvl == 5:
                earned_pts = player_data.get("last_earned", 0)
                bid_val = player_data.get("last_bid", player_data.get("answer", 0))
                gap_val = player_data.get("last_gap", 0)
                try:
                    bid_formatted = f"Rp {int(bid_val):,.0f}".replace(",", ".")
                    gap_formatted = f"Rp {int(gap_val):,.0f}".replace(",", ".")
                except Exception:
                    bid_formatted = str(bid_val)
                    gap_formatted = str(gap_val)
                    
                if player_data.get("is_exact"):
                    extra_msg = "🎯 PERFEK TEPAT 100%!"
                    badge_icon = "🎉"
                elif player_data.get("is_closest"):
                    extra_msg = "👑 TEBAKAN TERDEKAT!"
                    badge_icon = "👑"
                elif earned_pts > 0:
                    extra_msg = "💰 HASIL TEBAKAN LELANG"
                    badge_icon = "🎯"
                else:
                    extra_msg = "⚠️ TEBAKAN TERLALU JAUH"
                    badge_icon = "📊"

                if earned_pts > 0:
                    st.html(SFX_CORRECT_JS)
                    st.html(f"""
                    <div style="text-align:center; padding:2.5rem 1rem; border:2px solid #00FF88; border-radius:20px; background:linear-gradient(135deg, #0A1E14, #050D10);">
                        <div style="font-size:3.5rem;">{badge_icon}</div>
                        <div style="color:#00FF88; font-weight:900; font-size:1.4rem; margin-top:8px;">{extra_msg}</div>
                        <div style="color:#8AFFD5; font-size:0.95rem; margin-top:6px;">Tebakan Kamu: <b>{bid_formatted}</b></div>
                        <div style="color:#4DFFD2; font-size:0.9rem; margin-top:2px;">Selisih: <b>{gap_formatted}</b></div>
                        <div style="color:#FFCC00; font-size:0.95rem; margin-top:4px;">Harga Asli: <b>{html.escape(str(curr_q['kunci']))}</b></div>
                        <div style="color:#4DFFD2; font-size:1.3rem; font-weight:900; margin-top:10px;">+{earned_pts} POIN</div>
                    </div>
                    """)
                else:
                    st.html(SFX_WRONG_JS)
                    st.html(f"""
                    <div style="text-align:center; padding:2.5rem 1rem; border:2px solid #FF8840; border-radius:20px; background:linear-gradient(135deg, #20120A, #0D0805);">
                        <div style="font-size:3.5rem;">{badge_icon}</div>
                        <div style="color:#FF8840; font-weight:900; font-size:1.4rem; margin-top:8px;">{extra_msg}</div>
                        <div style="color:#8AFFD5; font-size:0.95rem; margin-top:6px;">Tebakan Kamu: <b>{bid_formatted}</b></div>
                        <div style="color:#FFAA66; font-size:0.9rem; margin-top:2px;">Selisih: <b>{gap_formatted}</b></div>
                        <div style="color:#FFCC00; font-size:0.95rem; margin-top:4px;">Harga Asli: <b>{html.escape(str(curr_q['kunci']))}</b></div>
                        <div style="color:#FF8840; font-weight:800; font-size:1.1rem; margin-top:10px;">0 POIN (Deviasi > 100%)</div>
                    </div>
                    """)
            else:
                user_ans = str(player_data["answer"] or "").strip().upper()
                target_ans = str(curr_q["kunci"]).strip().upper()
                is_correct = user_ans == target_ans
                earned_pts = player_data.get("last_earned", 0)

                if is_correct:
                    st.html(SFX_CORRECT_JS)
                    st.html(f"""
                    <div style="text-align:center; padding:2.5rem 1rem; border:2px solid #00FF88; border-radius:20px; background:linear-gradient(135deg, #0A1E14, #050D10);">
                        <div style="font-size:3.5rem;">🎉</div>
                        <div style="color:#00FF88; font-weight:900; font-size:1.5rem; margin-top:8px;">JAWABAN BENAR!</div>
                        <div style="color:#4DFFD2; font-size:1.2rem; font-weight:800; margin-top:6px;">+{earned_pts} POIN</div>
                    </div>
                    """)
                else:
                    st.html(SFX_WRONG_JS)
                    st.html(f"""
                    <div style="text-align:center; padding:2.5rem 1rem; border:2px solid #FF4444; border-radius:20px; background:linear-gradient(135deg, #200A0A, #0D0505);">
                        <div style="font-size:3.5rem;">❌</div>
                        <div style="color:#FF6666; font-weight:900; font-size:1.4rem; margin-top:8px;">KURANG TEPAT</div>
                        <div style="color:#8AFFD5; font-size:0.95rem; margin-top:6px;">Jawaban Benar: <b>{html.escape(str(curr_q['kunci']))}</b></div>
                    </div>
                    """)

        # ── MOBILE FINISHED ───────────────────────────────────────────────────
        elif room["status"] == "FINISHED":
            st.html(SFX_VICTORY_JS)
            st.html(f"""
            <div style="text-align:center; padding:3rem 1rem; border:2px solid #00FF88; border-radius:20px; background:linear-gradient(135deg, #0A1E14, #050D10);">
                <div style="font-size:3.5rem;">🏁</div>
                <div style="color:#00FF88; font-size:1.4rem; font-weight:900;">GAME SELESAI</div>
                <div style="color:#4DFFD2; font-size:2rem; font-weight:900; margin-top:8px;">{player_data['score']} PTS</div>
                <div style="color:#8AFFD5; font-size:0.85rem; margin-top:4px;">SKOR AKHIR KAMU</div>
            </div>
            """)
