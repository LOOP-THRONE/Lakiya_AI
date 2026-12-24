import streamlit as st
import streamlit.components.v1 as components
from brain import ask_ai, reset_session

st.set_page_config(page_title="Lakiya AI • Xmas", page_icon="🎄", layout="centered")

st.markdown(
    """
    <style>
      .lakiya-snow-dots {
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 99990;
        background-image:
          radial-gradient(1.5px 1.5px at 8% 12%, rgba(255,255,255,0.75) 50%, transparent 55%),
          radial-gradient(1.2px 1.2px at 22% 38%, rgba(255,255,255,0.55) 50%, transparent 55%),
          radial-gradient(2px 2px at 36% 18%, rgba(255,255,255,0.8) 50%, transparent 55%),
          radial-gradient(1.3px 1.3px at 54% 64%, rgba(255,255,255,0.5) 50%, transparent 55%),
          radial-gradient(1.8px 1.8px at 68% 28%, rgba(255,255,255,0.7) 50%, transparent 55%),
          radial-gradient(1.2px 1.2px at 83% 52%, rgba(255,255,255,0.6) 50%, transparent 55%),
          radial-gradient(1.6px 1.6px at 92% 16%, rgba(255,255,255,0.65) 50%, transparent 55%);
        background-size: 260px 260px;
        animation: lakiyaSnowFall 14s linear infinite;
      }

      @keyframes lakiyaSnowFall {
        0%   { background-position: 0px 0px; }
        100% { background-position: 45px 260px; }
      }

      /* යට bar එක උඩ ලාවට සුදු හිම තට්ටුවක් */
      [data-testid="stChatInput"] > div {
        border-top: 2px solid #ef4444 !important;
        box-shadow: 0 -6px 0 -2px rgba(255, 255, 255, 0.72) !important;
      }
    </style>
    <div class="lakiya-snow-dots"></div>
    """,
    unsafe_allow_html=True,
)

