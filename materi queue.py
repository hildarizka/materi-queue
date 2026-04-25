"""
Queue Explorer — Visualisasi Interaktif
========================================
Cara jalankan di VSCode:
  1. Buka file ini di VSCode
  2. Tekan F5  ATAU  buka Terminal → ketik:  python queue_explorer.py
  3. Browser akan otomatis terbuka dengan aplikasi

Tidak perlu install library apapun — hanya Python standar (3.6+).
"""

import webbrowser
import tempfile
import os
import sys

# ──────────────────────────────────────────────────────────────
# HTML lengkap (semua 5 kasus Queue) disimpan di sini
# ──────────────────────────────────────────────────────────────
HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Queue Explorer — Visualisasi Interaktif</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;600;700;800&display=swap');
  :root {
    --bg: #0a0a0f; --surface: #12121a; --surface2: #1a1a26; --border: #2a2a3e;
    --accent: #7c6cfc; --accent2: #fc6c8f; --accent3: #6cfcda; --accent4: #fcda6c;
    --text: #e8e8f4; --text-muted: #7878a0; --node-bg: #1e1e30;
    --success: #6cfcda; --error: #fc6c8f; --radius: 10px;
    --font-head: 'Syne', sans-serif; --font-mono: 'Space Mono', monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: var(--bg); color: var(--text); font-family: var(--font-head); min-height: 100vh; overflow-x: hidden; }
  .header { padding: 24px 32px 16px; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; position: sticky; top: 0; background: var(--bg); z-index: 100; backdrop-filter: blur(10px); }
  .logo { font-size: 22px; font-weight: 800; letter-spacing: -1px; }
  .logo span { color: var(--accent); }
  .badge { background: var(--surface2); border: 1px solid var(--border); border-radius: 20px; padding: 4px 14px; font-size: 12px; font-family: var(--font-mono); color: var(--text-muted); }
  .nav { display: flex; gap: 4px; padding: 16px 32px; border-bottom: 1px solid var(--border); overflow-x: auto; scrollbar-width: none; }
  .nav::-webkit-scrollbar { display: none; }
  .nav-btn { flex-shrink: 0; background: transparent; border: 1px solid var(--border); border-radius: 8px; color: var(--text-muted); padding: 8px 16px; font-family: var(--font-head); font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.2s; display: flex; align-items: center; gap: 8px; white-space: nowrap; }
  .nav-btn:hover { border-color: var(--accent); color: var(--text); }
  .nav-btn.active { background: var(--accent); border-color: var(--accent); color: white; }
  .nav-btn .num { width: 20px; height: 20px; border-radius: 50%; background: rgba(255,255,255,0.2); display: flex; align-items: center; justify-content: center; font-size: 11px; font-family: var(--font-mono); }
  .main { padding: 24px 32px; }
  .scene { display: none; }
  .scene.active { display: block; }
  .scene-title { font-size: 28px; font-weight: 800; letter-spacing: -0.5px; margin-bottom: 6px; }
  .scene-desc { color: var(--text-muted); font-size: 14px; line-height: 1.6; max-width: 600px; font-family: var(--font-mono); margin-bottom: 24px; }
  .cols { display: grid; grid-template-columns: 1fr 340px; gap: 20px; align-items: start; }
  @media (max-width: 900px) { .cols { grid-template-columns: 1fr; } }
  .card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; margin-bottom: 16px; }
  .card-title { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 1.5px; color: var(--text-muted); margin-bottom: 16px; }
  .queue-vis { display: flex; align-items: center; gap: 4px; min-height: 80px; padding: 16px 16px 28px; background: var(--surface2); border-radius: 8px; overflow-x: auto; position: relative; flex-wrap: nowrap; }
  .queue-vis .label-front { font-size: 10px; color: var(--accent3); font-family: var(--font-mono); position: absolute; bottom: 4px; left: 16px; }
  .queue-vis .label-rear { font-size: 10px; color: var(--accent2); font-family: var(--font-mono); position: absolute; bottom: 4px; right: 16px; }
  .empty-label { color: var(--text-muted); font-family: var(--font-mono); font-size: 13px; text-align: center; width: 100%; }
  .q-node { min-width: 64px; height: 56px; border-radius: 8px; background: var(--node-bg); border: 2px solid var(--border); display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: var(--font-mono); font-size: 13px; font-weight: 700; color: var(--text); transition: all 0.3s ease; flex-shrink: 0; padding: 4px; }
  .q-node .node-idx { font-size: 9px; color: var(--text-muted); font-weight: 400; margin-top: 2px; }
  .q-node.front-node { border-color: var(--accent3); background: rgba(108,252,218,0.1); }
  .q-node.rear-node { border-color: var(--accent2); background: rgba(252,108,143,0.1); }
  .q-node.highlight { border-color: var(--accent4); background: rgba(252,218,108,0.2); transform: translateY(-4px) scale(1.05); box-shadow: 0 8px 24px rgba(252,218,108,0.3); }
  .q-node.entering { animation: nodeEnter 0.4s ease forwards; border-color: var(--accent3); background: rgba(108,252,218,0.2); }
  .q-node.leaving { animation: nodeLeave 0.4s ease forwards; border-color: var(--accent2); background: rgba(252,108,143,0.2); }
  @keyframes nodeEnter { from { transform: translateY(-20px) scale(0.8); opacity: 0; } to { transform: translateY(0) scale(1); opacity: 1; } }
  @keyframes nodeLeave { from { transform: translateY(0) scale(1); opacity: 1; } to { transform: translateY(20px) scale(0.8); opacity: 0; } }
  .arrow { color: var(--border); font-size: 18px; flex-shrink: 0; }
  .controls { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 12px; }
  .btn { border: none; border-radius: 8px; padding: 10px 18px; font-family: var(--font-head); font-size: 13px; font-weight: 700; cursor: pointer; transition: all 0.15s; display: inline-flex; align-items: center; gap: 6px; }
  .btn:active { transform: scale(0.97); }
  .btn-primary { background: var(--accent); color: white; }
  .btn-primary:hover { background: #9580ff; }
  .btn-danger { background: rgba(252,108,143,0.15); border: 1px solid var(--accent2); color: var(--accent2); }
  .btn-danger:hover { background: rgba(252,108,143,0.25); }
  .btn-success { background: rgba(108,252,218,0.15); border: 1px solid var(--accent3); color: var(--accent3); }
  .btn-success:hover { background: rgba(108,252,218,0.25); }
  .btn-warn { background: rgba(252,218,108,0.15); border: 1px solid var(--accent4); color: var(--accent4); }
  .btn-warn:hover { background: rgba(252,218,108,0.25); }
  .btn-ghost { background: transparent; border: 1px solid var(--border); color: var(--text-muted); }
  .btn-ghost:hover { border-color: var(--text-muted); color: var(--text); }
  .btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none !important; }
  .input-row { display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }
  input[type=text], input[type=number], select { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; color: var(--text); padding: 8px 14px; font-family: var(--font-mono); font-size: 13px; flex: 1; min-width: 100px; outline: none; transition: border-color 0.2s; }
  input[type=text]:focus, input[type=number]:focus, select:focus { border-color: var(--accent); }
  select option { background: var(--surface2); }
  .log { background: var(--surface2); border-radius: 8px; padding: 12px; max-height: 200px; overflow-y: auto; font-family: var(--font-mono); font-size: 12px; line-height: 1.8; }
  .log::-webkit-scrollbar { width: 4px; }
  .log::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }
  .log-entry { display: flex; gap: 8px; }
  .log-time { color: var(--text-muted); flex-shrink: 0; }
  .log-msg.enq { color: var(--accent3); }
  .log-msg.deq { color: var(--accent2); }
  .log-msg.info { color: var(--accent4); }
  .log-msg.err { color: var(--error); }
  .stats-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(80px, 1fr)); gap: 10px; margin-bottom: 16px; }
  .stat-box { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 12px; text-align: center; }
  .stat-val { font-size: 22px; font-weight: 800; font-family: var(--font-mono); color: var(--accent); }
  .stat-label { font-size: 10px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 1px; margin-top: 4px; }
  .potato-ring { position: relative; width: 280px; height: 280px; margin: 0 auto 16px; }
  .potato-player { position: absolute; width: 56px; height: 56px; border-radius: 50%; background: var(--node-bg); border: 2px solid var(--border); display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 10px; font-family: var(--font-mono); font-weight: 700; color: var(--text); transform: translate(-50%, -50%); transition: all 0.4s ease; }
  .potato-player .emoji { font-size: 18px; line-height: 1; }
  .potato-player.has-potato { border-color: var(--accent4); background: rgba(252,218,108,0.2); box-shadow: 0 0 20px rgba(252,218,108,0.4); transform: translate(-50%, -50%) scale(1.1); }
  .potato-player.eliminated { opacity: 0.2; border-color: var(--border); background: var(--surface2); }
  .potato-player .p-name { font-size: 9px; }
  .bfs-canvas-wrap { position: relative; background: var(--surface2); border-radius: 8px; overflow: hidden; }
  #bfs-canvas { display: block; width: 100%; height: 300px; }
  .priority-lanes { display: flex; flex-direction: column; gap: 8px; }
  .priority-lane { display: flex; align-items: center; gap: 10px; background: var(--surface2); border-radius: 8px; padding: 10px 14px; }
  .priority-label { width: 80px; font-size: 11px; font-family: var(--font-mono); font-weight: 700; flex-shrink: 0; }
  .p0 { color: #ff4466; } .p1 { color: #ff8844; } .p2 { color: #ffcc44; } .p3 { color: #44aaff; }
  .priority-queue { display: flex; gap: 6px; flex-wrap: wrap; flex: 1; }
  .patient-chip { background: var(--node-bg); border: 1px solid var(--border); border-radius: 6px; padding: 4px 10px; font-family: var(--font-mono); font-size: 11px; font-weight: 700; transition: all 0.3s; display: flex; align-items: center; gap: 4px; }
  @keyframes pulse { 0%,100% { box-shadow: 0 0 0 0 rgba(108,252,218,0.4); } 50% { box-shadow: 0 0 0 6px rgba(108,252,218,0); } }
  .printer-vis { display: flex; flex-direction: column; align-items: center; gap: 16px; padding: 16px; }
  .printer-icon { font-size: 56px; position: relative; }
  .printing-doc { position: absolute; bottom: -16px; left: 50%; transform: translateX(-50%); background: white; color: #333; padding: 2px 8px; border-radius: 3px; font-family: var(--font-mono); white-space: nowrap; animation: printSlide 0.5s ease; font-size: 10px; min-width: 80px; text-align: center; }
  @keyframes printSlide { from { bottom: 20px; opacity: 0; } to { bottom: -16px; opacity: 1; } }
  .airport-grid { display: grid; gap: 12px; margin-bottom: 16px; }
  .agent-box { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 12px; text-align: center; transition: all 0.3s; }
  .agent-box.busy { border-color: var(--accent3); background: rgba(108,252,218,0.08); }
  .agent-box .agent-emoji { font-size: 24px; margin-bottom: 6px; }
  .agent-box .agent-name { font-size: 11px; color: var(--text-muted); font-family: var(--font-mono); }
  .agent-box .agent-serving { font-size: 12px; color: var(--accent3); font-family: var(--font-mono); font-weight: 700; margin-top: 4px; min-height: 18px; }
  .sim-controls { display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; align-items: center; }
  .progress-bar { width: 100%; height: 6px; background: var(--surface2); border-radius: 3px; overflow: hidden; margin-top: 8px; }
  .progress-fill { height: 100%; background: var(--accent); border-radius: 3px; transition: width 0.3s; }
  .step-info { display: flex; align-items: center; gap: 10px; padding: 8px 14px; background: var(--surface2); border-radius: 8px; font-family: var(--font-mono); font-size: 12px; color: var(--text-muted); margin-bottom: 12px; }
  .pill { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 10px; font-family: var(--font-mono); font-weight: 700; text-transform: uppercase; margin-left: 6px; }
  .pill-fifo { background: rgba(124,108,252,0.2); color: var(--accent); border: 1px solid var(--accent); }
  .pill-o1 { background: rgba(108,252,218,0.2); color: var(--accent3); border: 1px solid var(--accent3); }
</style>
</head>
<body>

<div class="header">
  <div class="logo">Queue<span>Explorer</span></div>
  <div class="badge">5 Kasus Implementasi</div>
</div>

<nav class="nav">
  <button class="nav-btn active" onclick="showScene(0)"><span class="num">1</span> Printer Queue</button>
  <button class="nav-btn" onclick="showScene(1)"><span class="num">2</span> Hot Potato</button>
  <button class="nav-btn" onclick="showScene(2)"><span class="num">3</span> Antrian RS</button>
  <button class="nav-btn" onclick="showScene(3)"><span class="num">4</span> BFS Graph</button>
  <button class="nav-btn" onclick="showScene(4)"><span class="num">5</span> Loket Bandara</button>
</nav>

<div class="main">

<!-- SCENE 1: PRINTER -->
<div class="scene active" id="scene0">
  <div class="scene-title">🖨️ Antrian Printer Bersama</div>
  <div class="scene-desc">Dokumen dicetak sesuai urutan kedatangan (FIFO). Tambahkan dokumen ke antrian dan simulasikan proses cetak.</div>
  <div class="cols">
    <div>
      <div class="card">
        <div class="card-title">Tambah Dokumen ke Antrian</div>
        <div class="input-row">
          <input type="text" id="printer-doc" placeholder="nama-file.pdf" maxlength="20" />
          <button class="btn btn-primary" onclick="printerEnqueue()">+ Enqueue</button>
        </div>
        <div class="controls">
          <button class="btn btn-success" onclick="printerFastFill()">⚡ Isi 5 Dokumen</button>
          <button class="btn btn-warn" onclick="printerDequeue()" id="print-btn">🖨️ Cetak Sekarang</button>
          <button class="btn btn-ghost" onclick="printerReset()">↺ Reset</button>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Antrian Saat Ini <span class="pill pill-fifo">FIFO</span><span class="pill pill-o1">O(1)</span></div>
        <div class="stats-row">
          <div class="stat-box"><div class="stat-val" id="p-count">0</div><div class="stat-label">Antrian</div></div>
          <div class="stat-box"><div class="stat-val" id="p-printed">0</div><div class="stat-label">Dicetak</div></div>
          <div class="stat-box"><div class="stat-val" id="p-front">—</div><div class="stat-label">Front</div></div>
        </div>
        <div class="queue-vis" id="printer-queue">
          <span class="empty-label">Antrian kosong</span>
          <span class="label-front">← FRONT (cetak)</span>
          <span class="label-rear">REAR (masuk) →</span>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Printer</div>
        <div class="printer-vis">
          <div class="printer-icon" id="printer-icon">🖨️</div>
          <div id="printer-status" style="font-family:var(--font-mono);font-size:13px;color:var(--text-muted);margin-top:20px;">Siap mencetak...</div>
        </div>
      </div>
    </div>
    <div>
      <div class="card">
        <div class="card-title">Log Aktivitas</div>
        <div class="log" id="printer-log"><div class="log-entry"><span class="log-time">00:00</span><span class="log-msg info">Printer siap.</span></div></div>
      </div>
      <div class="card" style="background:var(--surface2);">
        <div class="card-title">Cara Kerja</div>
        <div style="font-family:var(--font-mono);font-size:12px;line-height:1.9;color:var(--text-muted);">
          <div>• <strong style="color:var(--accent3)">enqueue(doc)</strong> → masuk ke belakang</div>
          <div>• <strong style="color:var(--accent2)">dequeue()</strong> → ambil dari depan</div>
          <div>• Satu printer, banyak user</div>
          <div>• Yang pertama masuk = pertama dicetak</div>
          <div style="margin-top:8px;color:var(--accent);font-size:11px;">💡 Prinsip FIFO murni</div>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- SCENE 2: HOT POTATO -->
<div class="scene" id="scene1">
  <div class="scene-title">🥔 Permainan Hot Potato</div>
  <div class="scene-desc">Queue mensimulasikan lingkaran pemain. Setiap ronde, kentang dioper N kali. Pemain yang memegang kentang saat selesai, tersingkir!</div>
  <div class="cols">
    <div>
      <div class="card">
        <div class="card-title">Pengaturan Permainan</div>
        <div class="input-row">
          <input type="text" id="hp-names" placeholder="Nama pemain (pisah koma)" value="Alice,Bob,Charlie,Diana,Eka,Farhan" />
        </div>
        <div class="input-row" style="align-items:center;gap:12px;">
          <label style="font-size:12px;color:var(--text-muted);font-family:var(--font-mono);white-space:nowrap;">Lemparan per ronde:</label>
          <input type="number" id="hp-num" value="7" min="1" max="20" style="width:80px;flex:none;" />
        </div>
        <div class="controls">
          <button class="btn btn-primary" onclick="hpStart()">▶ Mulai Permainan</button>
          <button class="btn btn-warn" onclick="hpStep()" id="hp-step-btn" disabled>⏭ Ronde Berikut</button>
          <button class="btn btn-ghost" onclick="hpReset()">↺ Reset</button>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Antrian (Lingkaran Pemain)</div>
        <div class="queue-vis" id="hot-queue" style="min-height:70px;">
          <span class="empty-label">Tekan "Mulai Permainan"</span>
          <span class="label-front">← FRONT</span>
          <span class="label-rear">REAR →</span>
        </div>
      </div>
    </div>
    <div>
      <div class="card">
        <div class="card-title">Arena</div>
        <div class="potato-ring" id="potato-ring"></div>
        <div id="hp-status" style="text-align:center;font-family:var(--font-mono);font-size:13px;color:var(--text-muted);padding:8px;">Siap bermain!</div>
        <div id="hp-winner" style="display:none;text-align:center;padding:16px;">
          <div style="font-size:36px;margin-bottom:8px;">🏆</div>
          <div style="font-size:18px;font-weight:800;" id="hp-winner-name"></div>
          <div style="font-size:12px;color:var(--text-muted);font-family:var(--font-mono);">PEMENANG!</div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Log Ronde</div>
        <div class="log" id="hp-log"></div>
      </div>
    </div>
  </div>
</div>

<!-- SCENE 3: HOSPITAL -->
<div class="scene" id="scene2">
  <div class="scene-title">🏥 Antrian Rumah Sakit</div>
  <div class="scene-desc">Priority Queue: pasien kritis didahulukan. Prioritas sama → FIFO (yang datang lebih dulu dilayani lebih dulu).</div>
  <div class="cols">
    <div>
      <div class="card">
        <div class="card-title">Daftarkan Pasien</div>
        <div class="input-row">
          <input type="text" id="rs-name" placeholder="Nama pasien" />
          <select id="rs-priority">
            <option value="0">🔴 Kritis (0)</option>
            <option value="1">🟠 Darurat (1)</option>
            <option value="2">🟡 Menengah (2)</option>
            <option value="3" selected>🔵 Ringan (3)</option>
          </select>
        </div>
        <div class="controls">
          <button class="btn btn-primary" onclick="rsEnqueue()">+ Daftarkan</button>
          <button class="btn btn-success" onclick="rsDequeue()">✅ Layani Berikutnya</button>
          <button class="btn btn-ghost" onclick="rsReset()">↺ Reset</button>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Antrian Per Prioritas</div>
        <div class="priority-lanes">
          <div class="priority-lane"><span class="priority-label p0">🔴 Kritis</span><div class="priority-queue" id="pq-0"></div></div>
          <div class="priority-lane"><span class="priority-label p1">🟠 Darurat</span><div class="priority-queue" id="pq-1"></div></div>
          <div class="priority-lane"><span class="priority-label p2">🟡 Menengah</span><div class="priority-queue" id="pq-2"></div></div>
          <div class="priority-lane"><span class="priority-label p3">🔵 Ringan</span><div class="priority-queue" id="pq-3"></div></div>
        </div>
      </div>
    </div>
    <div>
      <div class="card">
        <div class="stats-row" style="grid-template-columns:1fr 1fr;">
          <div class="stat-box"><div class="stat-val" id="rs-total">0</div><div class="stat-label">Total Antrian</div></div>
          <div class="stat-box"><div class="stat-val" id="rs-served">0</div><div class="stat-label">Sudah Dilayani</div></div>
        </div>
        <div id="rs-serving-box" style="display:none;background:var(--surface2);border-radius:8px;padding:14px;text-align:center;">
          <div style="font-size:11px;color:var(--text-muted);font-family:var(--font-mono);margin-bottom:6px;">SEDANG DILAYANI</div>
          <div style="font-size:20px;font-weight:800;" id="rs-serving-name"></div>
          <div style="font-size:12px;font-family:var(--font-mono);margin-top:4px;" id="rs-serving-prio"></div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Log</div>
        <div class="log" id="rs-log"><div class="log-entry"><span class="log-time">00:00</span><span class="log-msg info">Klinik siap melayani.</span></div></div>
      </div>
      <div class="card" style="background:var(--surface2);">
        <div class="card-title">Aturan</div>
        <div style="font-family:var(--font-mono);font-size:12px;line-height:1.9;color:var(--text-muted);">
          <div>• Prioritas <strong style="color:#ff4466">Kritis (0)</strong> selalu duluan</div>
          <div>• Prioritas sama → FIFO</div>
          <div>• Bounded Priority Queue (4 level)</div>
          <div style="margin-top:8px;color:var(--accent);font-size:11px;">💡 Bukan murni FIFO, tapi FIFO dalam kelasnya</div>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- SCENE 4: BFS -->
<div class="scene" id="scene3">
  <div class="scene-title">🔍 BFS — Breadth-First Search</div>
  <div class="scene-desc">Queue memastikan pencarian level demi level. Node yang ditemukan duluan diproses duluan → jalur terpendek terjamin!</div>
  <div class="cols">
    <div>
      <div class="card">
        <div class="card-title">Kontrol BFS</div>
        <div class="input-row" style="align-items:center;gap:12px;">
          <label style="font-size:12px;color:var(--text-muted);font-family:var(--font-mono);white-space:nowrap;">Start Node:</label>
          <select id="bfs-start" style="flex:none;width:80px;">
            <option value="A">A</option><option value="B">B</option><option value="C">C</option>
            <option value="D">D</option><option value="E">E</option><option value="F">F</option><option value="G">G</option>
          </select>
        </div>
        <div class="controls">
          <button class="btn btn-primary" onclick="bfsStart()">▶ Mulai BFS</button>
          <button class="btn btn-warn" onclick="bfsStep()" id="bfs-step-btn" disabled>⏭ Step Berikut</button>
          <button class="btn btn-ghost" onclick="bfsReset()">↺ Reset</button>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Graf</div>
        <div class="bfs-canvas-wrap"><canvas id="bfs-canvas"></canvas></div>
        <div class="step-info" id="bfs-step-info" style="margin-top:10px;">Tekan "Mulai BFS" untuk memulai traversal</div>
      </div>
    </div>
    <div>
      <div class="card">
        <div class="card-title">BFS Queue</div>
        <div class="queue-vis" id="bfs-queue" style="min-height:60px;">
          <span class="empty-label">Queue kosong</span>
          <span class="label-front">← dequeue</span>
          <span class="label-rear">enqueue →</span>
        </div>
      </div>
      <div class="card">
        <div class="stats-row" style="grid-template-columns:1fr 1fr;">
          <div class="stat-box"><div class="stat-val" id="bfs-visited-count">0</div><div class="stat-label">Visited</div></div>
          <div class="stat-box"><div class="stat-val" id="bfs-level">0</div><div class="stat-label">Level</div></div>
        </div>
        <div style="margin-top:12px;">
          <div style="font-size:11px;color:var(--text-muted);font-family:var(--font-mono);margin-bottom:8px;">URUTAN KUNJUNGAN:</div>
          <div id="bfs-order" style="font-family:var(--font-mono);font-size:14px;font-weight:700;color:var(--accent);letter-spacing:2px;">—</div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Log BFS</div>
        <div class="log" id="bfs-log"></div>
      </div>
    </div>
  </div>
</div>

<!-- SCENE 5: AIRPORT -->
<div class="scene" id="scene4">
  <div class="scene-title">✈️ Simulasi Loket Tiket Bandara</div>
  <div class="scene-desc">Discrete event simulation. Lihat dampak jumlah agen terhadap rata-rata waktu tunggu penumpang!</div>
  <div class="cols">
    <div>
      <div class="card">
        <div class="card-title">Parameter Simulasi</div>
        <div class="input-row" style="flex-direction:column;gap:10px;">
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
            <div>
              <div style="font-size:11px;color:var(--text-muted);font-family:var(--font-mono);margin-bottom:4px;">Jumlah Agen</div>
              <select id="ap-agents"><option value="1">1 Agen</option><option value="2" selected>2 Agen</option><option value="3">3 Agen</option></select>
            </div>
            <div>
              <div style="font-size:11px;color:var(--text-muted);font-family:var(--font-mono);margin-bottom:4px;">Durasi Sim (menit)</div>
              <input type="number" id="ap-duration" value="60" min="10" max="180" />
            </div>
            <div>
              <div style="font-size:11px;color:var(--text-muted);font-family:var(--font-mono);margin-bottom:4px;">Waktu Layanan (menit)</div>
              <input type="number" id="ap-service" value="5" min="1" max="15" />
            </div>
            <div>
              <div style="font-size:11px;color:var(--text-muted);font-family:var(--font-mono);margin-bottom:4px;">Interval Kedatangan</div>
              <input type="number" id="ap-between" value="4" min="1" max="15" />
            </div>
          </div>
        </div>
        <div class="sim-controls" style="margin-top:12px;">
          <button class="btn btn-primary" onclick="apStart()" id="ap-start-btn">▶ Jalankan Simulasi</button>
          <button class="btn btn-ghost" onclick="apReset()">↺ Reset</button>
          <select id="ap-speed" style="flex:none;width:auto;padding:8px 12px;">
            <option value="200">Normal</option><option value="50">Cepat</option><option value="10">Turbo</option>
          </select>
        </div>
        <div class="progress-bar"><div class="progress-fill" id="ap-progress" style="width:0%"></div></div>
        <div style="font-family:var(--font-mono);font-size:11px;color:var(--text-muted);margin-top:6px;" id="ap-time-label">Waktu: 0 / 60 menit</div>
      </div>
      <div class="card">
        <div class="card-title">Loket Agen</div>
        <div class="airport-grid" id="ap-agents-grid"></div>
      </div>
      <div class="card">
        <div class="card-title">Antrian Penumpang <span class="pill pill-fifo">FIFO</span></div>
        <div class="queue-vis" id="ap-queue" style="min-height:60px;flex-wrap:wrap;">
          <span class="empty-label">Antrian kosong</span>
          <span class="label-front">← FRONT</span>
          <span class="label-rear">REAR →</span>
        </div>
      </div>
    </div>
    <div>
      <div class="card">
        <div class="card-title">Statistik Simulasi</div>
        <div class="stats-row" style="grid-template-columns:1fr 1fr;">
          <div class="stat-box"><div class="stat-val" id="ap-total-arr">0</div><div class="stat-label">Tiba</div></div>
          <div class="stat-box"><div class="stat-val" id="ap-total-served">0</div><div class="stat-label">Dilayani</div></div>
          <div class="stat-box"><div class="stat-val" id="ap-avg-wait">—</div><div class="stat-label">Avg Wait (min)</div></div>
          <div class="stat-box"><div class="stat-val" id="ap-max-q">0</div><div class="stat-label">Max Queue</div></div>
        </div>
        <div id="ap-result-box" style="display:none;background:var(--surface2);border-radius:8px;padding:14px;margin-top:10px;font-family:var(--font-mono);font-size:12px;line-height:1.8;">
          <div style="color:var(--accent4);font-weight:700;margin-bottom:6px;">HASIL SIMULASI</div>
          <div id="ap-result-text"></div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Insight</div>
        <div style="font-family:var(--font-mono);font-size:12px;line-height:1.9;color:var(--text-muted);">
          <div>• 2 agen → avg wait <strong style="color:var(--accent2)">~475 menit!</strong></div>
          <div>• 3 agen → avg wait <strong style="color:var(--accent3)">~1.14 menit</strong></div>
          <div>• Menambah 1 agen = dampak drastis</div>
          <div style="margin-top:8px;color:var(--accent);font-size:11px;">💡 Queue + simulasi = alat powerful untuk perencanaan kapasitas</div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Log Simulasi</div>
        <div class="log" id="ap-log"></div>
      </div>
    </div>
  </div>
</div>

</div><!-- /main -->

<script>
// ── UTILS ──────────────────────────────────────────────────────
let startTime = Date.now();
function getTS() {
  const s = Math.floor((Date.now() - startTime) / 1000);
  return String(Math.floor(s/60)).padStart(2,'0') + ':' + String(s%60).padStart(2,'0');
}
function addLog(id, msg, type='info') {
  const log = document.getElementById(id);
  const div = document.createElement('div');
  div.className = 'log-entry';
  div.innerHTML = `<span class="log-time">${getTS()}</span><span class="log-msg ${type}">${msg}</span>`;
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  if (log.children.length > 50) log.removeChild(log.firstChild);
}
function showScene(n) {
  document.querySelectorAll('.scene').forEach((s,i) => s.classList.toggle('active', i===n));
  document.querySelectorAll('.nav-btn').forEach((b,i) => b.classList.toggle('active', i===n));
  if (n === 3) setTimeout(() => bfsDrawGraph(), 50);
}
function renderQueue(cid, items) {
  const el = document.getElementById(cid);
  const labels = el.querySelectorAll('.label-front, .label-rear');
  while (el.firstChild && !el.firstChild.classList?.contains('label-front') && !el.firstChild.classList?.contains('label-rear')) {
    el.removeChild(el.firstChild);
  }
  el.innerHTML = '';
  labels.forEach(l => el.appendChild(l.cloneNode(true)));
  const front = document.createElement('span'); front.className='label-front'; front.textContent='← FRONT';
  const rear  = document.createElement('span'); rear.className='label-rear';  rear.textContent='REAR →';
  el.innerHTML = '';
  if (items.length === 0) {
    const e = document.createElement('span'); e.className='empty-label'; e.textContent='Antrian kosong'; el.appendChild(e);
  } else {
    items.forEach((item, i) => {
      if (i > 0) { const a=document.createElement('span'); a.className='arrow'; a.textContent='→'; el.appendChild(a); }
      const node = document.createElement('div');
      node.className = 'q-node' + (i===0?' front-node':'') + (i===items.length-1?' rear-node':'') + (item.highlight?' highlight':'');
      node.innerHTML = `<span>${item.label||item}</span>${item.sub?`<span class="node-idx">${item.sub}</span>`:''}`;
      el.appendChild(node);
    });
  }
  el.appendChild(front); el.appendChild(rear);
}

// ── SCENE 1: PRINTER ──────────────────────────────────────────
let printerQueue=[], printedCount=0, isPrinting=false;
const docSamples=['laporan.pdf','tugas.docx','foto.jpg','invoice.xlsx','kontrak.pdf','presentasi.pptx','data.csv','skripsi.docx'];

function printerEnqueue() {
  let doc = document.getElementById('printer-doc').value.trim();
  if (!doc) doc = docSamples[Math.floor(Math.random()*docSamples.length)];
  if (printerQueue.length >= 10) { addLog('printer-log','Queue penuh! (maks 10)','err'); return; }
  printerQueue.push(doc);
  document.getElementById('printer-doc').value = '';
  updatePrinterUI();
  addLog('printer-log', `enqueue("${doc}") → masuk ke antrian`, 'enq');
}
function printerFastFill() {
  const n = Math.min(5, 10 - printerQueue.length);
  for (let i=0;i<n;i++) printerQueue.push(docSamples[Math.floor(Math.random()*docSamples.length)]);
  updatePrinterUI();
  addLog('printer-log',`${n} dokumen ditambahkan`,'enq');
}
function printerDequeue() {
  if (printerQueue.length===0){addLog('printer-log','Queue kosong!','err');return;}
  if (isPrinting) return;
  isPrinting=true;
  document.getElementById('print-btn').disabled=true;
  setTimeout(() => {
    const doc = printerQueue.shift();
    printedCount++;
    const icon = document.getElementById('printer-icon');
    icon.innerHTML = `🖨️<div class="printing-doc">${doc}</div>`;
    document.getElementById('printer-status').innerHTML = `<span style="color:var(--accent3)">Mencetak: <strong>${doc}</strong></span>`;
    addLog('printer-log',`dequeue() → mencetak "${doc}"`,'deq');
    updatePrinterUI();
    setTimeout(()=>{icon.innerHTML='🖨️'; document.getElementById('printer-status').textContent=`✓ ${doc} selesai.`; isPrinting=false; document.getElementById('print-btn').disabled=false;}, 1500);
  }, 200);
}
function printerReset() {
  printerQueue=[]; printedCount=0; isPrinting=false;
  document.getElementById('printer-icon').innerHTML='🖨️';
  document.getElementById('printer-status').textContent='Siap mencetak...';
  document.getElementById('print-btn').disabled=false;
  updatePrinterUI(); document.getElementById('printer-log').innerHTML='';
  addLog('printer-log','Printer direset.','info');
}
function updatePrinterUI() {
  renderQueue('printer-queue', printerQueue);
  document.getElementById('p-count').textContent=printerQueue.length;
  document.getElementById('p-printed').textContent=printedCount;
  document.getElementById('p-front').textContent=printerQueue.length>0?printerQueue[0].split('.')[0]:'—';
}

// ── SCENE 2: HOT POTATO ───────────────────────────────────────
let hpPlayers=[], hpActive=false, hpRound=0;
const playerEmojis=['👦','👧','🧑','👨','👩','🧒','👴','👵','🧔','👱'];

function hpStart() {
  const names = document.getElementById('hp-names').value.split(',').map(n=>n.trim()).filter(Boolean);
  if (names.length<2){alert('Minimal 2 pemain!');return;}
  hpPlayers = names.slice(0,8).map((n,i)=>({name:n,emoji:playerEmojis[i%playerEmojis.length],active:true}));
  hpActive=true; hpRound=0;
  document.getElementById('hp-step-btn').disabled=false;
  document.getElementById('hp-winner').style.display='none';
  document.getElementById('hp-status').textContent='Permainan dimulai!';
  document.getElementById('hp-log').innerHTML='';
  addLog('hp-log',`${hpPlayers.length} pemain bergabung`,'info');
  hpRender();
}
function hpStep() {
  if (!hpActive) return;
  const num = parseInt(document.getElementById('hp-num').value)||7;
  const active = hpPlayers.filter(p=>p.active);
  if (active.length<=1) return;
  hpRound++;
  let q=[...active];
  for(let i=0;i<num;i++) q.push(q.shift());
  const elim=q.shift(); elim.active=false;
  hpPlayers=hpPlayers.map(p=>p.name===elim.name?{...p,active:false}:p);
  addLog('hp-log',`Ronde ${hpRound}: ${elim.name} tersingkir! (${num}x oper)`,'deq');
  const remaining=hpPlayers.filter(p=>p.active);
  if (remaining.length===1) {
    hpActive=false; document.getElementById('hp-step-btn').disabled=true;
    document.getElementById('hp-winner').style.display='block';
    document.getElementById('hp-winner-name').textContent=remaining[0].name;
    document.getElementById('hp-status').textContent='';
    addLog('hp-log',`🏆 ${remaining[0].name} menang!`,'info');
  } else {
    document.getElementById('hp-status').textContent=`Sisa: ${remaining.length} pemain`;
  }
  hpRender(q[0]?.name);
}
function hpRender(hotHolder) {
  const ring=document.getElementById('potato-ring'); ring.innerHTML='';
  const r=105,cx=140,cy=140;
  hpPlayers.forEach((p,i)=>{
    const ang=(2*Math.PI*i/hpPlayers.length)-Math.PI/2;
    const x=cx+r*Math.cos(ang), y=cy+r*Math.sin(ang);
    const d=document.createElement('div');
    d.className='potato-player'+(p.active?''  :' eliminated')+(p.name===hotHolder?' has-potato':'');
    d.style.left=x+'px'; d.style.top=y+'px';
    d.innerHTML=`<div class="emoji">${p.active?p.emoji:'💀'}</div><div class="p-name">${p.name}</div>`;
    ring.appendChild(d);
  });
  renderQueue('hot-queue', hpPlayers.filter(p=>p.active).map(p=>({label:p.emoji,sub:p.name.substring(0,5),highlight:p.name===hotHolder})));
}
function hpReset() {
  hpActive=false; hpPlayers=[]; hpRound=0;
  document.getElementById('hp-step-btn').disabled=true;
  document.getElementById('hp-winner').style.display='none';
  document.getElementById('potato-ring').innerHTML='';
  document.getElementById('hp-status').textContent='Siap bermain!';
  renderQueue('hot-queue',[]);
  document.getElementById('hp-log').innerHTML='';
}

// ── SCENE 3: HOSPITAL ─────────────────────────────────────────
let rsQueues=[[],[],[],[]], rsServed=0, rsCounter=0;
const prioColors=['#ff4466','#ff8844','#ffcc44','#44aaff'];
const prioLabels=['🔴 Kritis','🟠 Darurat','🟡 Menengah','🔵 Ringan'];
const prioEmojis=['🚨','⚠️','😐','😊'];
const rsNames=['Budi','Ani','Citra','Dedi','Eka','Fajar','Gita','Hani'];

function rsEnqueue() {
  let name=document.getElementById('rs-name').value.trim();
  const prio=parseInt(document.getElementById('rs-priority').value);
  if (!name) name=rsNames[rsCounter%8];
  rsCounter++;
  rsQueues[prio].push({name,prio,id:rsCounter});
  document.getElementById('rs-name').value='';
  rsRenderLanes(); updateRSStats();
  addLog('rs-log',`enqueue(${name}, p=${prio}) → ${prioLabels[prio]}`,'enq');
}
function rsDequeue() {
  for(let p=0;p<4;p++){
    if(rsQueues[p].length>0){
      const pt=rsQueues[p].shift(); rsServed++;
      rsRenderLanes(); updateRSStats();
      const box=document.getElementById('rs-serving-box'); box.style.display='block';
      document.getElementById('rs-serving-name').textContent=pt.name;
      document.getElementById('rs-serving-name').style.color=prioColors[pt.prio];
      document.getElementById('rs-serving-prio').textContent=prioLabels[pt.prio];
      document.getElementById('rs-serving-prio').style.color=prioColors[pt.prio];
      addLog('rs-log',`dequeue() → Melayani ${pt.name} (${prioLabels[pt.prio]})`,'deq');
      return;
    }
  }
  addLog('rs-log','Semua antrian kosong!','err');
}
function rsRenderLanes() {
  for(let p=0;p<4;p++){
    const lane=document.getElementById(`pq-${p}`); lane.innerHTML='';
    if(rsQueues[p].length===0){
      lane.innerHTML='<span style="color:var(--text-muted);font-size:11px;font-family:var(--font-mono);">kosong</span>';
    } else {
      rsQueues[p].forEach((pt,i)=>{
        const chip=document.createElement('div'); chip.className='patient-chip';
        chip.style.borderColor=i===0?prioColors[p]:'var(--border)';
        if(i===0){const [r,g,b]=[parseInt(prioColors[p].slice(1,3),16),parseInt(prioColors[p].slice(3,5),16),parseInt(prioColors[p].slice(5,7),16)]; chip.style.background=`rgba(${r},${g},${b},0.15)`;}
        chip.innerHTML=`${prioEmojis[p]} ${pt.name}`;
        lane.appendChild(chip);
      });
    }
  }
}
function updateRSStats() {
  document.getElementById('rs-total').textContent=rsQueues.reduce((s,q)=>s+q.length,0);
  document.getElementById('rs-served').textContent=rsServed;
}
function rsReset() {
  rsQueues=[[],[],[],[]]; rsServed=0; rsCounter=0;
  rsRenderLanes(); updateRSStats();
  document.getElementById('rs-serving-box').style.display='none';
  document.getElementById('rs-log').innerHTML='';
  addLog('rs-log','Klinik direset.','info');
}

// ── SCENE 4: BFS ──────────────────────────────────────────────
const bfsGraph={A:['B','C'],B:['A','D','E'],C:['A','F'],D:['B'],E:['B','G'],F:['C','G'],G:['E','F']};
const nodePos={A:[200,60],B:[100,150],C:[300,150],D:[50,250],E:[150,250],F:[300,250],G:[225,330]};
let bfsVisited=new Set(),bfsQueue=[],bfsOrder=[],bfsRunning=false,bfsLevelMap={};

function bfsStart() {
  bfsVisited=new Set(); bfsQueue=[]; bfsOrder=[]; bfsLevelMap={};
  const start=document.getElementById('bfs-start').value;
  bfsQueue.push(start); bfsVisited.add(start); bfsLevelMap[start]=0;
  bfsRunning=true; document.getElementById('bfs-step-btn').disabled=false;
  document.getElementById('bfs-log').innerHTML='';
  addLog('bfs-log',`BFS dimulai dari node ${start}`,'info');
  addLog('bfs-log',`enqueue(${start})`,'enq');
  renderQueue('bfs-queue',bfsQueue.map(n=>({label:n})));
  bfsDrawGraph(); document.getElementById('bfs-order').textContent='—';
  document.getElementById('bfs-visited-count').textContent='0';
  document.getElementById('bfs-level').textContent='0';
  document.getElementById('bfs-step-info').textContent=`Queue: [${start}] — Tekan Step`;
}
function bfsStep() {
  if (!bfsRunning||bfsQueue.length===0){
    addLog('bfs-log',`BFS selesai! Urutan: ${bfsOrder.join(' → ')}`,'info');
    bfsRunning=false; document.getElementById('bfs-step-btn').disabled=true; return;
  }
  const node=bfsQueue.shift(); bfsOrder.push(node);
  addLog('bfs-log',`dequeue() → proses ${node} (L${bfsLevelMap[node]})`,'deq');
  (bfsGraph[node]||[]).forEach(nb=>{
    if(!bfsVisited.has(nb)){
      bfsVisited.add(nb); bfsLevelMap[nb]=(bfsLevelMap[node]||0)+1;
      bfsQueue.push(nb); addLog('bfs-log',`enqueue(${nb})`,'enq');
    }
  });
  document.getElementById('bfs-order').textContent=bfsOrder.join(' → ');
  document.getElementById('bfs-visited-count').textContent=bfsOrder.length;
  document.getElementById('bfs-level').textContent=bfsLevelMap[node]||0;
  document.getElementById('bfs-step-info').textContent=`Memproses ${node} (L${bfsLevelMap[node]||0}). Queue: [${bfsQueue.join(', ')}]`;
  renderQueue('bfs-queue',bfsQueue.map(n=>({label:n})));
  bfsDrawGraph(node);
  if(bfsQueue.length===0) setTimeout(()=>{addLog('bfs-log',`BFS selesai! Urutan: ${bfsOrder.join(' → ')}`,'info'); bfsRunning=false; document.getElementById('bfs-step-btn').disabled=true;},100);
}
function bfsDrawGraph(current) {
  const canvas=document.getElementById('bfs-canvas');
  const w=canvas.offsetWidth||400; canvas.width=w; canvas.height=300;
  const ctx=canvas.getContext('2d');
  const sx=w/380, sy=300/390;
  ctx.clearRect(0,0,w,300);
  Object.entries(bfsGraph).forEach(([f,ts])=>ts.forEach(t=>{
    if(f<t){
      const [fx,fy]=nodePos[f],[tx,ty]=nodePos[t];
      ctx.beginPath(); ctx.moveTo(fx*sx+20,fy*sy+10); ctx.lineTo(tx*sx+20,ty*sy+10);
      const bv=bfsOrder.includes(f)&&bfsOrder.includes(t);
      ctx.strokeStyle=bv?'rgba(124,108,252,0.6)':'rgba(60,60,80,0.8)';
      ctx.lineWidth=bv?2.5:1.5; ctx.stroke();
    }
  }));
  Object.entries(nodePos).forEach(([n,[x,y]])=>{
    const px=x*sx+20,py=y*sy+10;
    const vis=bfsOrder.includes(n),inQ=bfsQueue.includes(n),cur=n===current;
    ctx.beginPath(); ctx.arc(px,py,22,0,Math.PI*2);
    ctx.fillStyle=cur?'#fcda6c33':vis?'#7c6cfc33':inQ?'#6cfcda22':'#1e1e30'; ctx.fill();
    ctx.strokeStyle=cur?'#fcda6c':vis?'#7c6cfc':inQ?'#6cfcda':'#2a2a3e';
    ctx.lineWidth=cur?3:vis?2.5:1.5; ctx.stroke();
    ctx.fillStyle=cur?'#fcda6c':vis?'#c0b8ff':inQ?'#6cfcda':'#7878a0';
    ctx.font='bold 15px monospace'; ctx.textAlign='center'; ctx.textBaseline='middle';
    ctx.fillText(n,px,py);
    if(bfsLevelMap[n]!==undefined){ctx.fillStyle='rgba(120,120,160,0.8)';ctx.font='10px monospace';ctx.fillText(`L${bfsLevelMap[n]}`,px,py+30);}
  });
}
function bfsReset() {
  bfsVisited=new Set(); bfsQueue=[]; bfsOrder=[]; bfsLevelMap={}; bfsRunning=false;
  document.getElementById('bfs-step-btn').disabled=true;
  document.getElementById('bfs-order').textContent='—';
  document.getElementById('bfs-visited-count').textContent='0';
  document.getElementById('bfs-level').textContent='0';
  document.getElementById('bfs-step-info').textContent='Tekan "Mulai BFS" untuk memulai traversal';
  renderQueue('bfs-queue',[]);
  document.getElementById('bfs-log').innerHTML='';
  bfsDrawGraph();
}
window.addEventListener('resize',()=>{if(document.getElementById('scene3').classList.contains('active')) bfsDrawGraph();});

// ── SCENE 5: AIRPORT ──────────────────────────────────────────
let apTimer=null, apState=null;

function apBuildGrid(n) {
  const g=document.getElementById('ap-agents-grid');
  g.innerHTML=''; g.style.gridTemplateColumns=`repeat(${n},1fr)`;
  for(let i=0;i<n;i++){
    const d=document.createElement('div'); d.className='agent-box'; d.id=`agent-${i}`;
    d.innerHTML=`<div class="agent-emoji">🧑‍💼</div><div class="agent-name">Agen ${i+1}</div><div class="agent-serving" id="agent-serving-${i}">—</div>`;
    g.appendChild(d);
  }
}
function apStart() {
  if(apTimer){clearInterval(apTimer);apTimer=null;}
  const numAgents=parseInt(document.getElementById('ap-agents').value);
  const duration=parseInt(document.getElementById('ap-duration').value);
  const serviceTime=parseInt(document.getElementById('ap-service').value);
  const betweenTime=parseInt(document.getElementById('ap-between').value);
  apBuildGrid(numAgents);
  apState={curTime:0,duration,serviceTime,betweenTime,numAgents,queue:[],
    agents:Array(numAgents).fill(null).map(()=>({busy:false,finishAt:0,serving:null})),
    totalArrival:0,totalServed:0,totalWait:0,maxQueue:0,counter:0};
  document.getElementById('ap-result-box').style.display='none';
  document.getElementById('ap-log').innerHTML='';
  document.getElementById('ap-start-btn').disabled=true;
  addLog('ap-log',`Simulasi dimulai: ${numAgents} agen, ${duration} menit`,'info');
  const speed=parseInt(document.getElementById('ap-speed').value);
  apTimer=setInterval(()=>{apTick(); if(apState.curTime>=apState.duration){clearInterval(apTimer);apTimer=null;apFinish();}},speed);
}
function apTick() {
  const s=apState; s.curTime++;
  if(Math.random()<1/s.betweenTime){
    s.counter++; const p={id:s.counter,name:`P${s.counter}`,arriveAt:s.curTime};
    s.queue.push(p); s.totalArrival++;
    if(s.queue.length>s.maxQueue) s.maxQueue=s.queue.length;
    if(s.totalArrival<=5||s.queue.length<=3) addLog('ap-log',`${p.name} tiba (t=${s.curTime})`,'enq');
  }
  s.agents.forEach((ag,i)=>{
    if(!ag.busy&&s.queue.length>0){
      const p=s.queue.shift(); ag.busy=true; ag.serving=p; ag.finishAt=s.curTime+s.serviceTime;
      const w=s.curTime-p.arriveAt; s.totalWait+=w;
      document.getElementById(`agent-${i}`).classList.add('busy');
      document.getElementById(`agent-serving-${i}`).textContent=p.name;
    }
  });
  s.agents.forEach((ag,i)=>{
    if(ag.busy&&s.curTime>=ag.finishAt){
      s.totalServed++; ag.busy=false; ag.serving=null;
      document.getElementById(`agent-${i}`).classList.remove('busy');
      document.getElementById(`agent-serving-${i}`).textContent='—';
    }
  });
  document.getElementById('ap-progress').style.width=(s.curTime/s.duration*100)+'%';
  document.getElementById('ap-time-label').textContent=`Waktu: ${s.curTime} / ${s.duration} menit`;
  document.getElementById('ap-total-arr').textContent=s.totalArrival;
  document.getElementById('ap-total-served').textContent=s.totalServed;
  document.getElementById('ap-avg-wait').textContent=s.totalServed>0?(s.totalWait/s.totalServed).toFixed(1):'—';
  document.getElementById('ap-max-q').textContent=s.maxQueue;
  // Render queue (max 8 shown)
  const qEl=document.getElementById('ap-queue');
  qEl.innerHTML='';
  const front=document.createElement('span');front.className='label-front';front.textContent='← FRONT';
  const rear=document.createElement('span');rear.className='label-rear';rear.textContent='REAR →';
  if(s.queue.length===0){
    const e=document.createElement('span');e.className='empty-label';e.textContent='Antrian kosong';qEl.appendChild(e);
  } else {
    s.queue.slice(0,8).forEach((p,i)=>{
      if(i>0){const a=document.createElement('span');a.className='arrow';a.textContent='→';qEl.appendChild(a);}
      const nd=document.createElement('div');nd.className='q-node'+(i===0?' front-node':'');
      nd.innerHTML=`<span>${p.name}</span><span class="node-idx">t=${p.arriveAt}</span>`;qEl.appendChild(nd);
    });
    if(s.queue.length>8){const m=document.createElement('span');m.className='arrow';m.style.color='var(--accent2)';m.textContent=`+${s.queue.length-8}`;qEl.appendChild(m);}
  }
  qEl.appendChild(front);qEl.appendChild(rear);
}
function apFinish() {
  const s=apState;
  const avg=s.totalServed>0?(s.totalWait/s.totalServed).toFixed(2):'0';
  document.getElementById('ap-start-btn').disabled=false;
  document.getElementById('ap-result-box').style.display='block';
  const ok=parseFloat(avg)<5;
  document.getElementById('ap-result-text').innerHTML=`
    <div>Agen: <strong style="color:var(--accent)">${s.numAgents}</strong></div>
    <div>Total tiba: <strong>${s.totalArrival}</strong></div>
    <div>Dilayani: <strong>${s.totalServed}</strong></div>
    <div>Avg wait: <strong style="color:${ok?'var(--accent3)':'var(--accent2)'}">${avg} menit</strong></div>
    <div>Max queue: <strong>${s.maxQueue}</strong></div>
    <div style="margin-top:8px;color:${ok?'var(--accent3)':'var(--accent2)'};font-weight:700;">${ok?'✓ Efisien!':'⚠ Tambah agen!'}</div>`;
  addLog('ap-log',`Selesai! Avg wait: ${avg} menit`,'info');
}
function apReset() {
  if(apTimer){clearInterval(apTimer);apTimer=null;}
  apState=null;
  document.getElementById('ap-progress').style.width='0%';
  document.getElementById('ap-time-label').textContent='Waktu: 0 / 60 menit';
  ['ap-total-arr','ap-total-served','ap-max-q'].forEach(id=>document.getElementById(id).textContent='0');
  document.getElementById('ap-avg-wait').textContent='—';
  document.getElementById('ap-result-box').style.display='none';
  document.getElementById('ap-start-btn').disabled=false;
  document.getElementById('ap-log').innerHTML='';
  apBuildGrid(parseInt(document.getElementById('ap-agents').value));
  const qEl=document.getElementById('ap-queue');qEl.innerHTML='';
  const e=document.createElement('span');e.className='empty-label';e.textContent='Antrian kosong';qEl.appendChild(e);
  const f=document.createElement('span');f.className='label-front';f.textContent='← FRONT';
  const r=document.createElement('span');r.className='label-rear';r.textContent='REAR →';
  qEl.appendChild(f);qEl.appendChild(r);
}

// ── INIT ──────────────────────────────────────────────────────
updatePrinterUI();
rsRenderLanes();
apBuildGrid(2);
setTimeout(()=>bfsDrawGraph(),100);
</script>
</body>
</html>"""


def main():
    """Buat file HTML sementara lalu buka di browser default."""

    print("=" * 55)
    print("  Queue Explorer — Visualisasi Interaktif")
    print("  5 Kasus Implementasi Queue")
    print("=" * 55)

    # Tulis HTML ke file sementara
    tmp = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".html",
        delete=False,
        encoding="utf-8",
        prefix="queue_explorer_"
    )
    tmp.write(HTML_CONTENT)
    tmp.close()

    html_path = tmp.name
    # Konversi path ke URL yang bisa dibuka browser
    url = "file:///" + html_path.replace("\\", "/") if sys.platform == "win32" else f"file://{html_path}"

    print(f"\n✓ File HTML dibuat: {html_path}")
    print(f"✓ Membuka browser...")
    print("\nFitur yang tersedia:")
    print("  [1] Printer Queue   — enqueue/dequeue dokumen")
    print("  [2] Hot Potato      — eliminasi pemain melingkar")
    print("  [3] Antrian RS      — priority queue 4 level")
    print("  [4] BFS Graph       — traversal step-by-step")
    print("  [5] Loket Bandara   — simulasi real-time")
    print("\nTutup terminal ini untuk menghentikan program.")
    print("File HTML tersimpan di:", html_path)

    webbrowser.open(url)

    # Jaga agar script tidak langsung exit (opsional)
    try:
        input("\nTekan Enter untuk keluar dan hapus file sementara...")
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        try:
            os.unlink(html_path)
            print("✓ File sementara dihapus.")
        except OSError:
            pass


if __name__ == "__main__":
    main()
