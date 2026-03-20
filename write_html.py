
# Writes the new index.html — run with: py write_html.py
OUT = 'frontend/index.html'

PART1 = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MindGuard — Depression Risk Check</title>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
<style>
:root {
  --teal:       #0097a7;
  --teal-light: #e0f7fa;
  --teal-mid:   #b2ebf2;
  --teal-dark:  #006978;
  --green:      #43c59e;
  --amber:      #ffb347;
  --red:        #ff6b6b;
  --bg:         #f4fafc;
  --white:      #ffffff;
  --border:     #d8eef3;
  --text:       #1a3a42;
  --text-mid:   #4a7a87;
  --text-soft:  #8fbfcc;
  --shadow-sm:  0 2px 14px rgba(0,151,167,0.09);
  --shadow-md:  0 6px 28px rgba(0,151,167,0.15);
  --shadow-lg:  0 14px 48px rgba(0,151,167,0.22);
  --radius:     16px;
  --radius-sm:  10px;
  --font:       'Nunito', sans-serif;
  --body:       'Lato', sans-serif;
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body { font-family: var(--body); background: var(--bg); color: var(--text); min-height: 100vh; }

/* TOPBAR */
.topbar { background: var(--white); border-bottom: 1.5px solid var(--border); height: 60px; padding: 0 24px; display: flex; align-items: center; justify-content: space-between; position: sticky; top: 0; z-index: 500; box-shadow: var(--shadow-sm); }
.brand { display: flex; align-items: center; gap: 10px; text-decoration: none; }
.brand-ico { width: 36px; height: 36px; border-radius: 9px; background: linear-gradient(135deg, var(--teal), #00bcd4); display: flex; align-items: center; justify-content: center; font-size: 18px; box-shadow: 0 3px 10px rgba(0,151,167,.3); }
.brand-name { font-family: var(--font); font-size: 18px; font-weight: 900; color: var(--text); }
.brand-name span { color: var(--teal); }
.topbar-pill { background: var(--teal-light); color: var(--teal-dark); font-family: var(--font); font-size: 12px; font-weight: 700; padding: 5px 14px; border-radius: 100px; }

/* PAGE */
.page { max-width: 700px; margin: 0 auto; padding: 32px 18px 80px; }

/* HERO */
.hero { text-align: center; padding: 0 0 28px; animation: fadeUp .6s ease both; }
.hero-icon { font-size: 46px; display: block; margin-bottom: 10px; animation: bob 3s ease infinite; }
.hero h1 { font-family: var(--font); font-size: clamp(20px,4vw,30px); font-weight: 900; color: var(--text); line-height: 1.2; margin-bottom: 8px; }
.hero h1 em { font-style: normal; color: var(--teal); }
.hero p { font-size: 14px; color: var(--text-mid); max-width: 440px; margin: 0 auto 16px; line-height: 1.7; }
.hero-pills { display: flex; justify-content: center; flex-wrap: wrap; gap: 7px; }
.pill { background: var(--white); border: 1.5px solid var(--border); color: var(--text-mid); font-family: var(--font); font-size: 11px; font-weight: 700; padding: 4px 12px; border-radius: 100px; }

/* PROGRESS */
.prog-wrap { background: var(--white); border: 1.5px solid var(--border); border-radius: var(--radius); padding: 16px 18px; margin-bottom: 22px; box-shadow: var(--shadow-sm); }
.steps { display: flex; align-items: flex-start; }
.step { display: flex; flex-direction: column; align-items: center; flex: 1; position: relative; }
.step:not(:last-child)::after { content: ''; position: absolute; top: 15px; left: 55%; right: -55%; height: 2px; background: var(--border); z-index: 0; transition: background .4s; }
.step.done:not(:last-child)::after { background: var(--teal); }
.step-dot { width: 30px; height: 30px; border-radius: 50%; background: var(--bg); border: 2px solid var(--border); display: flex; align-items: center; justify-content: center; font-family: var(--font); font-size: 12px; font-weight: 800; color: var(--text-soft); z-index: 1; position: relative; transition: all .3s; }
.step.active .step-dot { background: var(--teal); border-color: var(--teal); color: #fff; box-shadow: 0 0 0 4px rgba(0,151,167,.15); }
.step.done   .step-dot { background: var(--green); border-color: var(--green); color: #fff; }
.step-name { font-family: var(--font); font-size: 10px; font-weight: 700; color: var(--text-soft); margin-top: 5px; text-align: center; transition: color .3s; }
.step.active .step-name { color: var(--teal); }
.step.done   .step-name { color: var(--green); }

/* SCREENS */
.screen { display: none; }
.screen.active { display: block; animation: slideIn .38s cubic-bezier(.25,.8,.25,1) both; }

/* CARD */
.card { background: var(--white); border: 1.5px solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow-sm); overflow: hidden; }
.card-head { padding: 18px 22px; border-bottom: 1.5px solid var(--border); display: flex; align-items: center; gap: 12px; background: linear-gradient(135deg, #f8feff, var(--white)); }
.head-badge { width: 42px; height: 42px; border-radius: 12px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; font-size: 20px; }
.badge-teal  { background: var(--teal-light); }
.badge-amber { background: #fff8ec; }
.badge-green { background: #eafaf5; }
.card-head-info h3 { font-family: var(--font); font-size: 15px; font-weight: 900; color: var(--text); margin-bottom: 2px; }
.card-head-info p  { font-size: 12px; color: var(--text-mid); }
.card-body { padding: 24px 22px; }

/* FORM FIELDS */
.fgrid { display: grid; gap: 14px; margin-bottom: 20px; }
.fg3 { grid-template-columns: repeat(3,1fr); }
.field { display: flex; flex-direction: column; gap: 6px; }
.field label { font-family: var(--font); font-size: 12px; font-weight: 800; color: var(--text-mid); text-transform: uppercase; letter-spacing: .4px; }
.field select { background: var(--bg); border: 1.5px solid var(--border); border-radius: var(--radius-sm); color: var(--text); font-family: var(--body); font-size: 14px; padding: 10px 34px 10px 13px; outline: none; cursor: pointer; -webkit-appearance: none; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%234a7a87' stroke-width='1.6' fill='none' stroke-linecap='round'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 12px center; transition: border-color .2s, box-shadow .2s; }
.field select:focus { border-color: var(--teal); box-shadow: 0 0 0 3px rgba(0,151,167,.1); background-color: var(--white); }

/* ANON TOGGLE */
.anon-box { display: flex; align-items: center; justify-content: space-between; background: var(--teal-light); border: 2px solid var(--teal-mid); border-radius: var(--radius-sm); padding: 14px 16px; cursor: pointer; transition: all .25s; user-select: none; }
.anon-box:hover { border-color: var(--teal); }
.anon-box.on { border-color: var(--teal); background: #e8fbfd; box-shadow: 0 0 0 3px rgba(0,151,167,.1); }
.anon-left { display: flex; align-items: center; gap: 12px; }
.anon-emoji { font-size: 22px; }
.anon-ttl { font-family: var(--font); font-size: 13px; font-weight: 800; color: var(--text); }
.anon-sub { font-size: 11px; color: var(--text-mid); margin-top: 1px; }
.toggle { width: 44px; height: 24px; background: #c5dde3; border-radius: 100px; position: relative; transition: background .3s; flex-shrink: 0; }
.anon-box.on .toggle { background: var(--teal); }
.toggle-knob { position: absolute; top: 3px; left: 3px; width: 18px; height: 18px; background: #fff; border-radius: 50%; box-shadow: 0 1px 5px rgba(0,0,0,.2); transition: transform .28s cubic-bezier(.34,1.56,.64,1); }
.anon-box.on .toggle-knob { transform: translateX(20px); }

/* SLIDERS */
.slider-section { padding: 18px 0; border-bottom: 1px solid var(--border); }
.slider-section:first-child { padding-top: 0; }
.slider-section:last-child  { border-bottom: none; padding-bottom: 0; }
.slider-top { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; }
.slider-info-lbl { font-family: var(--font); font-size: 13px; font-weight: 800; color: var(--text); }
.slider-info-sub { font-size: 11px; color: var(--text-soft); margin-top: 2px; }
.slider-num { font-family: var(--font); font-size: 22px; font-weight: 900; color: var(--teal); line-height: 1; }
input[type="range"] { -webkit-appearance: none; width: 100%; height: 5px; border-radius: 3px; background: linear-gradient(to right, var(--teal) var(--pct,50%), var(--border) var(--pct,50%)); outline: none; cursor: pointer; display: block; }
input[type="range"]::-webkit-slider-thumb { -webkit-appearance: none; width: 22px; height: 22px; border-radius: 50%; background: var(--teal); border: 3px solid white; box-shadow: 0 2px 8px rgba(0,151,167,.4); cursor: pointer; transition: transform .15s; }
input[type="range"]::-webkit-slider-thumb:hover { transform: scale(1.18); }
.slider-ends { display: flex; justify-content: space-between; font-family: var(--font); font-size: 10px; font-weight: 700; color: var(--text-soft); margin-top: 6px; }

/* DRUG SECTION */
.drug-notice { background: var(--teal-light); border-radius: var(--radius-sm); padding: 11px 14px; font-family: var(--font); font-size: 13px; font-weight: 700; color: var(--teal-dark); margin-bottom: 20px; display: flex; align-items: center; gap: 8px; }
.empty-state { text-align: center; padding: 36px 16px; color: var(--text-soft); }
.empty-state .empty-ico { font-size: 42px; display: block; margin-bottom: 10px; }
.empty-state .empty-ttl { font-family: var(--font); font-weight: 700; font-size: 14px; color: var(--text-mid); margin-bottom: 4px; }
.empty-state .empty-sub { font-size: 12px; }
.drug-entry { display: flex; align-items: center; gap: 12px; background: var(--white); border: 1.5px solid var(--border); border-radius: var(--radius-sm); padding: 13px 14px; margin-bottom: 9px; transition: border-color .2s; animation: slideIn .3s ease both; }
.drug-entry:hover { border-color: var(--teal-mid); }
.entry-icon { width: 40px; height: 40px; border-radius: 11px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; font-size: 19px; }
.icon-common       { background: var(--teal-light); }
.icon-prescription { background: #fff8ec; }
.icon-highrisk     { background: #fff0f0; }
.entry-info { flex: 1; min-width: 0; }
.entry-name { font-family: var(--font); font-size: 14px; font-weight: 800; color: var(--text); margin-bottom: 5px; }
.entry-tags { display: flex; gap: 6px; flex-wrap: wrap; }
.etag { font-family: var(--font); font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 100px; }
.etag-when { background: var(--teal-light); color: var(--teal-dark); }
.etag-freq { background: #fff8ec; color: #8a5c00; }
.etag-risk { background: #fff0f0; color: #c0392b; }
.entry-del { background: none; border: none; cursor: pointer; color: var(--text-soft); font-size: 16px; width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; transition: background .2s, color .2s; }
.entry-del:hover { background: #fff0f0; color: var(--red); }
.btn-add-drug { width: 100%; padding: 14px 20px; margin-top: 4px; background: var(--white); border: 2px dashed var(--teal-mid); border-radius: var(--radius-sm); font-family: var(--font); font-size: 14px; font-weight: 800; color: var(--teal); cursor: pointer; transition: all .22s; display: flex; align-items: center; justify-content: center; gap: 9px; }
.btn-add-drug:hover { background: var(--teal-light); border-color: var(--teal); border-style: solid; }

/* BUTTONS */
.btn-row { display: flex; gap: 10px; margin-top: 24px; }
.btn { padding: 14px 20px; border-radius: var(--radius-sm); font-family: var(--font); font-size: 14px; font-weight: 800; cursor: pointer; border: none; transition: all .2s; display: flex; align-items: center; justify-content: center; gap: 7px; }
.btn-secondary { background: var(--white); border: 2px solid var(--border); color: var(--text-mid); min-width: 110px; }
.btn-secondary:hover { border-color: var(--teal); color: var(--teal); }
.btn-primary { flex: 1; background: linear-gradient(135deg, var(--teal), #00bcd4); color: #fff; box-shadow: 0 4px 16px rgba(0,151,167,.3); }
.btn-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,151,167,.4); }
.btn-primary:active { transform: translateY(0); }
.btn-primary.busy { opacity: .75; pointer-events: none; }
.spinner { width: 17px; height: 17px; border: 2.5px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .7s linear infinite; display: none; }

/* MODAL */
.modal-overlay { display: none; position: fixed; inset: 0; background: rgba(10,40,50,.5); z-index: 999; align-items: center; justify-content: center; padding: 20px; backdrop-filter: blur(2px); }
.modal-overlay.open { display: flex; }
.modal-box { background: var(--white); border-radius: var(--radius); width: 100%; max-width: 460px; box-shadow: var(--shadow-lg); overflow: hidden; animation: popUp .32s cubic-bezier(.34,1.56,.64,1) both; }
.modal-head { background: linear-gradient(135deg, var(--teal), #00bcd4); padding: 20px 22px; display: flex; align-items: center; justify-content: space-between; }
.modal-head-info h4 { font-family: var(--font); font-size: 16px; font-weight: 900; color: #fff; margin-bottom: 2px; }
.modal-head-info p  { font-size: 12px; color: rgba(255,255,255,.8); }
.modal-close { background: rgba(255,255,255,.2); border: none; color: #fff; width: 30px; height: 30px; border-radius: 50%; cursor: pointer; font-size: 15px; display: flex; align-items: center; justify-content: center; transition: background .2s; }
.modal-close:hover { background: rgba(255,255,255,.35); }
.modal-body { padding: 22px; }
.modal-label { font-family: var(--font); font-size: 12px; font-weight: 800; color: var(--text-mid); text-transform: uppercase; letter-spacing: .4px; display: block; margin-bottom: 7px; }
.modal-select { width: 100%; background: var(--bg); border: 1.5px solid var(--border); border-radius: var(--radius-sm); color: var(--text); font-family: var(--body); font-size: 14px; padding: 10px 34px 10px 13px; outline: none; cursor: pointer; -webkit-appearance: none; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%234a7a87' stroke-width='1.6' fill='none' stroke-linecap='round'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 12px center; transition: border-color .2s; margin-bottom: 8px; }
.modal-select:focus { border-color: var(--teal); box-shadow: 0 0 0 3px rgba(0,151,167,.1); }
.drug-desc-pill { display: none; background: var(--teal-light); border-radius: 8px; padding: 8px 12px; font-size: 12px; color: var(--teal-dark); font-family: var(--font); font-weight: 600; margin-bottom: 18px; }
.drug-desc-pill.show { display: block; }
.chip-label { font-family: var(--font); font-size: 12px; font-weight: 800; color: var(--text-mid); text-transform: uppercase; letter-spacing: .4px; display: block; margin-bottom: 8px; margin-top: 16px; }
.chip-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; margin-bottom: 4px; }
.chip-grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 7px; margin-bottom: 4px; }
.chip { display: flex; align-items: center; justify-content: center; padding: 10px 8px; border: 1.5px solid var(--border); border-radius: var(--radius-sm); cursor: pointer; font-family: var(--font); font-size: 12px; font-weight: 700; color: var(--text-mid); background: var(--bg); transition: all .18s; user-select: none; text-align: center; }
.chip:hover { border-color: var(--teal); color: var(--teal); background: var(--teal-light); }
.chip.sel { border-color: var(--teal); background: var(--teal-light); color: var(--teal-dark); }
.chip input { display: none; }
.modal-err { display: none; background: #fff0f0; border: 1.5px solid #ffb3b3; border-radius: 8px; padding: 10px 13px; font-family: var(--font); font-size: 12px; font-weight: 700; color: #c0392b; margin: 12px 0; }
.modal-err.show { display: block; }
.modal-btn-row { display: flex; gap: 10px; margin-top: 16px; }
.modal-cancel { flex: 1; padding: 12px; background: var(--white); border: 2px solid var(--border); border-radius: var(--radius-sm); font-family: var(--font); font-size: 14px; font-weight: 800; color: var(--text-mid); cursor: pointer; transition: all .2s; }
.modal-cancel:hover { border-color: var(--teal); color: var(--teal); }
.modal-confirm { flex: 2; padding: 12px; background: linear-gradient(135deg, var(--teal), #00bcd4); border: none; border-radius: var(--radius-sm); font-family: var(--font); font-size: 14px; font-weight: 800; color: #fff; cursor: pointer; box-shadow: 0 4px 14px rgba(0,151,167,.3); transition: all .2s; }
.modal-confirm:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(0,151,167,.4); }

/* RESULTS */
.result-hero { border-radius: var(--radius); padding: 30px 22px; text-align: center; color: #fff; margin-bottom: 16px; box-shadow: var(--shadow-lg); position: relative; overflow: hidden; }
.result-hero::before { content: ''; position: absolute; inset: 0; background: radial-gradient(circle at 70% 20%, rgba(255,255,255,.12), transparent 60%); }
.rh-low  { background: linear-gradient(135deg, #43c59e, #00897b); }
.rh-mod  { background: linear-gradient(135deg, #ffb347, #fb8c00); }
.rh-high { background: linear-gradient(135deg, #ff6b6b, #e53935); }
.rh-emoji { font-size: 48px; display: block; margin-bottom: 8px; animation: popIn .5s cubic-bezier(.34,1.56,.64,1) both; }
.rh-lbl   { font-family: var(--font); font-size: 11px; font-weight: 700; opacity: .8; text-transform: uppercase; letter-spacing: 2px; }
.rh-level { font-family: var(--font); font-size: 28px; font-weight: 900; letter-spacing: -.5px; margin: 2px 0; }
.rh-sub   { font-size: 13px; opacity: .85; margin-bottom: 14px; }
.gauge    { position: relative; width: 120px; height: 120px; margin: 0 auto 6px; }
.gauge svg { width: 120px; height: 120px; transform: rotate(-90deg); }
.g-bg   { fill: none; stroke: rgba(255,255,255,.2); stroke-width: 10; stroke-linecap: round; }
.g-fill { fill: none; stroke: #fff; stroke-width: 10; stroke-linecap: round; stroke-dasharray: 298; stroke-dashoffset: 298; transition: stroke-dashoffset 1.6s cubic-bezier(.4,0,.2,1); }
.gauge-center { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.gauge-num { font-family: var(--font); font-size: 30px; font-weight: 900; color: #fff; line-height: 1; }
.gauge-of  { font-size: 11px; color: rgba(255,255,255,.7); font-family: var(--font); font-weight: 600; }
.rh-bar { background: rgba(255,255,255,.2); border-radius: 100px; height: 6px; max-width: 220px; margin: 4px auto 0; overflow: hidden; }
.rh-bar-fill { height: 100%; border-radius: 100px; background: #fff; width: 0%; transition: width 1.3s cubic-bezier(.4,0,.2,1) .3s; }
.result-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
.data-card { background: var(--white); border: 1.5px solid var(--border); border-radius: var(--radius); padding: 18px 16px; box-shadow: var(--shadow-sm); }
.data-card-title { font-family: var(--font); font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: .8px; color: var(--text-soft); margin-bottom: 14px; }
.bar-row { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.bar-row:last-child { margin-bottom: 0; }
.bar-label { font-family: var(--font); font-size: 11px; font-weight: 700; color: var(--text-mid); width: 80px; flex-shrink: 0; }
.bar-track { flex: 1; height: 7px; background: var(--bg); border-radius: 4px; overflow: hidden; border: 1px solid var(--border); }
.bar-fill  { height: 100%; border-radius: 4px; width: 0%; transition: width 1.2s cubic-bezier(.4,0,.2,1) .5s; }
.bar-pct   { font-family: var(--font); font-size: 11px; font-weight: 800; color: var(--teal); width: 30px; text-align: right; }
.guide-card { background: var(--white); border: 1.5px solid var(--border); border-radius: var(--radius); padding: 20px 18px; margin-bottom: 14px; box-shadow: var(--shadow-sm); }
.guide-title { font-family: var(--font); font-size: 14px; font-weight: 900; color: var(--text); margin-bottom: 13px; }
.guide-list  { display: flex; flex-direction: column; gap: 8px; }
.guide-item  { display: flex; align-items: flex-start; gap: 10px; padding: 11px 13px; border-radius: var(--radius-sm); background: var(--bg); border: 1.5px solid var(--border); transition: transform .18s, border-color .18s; animation: fadeUp .4s ease both; }
.guide-item:hover { transform: translateX(4px); border-color: var(--teal); }
.guide-em   { font-size: 17px; flex-shrink: 0; line-height: 1.5; }
.guide-text { font-size: 13px; color: var(--text); font-family: var(--font); font-weight: 600; line-height: 1.5; }
.anon-bar { display: none; background: var(--teal-light); border: 1.5px solid var(--teal-mid); border-radius: var(--radius-sm); padding: 11px 14px; font-family: var(--font); font-size: 12px; color: var(--teal-dark); font-weight: 700; margin-bottom: 13px; align-items: center; gap: 8px; }
.anon-bar.show { display: flex; }
.note { background: #fffbee; border: 1.5px solid #ffd54f; border-radius: var(--radius-sm); padding: 12px 14px; display: flex; gap: 10px; font-size: 12px; color: #6b4f00; line-height: 1.6; margin-bottom: 14px; }
.btn-restart { width: 100%; padding: 13px; background: var(--white); border: 2px solid var(--border); border-radius: var(--radius-sm); font-family: var(--font); font-size: 14px; font-weight: 800; color: var(--text-mid); cursor: pointer; transition: all .2s; display: flex; align-items: center; justify-content: center; gap: 7px; }
.btn-restart:hover { border-color: var(--teal); color: var(--teal); }

@keyframes fadeUp  { from{opacity:0;transform:translateY(16px)} to{opacity:1;transform:translateY(0)} }
@keyframes slideIn { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
@keyframes popUp   { from{opacity:0;transform:scale(.88)} to{opacity:1;transform:scale(1)} }
@keyframes bob     { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-7px)} }
@keyframes popIn   { from{transform:scale(.5);opacity:0} to{transform:scale(1);opacity:1} }
@keyframes spin    { to{transform:rotate(360deg)} }

@media(max-width:580px){ .fg3{grid-template-columns:1fr 1fr} .result-row{grid-template-columns:1fr} .chip-grid-3{grid-template-columns:1fr 1fr} .topbar-pill{display:none} }
@media(max-width:380px){ .fg3{grid-template-columns:1fr} }
</style>
</head>
<body>

<nav class="topbar">
  <a class="brand" href="#"><div class="brand-ico">&#x1F9E0;</div><div class="brand-name">Mind<span>Guard</span></div></a>
  <div style="display:flex; gap:10px; align-items:center;">
    <a href="therapist.html" style="text-decoration:none; background:#0097a7; color:#fff; font-family:'Nunito',sans-serif; font-size:12px; font-weight:700; padding:6px 14px; border-radius:100px; box-shadow:0 2px 6px rgba(0,151,167,0.3);">&#x1F916; Talk to Dr. Maya</a>
    <div class="topbar-pill">&#x1F512; Private &amp; Secure</div>
  </div>
</nav>

<div class="page">
  <div class="hero">
    <span class="hero-icon">&#x1F33F;</span>
    <h1>Check Your <em>Mental Wellness</em><br>in Minutes</h1>
    <p>Answer a few simple questions. Our AI assesses your depression risk and gives personalised guidance — completely private.</p>
    <div class="hero-pills">
      <span class="pill">&#x1F916; XGBoost AI</span>
      <span class="pill">&#x1F52C; SHAP Explained</span>
      <span class="pill">&#x23F1; ~3 mins</span>
      <span class="pill">&#x1F648; Anonymous option</span>
    </div>
  </div>

  <div class="prog-wrap">
    <div class="steps">
      <div class="step active" id="st1"><div class="step-dot" id="sd1">1</div><div class="step-name">About You</div></div>
      <div class="step"        id="st2"><div class="step-dot" id="sd2">2</div><div class="step-name">Mind &amp; Mood</div></div>
      <div class="step"        id="st3"><div class="step-dot" id="sd3">3</div><div class="step-name">Substances</div></div>
      <div class="step"        id="st4"><div class="step-dot" id="sd4">4</div><div class="step-name">Results</div></div>
    </div>
  </div>

  <!-- SCREEN 1 -->
  <div id="screen-1" class="screen active">
    <div class="card">
      <div class="card-head"><div class="head-badge badge-teal">&#x1F464;</div><div class="card-head-info"><h3>Tell us a bit about yourself</h3><p>Basic info improves accuracy. Nothing is stored or sent anywhere.</p></div></div>
      <div class="card-body">
        <div class="fgrid fg3">
          <div class="field"><label>&#x1F382; Age Group</label><select id="Age"><option value="-0.95198">18 - 24</option><option value="-0.07854">25 - 34</option><option value="0.49788" selected>35 - 44</option><option value="1.09449">45 - 54</option><option value="1.82213">55 - 64</option><option value="2.59171">65+</option></select></div>
          <div class="field"><label>&#x26A7;&#xFE0F; Gender</label><select id="Gender"><option value="0.48246">Male</option><option value="-0.48246">Female</option><option value="0">Other</option></select></div>
          <div class="field"><label>&#x1F393; Education</label><select id="Education"><option value="-2.43591">Before 16</option><option value="-1.43719">Left at 17</option><option value="-1.22751">Left at 18</option><option value="-0.61113">Some college</option><option value="-0.05921" selected>University</option><option value="0.45468">Master's</option><option value="1.16365">Doctorate</option></select></div>
        </div>
        <div class="anon-box" id="anon-box" onclick="toggleAnon()">
          <div class="anon-left"><div class="anon-emoji">&#x1F512;</div><div><div class="anon-ttl">Enable Anonymous Mode</div><div class="anon-sub">Removes age, gender &amp; location — only habits analysed</div></div></div>
          <div class="toggle"><div class="toggle-knob"></div></div>
        </div>
        <div class="btn-row"><button class="btn btn-primary" onclick="goTo(2)">Continue &nbsp;&#x2192;</button></div>
      </div>
    </div>
  </div>

  <!-- SCREEN 2 -->
  <div id="screen-2" class="screen">
    <div class="card">
      <div class="card-head"><div class="head-badge badge-amber">&#x1F9EC;</div><div class="card-head-info"><h3>How do you feel in general?</h3><p>Move sliders honestly — no right or wrong answers here.</p></div></div>
      <div class="card-body">
        <div class="slider-section"><div class="slider-top"><div><div class="slider-info-lbl">&#x1F61F; Emotional Stability</div><div class="slider-info-sub">How often do you feel anxious or moody?</div></div><div class="slider-num" id="val-N">0.3</div></div><input type="range" id="Nscore" min="-3" max="3" step="0.1" value="0.31" oninput="syncSlider(this,'val-N')"><div class="slider-ends"><span>Very stable</span><span>Very neurotic</span></div></div>
        <div class="slider-section"><div class="slider-top"><div><div class="slider-info-lbl">&#x1F389; Extraversion</div><div class="slider-info-sub">Do you enjoy socialising?</div></div><div class="slider-num" id="val-E">-0.6</div></div><input type="range" id="Escore" min="-3" max="3" step="0.1" value="-0.57" oninput="syncSlider(this,'val-E')"><div class="slider-ends"><span>Introvert</span><span>Extravert</span></div></div>
        <div class="slider-section"><div class="slider-top"><div><div class="slider-info-lbl">&#x1F30D; Openness</div><div class="slider-info-sub">Do you enjoy new ideas and creative experiences?</div></div><div class="slider-num" id="val-O">-0.6</div></div><input type="range" id="Oscore" min="-3" max="3" step="0.1" value="-0.58" oninput="syncSlider(this,'val-O')"><div class="slider-ends"><span>Conventional</span><span>Very open</span></div></div>
        <div class="slider-section"><div class="slider-top"><div><div class="slider-info-lbl">&#x1F91D; Agreeableness</div><div class="slider-info-sub">Are you generally cooperative and trusting?</div></div><div class="slider-num" id="val-A">-0.9</div></div><input type="range" id="Ascore" min="-3" max="3" step="0.1" value="-0.91" oninput="syncSlider(this,'val-A')"><div class="slider-ends"><span>Challenging</span><span>Very agreeable</span></div></div>
        <div class="slider-section"><div class="slider-top"><div><div class="slider-info-lbl">&#x1F3AF; Conscientiousness</div><div class="slider-info-sub">Are you organised and goal-oriented?</div></div><div class="slider-num" id="val-C">0.0</div></div><input type="range" id="Cscore" min="-3" max="3" step="0.1" value="0" oninput="syncSlider(this,'val-C')"><div class="slider-ends"><span>Spontaneous</span><span>Very disciplined</span></div></div>
        <div class="slider-section"><div class="slider-top"><div><div class="slider-info-lbl">&#x26A1; Impulsiveness</div><div class="slider-info-sub">Do you act without thinking it through?</div></div><div class="slider-num" id="val-I">-0.2</div></div><input type="range" id="Impulsive" min="-3" max="3" step="0.1" value="-0.21" oninput="syncSlider(this,'val-I')"><div class="slider-ends"><span>Careful</span><span>Very impulsive</span></div></div>
        <div class="slider-section"><div class="slider-top"><div><div class="slider-info-lbl">&#x1F3A2; Sensation Seeking</div><div class="slider-info-sub">Do you seek thrilling experiences?</div></div><div class="slider-num" id="val-S">-1.2</div></div><input type="range" id="SS" min="-3" max="3" step="0.1" value="-1.18" oninput="syncSlider(this,'val-S')"><div class="slider-ends"><span>Cautious</span><span>Thrill seeker</span></div></div>
        <div class="btn-row"><button class="btn btn-secondary" onclick="goTo(1)">&#x2190; Back</button><button class="btn btn-primary" onclick="goTo(3)">Continue &#x2192;</button></div>
      </div>
    </div>
  </div>

  <!-- SCREEN 3 -->
  <div id="screen-3" class="screen">
    <div class="card">
      <div class="card-head"><div class="head-badge badge-green">&#x1F48A;</div><div class="card-head-info"><h3>Substance Use Patterns</h3><p>Only add substances you have actually used. Completely confidential.</p></div></div>
      <div class="card-body">
        <div class="drug-notice">&#x1F4A1; Tap <strong>+ Add Substance</strong> to log one you've used. Skip anything that doesn't apply.</div>
        <div class="empty-state" id="empty-state"><span class="empty-ico">&#x1F33F;</span><div class="empty-ttl">No substances added yet</div><div class="empty-sub">Use the button below to add any you've tried</div></div>
        <div id="drug-entries"></div>
        <button class="btn-add-drug" onclick="openModal()"><span style="font-size:18px;line-height:1">&#xFF0B;</span> Add Substance</button>
        <div class="btn-row">
          <button class="btn btn-secondary" onclick="goTo(2)">&#x2190; Back</button>
          <button class="btn btn-primary" id="analyze-btn" onclick="runAnalysis()"><span id="btn-label">&#x1F50D; Get My Results</span><div class="spinner" id="spin"></div></button>
        </div>
      </div>
    </div>
  </div>

  <!-- SCREEN 4 -->
  <div id="screen-4" class="screen">
    <div class="anon-bar" id="anon-bar">&#x1F511; Anonymous Session &middot; Token: <strong id="anon-token-val"></strong> &nbsp;&middot;&nbsp; Identity stripped</div>
    <div class="result-hero" id="result-hero">
      <span class="rh-emoji" id="rh-emoji">&#x1F33F;</span>
      <div class="rh-lbl">Your Depression Risk Level</div>
      <div class="rh-level" id="rh-level">&#x2014;</div>
      <div class="rh-sub"   id="rh-sub">&#x2014;</div>
      <div class="gauge"><svg viewBox="0 0 120 120"><circle class="g-bg" cx="60" cy="60" r="47"/><circle class="g-fill" id="gauge-fill" cx="60" cy="60" r="47"/></svg><div class="gauge-center"><div class="gauge-num" id="gauge-num">0</div><div class="gauge-of">/ 100</div></div></div>
      <div class="rh-bar"><div class="rh-bar-fill" id="rh-bar-fill"></div></div>
    </div>
    <div class="result-row">
      <div class="data-card"><div class="data-card-title">&#x1F4CA; Risk Factors</div>
        <div class="bar-row"><div class="bar-label">Neuroticism</div><div class="bar-track"><div class="bar-fill" id="bf-n"  style="background:linear-gradient(90deg,#ff6b6b,#e53935)"></div></div><div class="bar-pct" id="bp-n">&#x2014;</div></div>
        <div class="bar-row"><div class="bar-label">Hard Drugs</div><div class="bar-track"><div class="bar-fill" id="bf-hd" style="background:linear-gradient(90deg,#ffb347,#fb8c00)"></div></div><div class="bar-pct" id="bp-hd">&#x2014;</div></div>
        <div class="bar-row"><div class="bar-label">Recent Use</div><div class="bar-track"><div class="bar-fill" id="bf-ru" style="background:linear-gradient(90deg,#43c59e,#00897b)"></div></div><div class="bar-pct" id="bp-ru">&#x2014;</div></div>
        <div class="bar-row"><div class="bar-label">Variety</div><div class="bar-track"><div class="bar-fill"   id="bf-dv" style="background:linear-gradient(90deg,#0097a7,#00bcd4)"></div></div><div class="bar-pct" id="bp-dv">&#x2014;</div></div>
      </div>
      <div class="data-card"><div class="data-card-title">&#x1F52C; SHAP Contributions</div><div id="shap-container"></div></div>
    </div>
    <div class="guide-card"><div class="guide-title">&#x1F4CC; What You Can Do</div><div class="guide-list" id="guide-list"></div></div>
    <div class="note"><span style="font-size:16px;flex-shrink:0">&#x26A0;&#xFE0F;</span><div><strong>Important:</strong> MindGuard is a <em>screening tool only</em> — not a medical diagnosis. Consult a licensed mental health professional for any concerns. Crisis: <strong>iCall 9152987821</strong> &middot; <strong>Vandrevala 1860-2662-345</strong></div></div>
    <button class="btn-restart" onclick="restart()">&#x21A9; Start a New Assessment</button>
  </div>
</div>

<!-- MODAL -->
<div class="modal-overlay" id="modal-overlay" onclick="overlayClick(event)">
  <div class="modal-box" id="modal-box">
    <div class="modal-head"><div class="modal-head-info"><h4>Add a Substance</h4><p>Select what you've used and tell us about your usage</p></div><button class="modal-close" onclick="closeModal()">&#x2715;</button></div>
    <div class="modal-body">
      <label class="modal-label">&#x1F48A; Which substance?</label>
      <select id="modal-drug" class="modal-select" onchange="onDrugPick()">
        <option value="">&#x2014; Choose a substance &#x2014;</option>
        <optgroup label="Common &amp; Legal">
          <option value="Alcohol">Alcohol</option><option value="Caff">Caffeine</option><option value="Choc">Chocolate</option>
          <option value="Nicotine">Nicotine</option><option value="Cannabis">Cannabis</option><option value="Legalh">Legal Highs</option>
        </optgroup>
        <optgroup label="Prescription &amp; Stimulants">
          <option value="Amphet">Amphetamines</option><option value="Benzos">Benzodiazepines</option><option value="Amyl">Amyl Nitrite</option>
          <option value="Ketamine">Ketamine</option><option value="Mushrooms">Magic Mushrooms</option><option value="VSA">Volatile Substances</option>
        </optgroup>
        <optgroup label="High-Risk Substances">
          <option value="Coke">Cocaine</option><option value="Crack">Crack Cocaine</option><option value="Ecstasy">Ecstasy / MDMA</option>
          <option value="Heroin">Heroin</option><option value="LSD">LSD</option><option value="Meth">Methamphetamine</option>
        </optgroup>
      </select>
      <div class="drug-desc-pill" id="drug-desc"></div>
      <label class="chip-label">&#x1F4C5; When did you last use it?</label>
      <div class="chip-grid-2" id="when-chips">
        <label class="chip"><input type="radio" name="when" value="CL6"> Today / Yesterday</label>
        <label class="chip"><input type="radio" name="when" value="CL5"> This Week</label>
        <label class="chip"><input type="radio" name="when" value="CL4"> This Month</label>
        <label class="chip"><input type="radio" name="when" value="CL3"> This Year</label>
        <label class="chip"><input type="radio" name="when" value="CL2"> A Few Years Ago</label>
        <label class="chip"><input type="radio" name="when" value="CL1"> Over 10 Years Ago</label>
      </div>
      <label class="chip-label">&#x1F501; How often do you use it?</label>
      <div class="chip-grid-3" id="freq-chips">
        <label class="chip"><input type="radio" name="freq" value="daily">   Daily</label>
        <label class="chip"><input type="radio" name="freq" value="weekly">  Weekly</label>
        <label class="chip"><input type="radio" name="freq" value="monthly"> Monthly</label>
        <label class="chip"><input type="radio" name="freq" value="rarely">  Rarely</label>
        <label class="chip"><input type="radio" name="freq" value="once">    Just Once</label>
        <label class="chip"><input type="radio" name="freq" value="stopped"> I've Stopped</label>
      </div>
      <div class="modal-err" id="modal-err"></div>
      <div class="modal-btn-row">
        <button class="modal-cancel" onclick="closeModal()">Cancel</button>
        <button class="modal-confirm" onclick="confirmAdd()">&#x2705; &nbsp;Add Substance</button>
      </div>
    </div>
  </div>
</div>
"""

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(PART1)

print("Part 1 written:", len(PART1), "chars")