# Fine snowfall + mouse push + bottom snow ledge (parent window overlay)
components.html(
    """
    <script>
    (function() {
      const parentDoc = window.parent.document;
      const parentWin = window.parent;
      if (!parentDoc || !parentWin) return;

      // Duplicate canvas avoid කරන්න (rerun වෙද්දි)
      const oldCanvas = parentDoc.getElementById("lakiya-snow-canvas");
      if (oldCanvas) oldCanvas.remove();
      if (parentWin.__lakiyaSnowRaf) {
        parentWin.cancelAnimationFrame(parentWin.__lakiyaSnowRaf);
      }

      const canvas = parentDoc.createElement("canvas");
      canvas.id = "lakiya-snow-canvas";
      canvas.style.cssText = `
        position: fixed;
        inset: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 999990;
      `;
      parentDoc.body.appendChild(canvas);

      const ctx = canvas.getContext("2d");
      let w = 0, h = 0;

      // Bottom chat input bar එකේ top edge එක (snow pile-up height)
      const MAX_PILE = 19; // ~0.5cm visual thickness
      let pile = [];
      let ledgeY = 0;

      function getLedgeY() {
        const chatInput = parentDoc.querySelector('[data-testid="stChatInput"]');
        if (chatInput) {
          const rect = chatInput.getBoundingClientRect();
          if (rect.top > 80 && rect.top <= window.innerHeight) {
            return rect.top;
          }
        }
        return window.innerHeight - 76;
      }

      function resize() {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        w = window.innerWidth;
        h = window.innerHeight;
        canvas.width = Math.floor(w * dpr);
        canvas.height = Math.floor(h * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ledgeY = getLedgeY();

        const cols = Math.max(60, Math.floor(w / 6));
        const newPile = new Array(cols).fill(0);
        for (let i = 0; i < cols; i++) {
          const oldIdx = Math.min(pile.length - 1, Math.floor((i / cols) * pile.length));
          newPile[i] = pile[oldIdx] || 0;
        }
        pile = newPile;
      }

      const isMobile = w < 768 || /Android|iPhone|iPad/i.test(navigator.userAgent);
      const count = isMobile ? 65 : 135;

      const flakes = Array.from({ length: count }, () => ({
        x: Math.random() * (window.innerWidth || 1200),
        y: Math.random() * (window.innerHeight || 800),
        r: 0.9 + Math.random() * 1.8,
        vy: 0.55 + Math.random() * 1.15,
        vx: (Math.random() - 0.5) * 0.4,
        driftPhase: Math.random() * Math.PI * 2,
        alpha: 0.35 + Math.random() * 0.55,
        pushVx: 0,
        pushVy: 0,
      }));

      const pointer = { x: -9999, y: -9999, active: false };

      function updatePointer(clientX, clientY) {
        pointer.x = clientX;
        pointer.y = clientY;
        pointer.active = true;

        // Mouse/finger එකෙන් pile වෙලා තියෙන හිමත් විසුරුවන්න
        if (pile.length > 0 && Math.abs(clientY - ledgeY) < 42) {
          const col = Math.floor((clientX / w) * pile.length);
          const radius = 6;
          for (let i = col - radius; i <= col + radius; i++) {
            if (i >= 0 && i < pile.length) {
              const dist = Math.abs(i - col);
              const scatter = (1 - dist / (radius + 1)) * 3.2;
              pile[i] = Math.max(0, pile[i] - scatter);
            }
          }
        }
      }

      const onMove = (e) => updatePointer(e.clientX, e.clientY);
      const onTouch = (e) => {
        if (e.touches && e.touches[0]) {
          updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
      };
      const onLeave = () => { pointer.active = false; };

      parentDoc.addEventListener("mousemove", onMove, { passive: true });
      parentDoc.addEventListener("touchmove", onTouch, { passive: true });
      parentDoc.addEventListener("mouseleave", onLeave);
      parentWin.addEventListener("resize", resize);

      resize();

      function smoothPile() {
        if (pile.length < 3) return;
        const copy = pile.slice();
        for (let i = 1; i < pile.length - 1; i++) {
          pile[i] = copy[i] * 0.72 + (copy[i - 1] + copy[i + 1]) * 0.14;
        }
      }

      let frame = 0;
      function tick() {
        frame++;
        ledgeY = getLedgeY();
        ctx.clearRect(0, 0, w, h);

        // 1. Falling fine snow + pointer repulsion
        for (const f of flakes) {
          f.driftPhase += 0.015;
          const sway = Math.sin(f.driftPhase) * 0.35;

          if (pointer.active) {
            const dx = f.x - pointer.x;
            const dy = f.y - pointer.y;
            const distSq = dx * dx + dy * dy;
            const radius = 85;
            if (distSq < radius * radius && distSq > 0.01) {
              const dist = Math.sqrt(distSq);
              const force = ((radius - dist) / radius) * 1.45;
              f.pushVx += (dx / dist) * force;
              f.pushVy += (dy / dist) * force * 0.65;
            }
          }

          f.pushVx *= 0.92;
          f.pushVy *= 0.92;

          f.x += f.vx + sway + f.pushVx;
          f.y += f.vy + f.pushVy;

          if (f.x < -10) f.x = w + 10;
          if (f.x > w + 10) f.x = -10;

          // Bottom red line එක උඩ pile-up වීම
          const col = pile.length ? Math.min(pile.length - 1, Math.max(0, Math.floor((f.x / w) * pile.length))) : 0;
          const currentPile = pile[col] || 0;
          const surfaceY = ledgeY - currentPile;

          if (f.y >= surfaceY) {
            if (pile.length && currentPile < MAX_PILE && Math.random() < 0.55) {
              pile[col] = Math.min(MAX_PILE, currentPile + f.r * 0.42);
            }
            f.y = -6 - Math.random() * 25;
            f.x = Math.random() * w;
            f.pushVx = 0;
            f.pushVy = 0;
          }

          ctx.beginPath();
          ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(255, 255, 255, ${f.alpha})`;
          ctx.fill();
        }

        // 2. Smooth snow bank on top of the bottom input bar
        if (frame % 3 === 0) smoothPile();

        if (pile.length > 1) {
          const colW = w / (pile.length - 1);
          ctx.beginPath();
          ctx.moveTo(0, ledgeY);
          for (let i = 0; i < pile.length; i++) {
            ctx.lineTo(i * colW, ledgeY - pile[i]);
          }
          ctx.lineTo(w, ledgeY);
          ctx.closePath();

          const grad = ctx.createLinearGradient(0, ledgeY - MAX_PILE, 0, ledgeY);
          grad.addColorStop(0, "rgba(255, 255, 255, 0.92)");
          grad.addColorStop(1, "rgba(226, 232, 240, 0.65)");
          ctx.fillStyle = grad;
          ctx.fill();
        }

        parentWin.__lakiyaSnowRaf = parentWin.requestAnimationFrame(tick);
      }

      tick();
    })();
    </script>
    """,
    height=0,
)

if "session_id" not in st.session_state:
    st.session_state.session_id = "web_user_session"
if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown(
    """
    <div class="xmas-hero">
      <div class="xmas-title">🎄 Lakiya AI</div>
      <div class="xmas-sub">Merry Christmas! • Lakiya Plays Community Assistant</div>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2 = st.columns([1.4, 4])
with col1:
    if st.button("Reset Memory"):
        reset_session(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

prompt = st.chat_input("මොනවා හරි අහන්න...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Santa's AI is thinking..."):
            reply = ask_ai(st.session_state.session_id, prompt)
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})

