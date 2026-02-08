"""Landing page HTML for GET /."""

from frontier_conjecture.cli import messages as msg

LANDING_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Frontier Conjecture</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, sans-serif;
      max-width: 42rem;
      margin: 2rem auto;
      padding: 0 1rem;
      line-height: 1.5;
      color: #1a1a1a;
    }
    h1 { font-size: 1.75rem; margin-bottom: 0.5rem; }
    .tagline { color: #555; margin-bottom: 1.5rem; }
    .btn {
      display: inline-block;
      padding: 0.75rem 1.5rem;
      font-size: 1.1rem;
      background: #0d6efd;
      color: #fff;
      border: none;
      border-radius: 8px;
      cursor: pointer;
      text-decoration: none;
    }
    .btn:hover { background: #0b5ed7; }
    .btn:disabled { opacity: 0.6; cursor: not-allowed; }
    .btn.secondary { background: #6c757d; }
    .btn.secondary:hover { background: #5a6268; }
    .btn-group { margin-top: 0.5rem; }
    .btn-group .btn { margin-right: 0.5rem; margin-top: 0.25rem; font-size: 0.9rem; padding: 0.4rem 0.8rem; }
    #status { margin: 1rem 0; font-size: 0.9rem; color: #666; }
    #lastrun { margin: 0.5rem 0; font-size: 0.85rem; color: #666; }
    #result { margin-top: 1.5rem; padding: 1rem; background: #f8f9fa; border-radius: 8px; white-space: pre-wrap; }
    #result.error { background: #f8d7da; color: #721c24; }
    #result.success { background: #d4edda; color: #155724; }
    .what { margin-top: 2rem; }
    .what summary { cursor: pointer; font-weight: 600; }
    .what p { margin: 0.5rem 0 0 0; color: #444; }
    .upload-section { margin-top: 2rem; padding-top: 1.5rem; border-top: 1px solid #dee2e6; }
    .upload-section h2 { font-size: 1.2rem; margin-bottom: 0.75rem; }
    .upload-row { margin-bottom: 1rem; }
    .upload-row label { display: block; font-size: 0.9rem; margin-bottom: 0.25rem; color: #555; }
    .upload-row input[type="file"], .upload-row select { margin-right: 0.5rem; font-size: 0.9rem; }
    #uploadResult { margin-top: 1rem; padding: 1rem; background: #f8f9fa; border-radius: 8px; white-space: pre-wrap; font-family: ui-monospace, monospace; font-size: 0.85rem; max-height: 20rem; overflow: auto; }
    #uploadResult.error { background: #f8d7da; color: #721c24; }
    .voice-section { margin-top: 2rem; padding-top: 1.5rem; border-top: 1px solid #dee2e6; }
    .voice-section h2 { font-size: 1.2rem; margin-bottom: 0.75rem; }
    .voice-row { margin-bottom: 0.75rem; }
    .voice-row label { display: block; font-size: 0.9rem; margin-bottom: 0.25rem; color: #555; }
    #voiceInput { width: 100%; min-height: 6rem; padding: 0.75rem; font-size: 1rem; border: 1px solid #dee2e6; border-radius: 8px; resize: vertical; font-family: inherit; }
    #voiceInput:focus { outline: none; border-color: #0d6efd; box-shadow: 0 0 0 3px rgba(13, 110, 253, 0.15); }
    .voice-actions { display: flex; align-items: center; gap: 0.75rem; margin-top: 0.5rem; flex-wrap: wrap; }
    .btn-mic { display: inline-flex; align-items: center; justify-content: center; gap: 0.35rem; padding: 0.5rem 1rem; font-size: 0.95rem; background: #0d6efd; color: #fff; border: none; border-radius: 8px; cursor: pointer; }
    .btn-mic:hover { background: #0b5ed7; }
    .btn-mic.listening { background: #dc3545; }
    .btn-mic.listening:hover { background: #bb2d3b; }
    .btn-mic:disabled { opacity: 0.6; cursor: not-allowed; }
    #voiceStatus { font-size: 0.85rem; color: #666; }
    .video-summary-section { margin-top: 2rem; padding-top: 1.5rem; border-top: 1px solid #dee2e6; }
    .video-summary-section h2 { font-size: 1.2rem; margin-bottom: 0.75rem; }
    .video-summary-section p { margin: 0.5rem 0; color: #444; font-size: 0.95rem; }
    .video-summary-section .btn { margin-top: 0.5rem; }
    .video-summary-section code { font-size: 0.8rem; background: #f1f3f4; padding: 0.15rem 0.35rem; border-radius: 4px; }
  </style>
</head>
<body>
  <h1>Frontier Conjecture</h1>
  <p class="tagline">Try AI-assisted proof search on the Riemann Hypothesis.</p>
  <p>
    <button id="run" class="btn" type="button">""" + msg.RUN_DEMO_BUTTON + """</button>
    <button id="runMinif2f" class="btn secondary" type="button">Run miniF2F subset</button>
  </p>
  <p id="status" aria-live="polite"></p>
  <p id="lastrun" aria-live="polite"></p>
  <div id="result" role="status" aria-live="polite" style="display:none;"></div>
  <div id="export" class="btn-group" style="display:none;"></div>
  <section class="upload-section" aria-label="Upload Lean or LaTeX">
    <h2>Upload Lean or LaTeX</h2>
    <div class="upload-row">
      <label for="leanFile">Upload Lean code (.lean)</label>
      <input type="file" id="leanFile" accept=".lean" />
      <button type="button" class="btn secondary" id="uploadLeanBtn" style="margin-top:0.25rem;">Upload Lean</button>
    </div>
    <div class="upload-row">
      <label for="latexFile">Upload LaTeX (.tex) — convert to Lean with an LLM</label>
      <input type="file" id="latexFile" accept=".tex" />
      <label for="llmProvider" style="display:inline; margin-left:0.5rem;">LLM:</label>
      <select id="llmProvider">
        <option value="openai">OpenAI (GPT)</option>
        <option value="anthropic">Anthropic (Claude)</option>
        <option value="google">Google (Gemini)</option>
        <option value="stub">Stub (no API)</option>
      </select>
      <button type="button" class="btn secondary" id="uploadLatexBtn" style="margin-top:0.25rem;">Upload &amp; convert to Lean</button>
    </div>
    <div id="uploadResult" role="status" style="display:none;"></div>
  </section>
  <section class="voice-section" aria-label="Explain by voice">
    <h2>""" + msg.VOICE_SECTION_TITLE + """</h2>
    <p class="voice-row" style="margin-bottom:0.5rem;">""" + msg.VOICE_PROMPT + """</p>
    <div class="voice-row">
      <label for="voiceInput">Your description</label>
      <textarea id="voiceInput" placeholder='" + msg.VOICE_PLACEHOLDER.replace("'", "&#39;") + "'></textarea>
    </div>
    <div class="voice-actions">
      <button type="button" class="btn-mic" id="voiceMicBtn" aria-label='" + msg.VOICE_MIC_BUTTON.replace("'", "&#39;") + "'>
        <span aria-hidden="true">🎤</span> <span id="voiceMicLabel">""" + msg.VOICE_MIC_BUTTON + """</span>
      </button>
      <span id="voiceStatus" aria-live="polite"></span>
    </div>
  </section>
  <section class="video-summary-section" aria-label="Video summary">
    <h2>""" + msg.VIDEO_SUMMARY_SECTION_TITLE + """</h2>
    <p>""" + msg.VIDEO_SUMMARY_SECTION_DESC + """</p>
    <button type="button" class="btn secondary" id="videoSummaryDownloadBtn">""" + msg.VIDEO_SUMMARY_DOWNLOAD_SCRIPT + """</button>
    <p style="margin-top: 0.75rem; font-size: 0.85rem; color: #666;">""" + msg.VIDEO_SUMMARY_CLI_HINT + """</p>
  </section>
  <section class="what" aria-label="What is this?">
    <details>
      <summary>What is this?</summary>
      <p>""" + msg.WHAT_IS_THIS + """</p>
      <p>""" + msg.RIEMANN_ONE_LINER + """</p>
    </details>
  </section>
  <section class="what" aria-label="What is the Riemann Hypothesis?">
    <details>
      <summary>What is the Riemann Hypothesis?</summary>
      <p>""" + msg.WHAT_IS_RIEMANN_HYPOTHESIS.replace("'", "&#39;") + """</p>
    </details>
  </section>
  <section class="what" aria-label="Things you can try">
    <details>
      <summary>Things you can try</summary>
      <ul>
        <li><strong>Riemann toy demo</strong> — Click the button above to verify 2 small theorems (ζ(0) = -1/2 and a trivial consequence of the Riemann Hypothesis).</li>
        <li><strong>Full Riemann Hypothesis</strong> — Still an open problem; the app can run proof search against it (research mode).</li>
        <li><strong>Custom goal</strong> — Use the API or CLI for your own Lean goals (for experts).</li>
        <li><strong>Upload Lean or LaTeX</strong> — Use the section above to upload a .lean file or a .tex document; LaTeX is converted to Lean 4 using the selected LLM (OpenAI, Anthropic, or Google).</li>
        <li><strong>Explain by voice</strong> — Use the microphone in the &quot;Explain by voice&quot; section to describe what you need in natural language; the text appears in the box so you can copy it or use it elsewhere.</li>
        <li><strong>Video summary</strong> — Download the narration script that explains this project and use it for a voice-over; optionally generate audio with <code>frontier video-summary --script script.txt --audio narration.mp3</code> (requires gtts).</li>
      </ul>
    </details>
  </section>
  <script>
    const runBtn = document.getElementById('run');
    const runMinif2fBtn = document.getElementById('runMinif2f');
    const statusEl = document.getElementById('status');
    const lastrunEl = document.getElementById('lastrun');
    const resultEl = document.getElementById('result');
    const exportEl = document.getElementById('export');
    let lastDemoResponse = null;
    function setStatus(text) { statusEl.textContent = text; }
    function showResult(text, isError, showExport) {
      resultEl.style.display = 'block';
      resultEl.textContent = text;
      resultEl.className = isError ? 'error' : 'success';
      if (exportEl) {
        exportEl.style.display = showExport ? 'block' : 'none';
        if (showExport) {
          exportEl.innerHTML = '<button type="button" class="btn secondary" id="copyBtn">""" + msg.COPY_SUMMARY + """</button><button type="button" class="btn secondary" id="downloadBtn">""" + msg.DOWNLOAD_JSON + """</button>';
          document.getElementById('copyBtn').onclick = function() {
            const btn = this;
            navigator.clipboard.writeText(text).then(() => { btn.textContent = 'Copied!'; setTimeout(() => { btn.textContent = '""" + msg.COPY_SUMMARY + """'; }, 1500); });
          };
          document.getElementById('downloadBtn').onclick = () => {
            const blob = new Blob([JSON.stringify(lastDemoResponse, null, 2)], { type: 'application/json' });
            const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'frontier-demo-results.json'; a.click(); URL.revokeObjectURL(a.href);
          };
        }
      }
    }
    async function loadStatus() {
      try {
        const r = await fetch('/api/demo/diagnostics');
        const d = await r.json();
        statusEl.textContent = d.lean_available ? '""" + msg.SYSTEM_READY + """' : '""" + msg.SYSTEM_LEAN_MISSING + """';
        if (!d.lean_available && d.docker_suggestion) {
          statusEl.innerHTML = statusEl.textContent + ' <span style="font-size:0.85em;">(' + d.docker_suggestion + ')</span>';
        }
      } catch (_) {
        statusEl.textContent = '""" + msg.SYSTEM_LEAN_MISSING + """';
      }
    }
    async function loadLastRun() {
      try {
        const r = await fetch('/api/demo/last-run');
        if (!r.ok) return;
        const d = await r.json();
        if (d && d.at && d.summary) {
          const t = new Date(d.at);
          const timeStr = t.toLocaleString('en-GB', { dateStyle: 'short', timeStyle: 'short' });
          lastrunEl.textContent = '""" + msg.LAST_RUN_LABEL + """'.replace('{summary}', d.summary.substring(0, 50) + (d.summary.length > 50 ? '…' : '')).replace('{time}', timeStr);
        }
      } catch (_) {}
    }
    loadStatus();
    loadLastRun();
    runBtn.addEventListener('click', async () => {
      runBtn.disabled = true;
      runMinif2fBtn.disabled = true;
      setStatus('Running… (this may take 1–2 minutes)');
      resultEl.style.display = 'none';
      exportEl.style.display = 'none';
      try {
        const r = await fetch('/api/demo/run', { method: 'POST' });
        const d = await r.json();
        lastDemoResponse = d;
        if (d.done && d.results && d.results.length) {
          const n = d.results.filter(x => x.verified).length;
          let text = d.summary || ('We verified ' + n + ' theorem(s)!');
          const withExplanations = d.results.filter(x => x.verified && x.explanation);
          if (withExplanations.length) {
            text += '\\n\\n';
            text += withExplanations.map(x => x.name + ': ' + x.explanation).join('\\n\\n');
          }
          showResult(text, false, true);
          loadLastRun();
        } else {
          let errText = d.summary || 'Something went wrong.';
          if (d.next_steps && d.next_steps.length) {
            errText += '\\n\\nWhat you can do next:\\n• ' + d.next_steps.join('\\n• ');
          }
          if (d.error && d.error !== 'lean_not_available') {
            errText += '\\n\\nDetails: ' + d.error;
          }
          showResult(errText, true, false);
        }
      } catch (e) {
        showResult('Something went wrong. ' + (e.message || '') + '\\n\\n' + '""" + msg.TRY_DOCKER + """', true, false);
      }
      runBtn.disabled = false;
      runMinif2fBtn.disabled = false;
      setStatus('');
    });
    runMinif2fBtn.addEventListener('click', async () => {
      runBtn.disabled = true;
      runMinif2fBtn.disabled = true;
      setStatus('Running miniF2F subset… (may take 1–5 minutes)');
      resultEl.style.display = 'none';
      exportEl.style.display = 'none';
      try {
        const r = await fetch('/api/benchmark/mini-f2f', { method: 'POST' });
        const d = await r.json();
        if (d.done) {
          showResult(d.summary, !d.passed, false);
        } else {
          showResult(d.summary || 'Something went wrong.', true, false);
        }
      } catch (e) {
        showResult('Something went wrong. ' + (e.message || ''), true, false);
      }
      runBtn.disabled = false;
      runMinif2fBtn.disabled = false;
      setStatus('');
    });
    const uploadResultEl = document.getElementById('uploadResult');
    const leanFileEl = document.getElementById('leanFile');
    const latexFileEl = document.getElementById('latexFile');
    const llmProviderEl = document.getElementById('llmProvider');
    function showUploadResult(text, isError) {
      uploadResultEl.style.display = 'block';
      uploadResultEl.textContent = text;
      uploadResultEl.className = isError ? 'error' : '';
    }
    document.getElementById('uploadLeanBtn').addEventListener('click', async () => {
      const file = leanFileEl.files[0];
      if (!file) { showUploadResult('Please select a .lean file.', true); return; }
      showUploadResult('Uploading…', false);
      try {
        const form = new FormData();
        form.append('file', file);
        const r = await fetch('/api/upload/lean', { method: 'POST', body: form });
        const d = await r.json();
        if (!r.ok) {
          const err = Array.isArray(d.detail) ? d.detail.map(x => x.msg || JSON.stringify(x)).join('; ') : (d.detail || 'Upload failed.');
          showUploadResult(err, true);
          return;
        }
        showUploadResult('Uploaded: ' + d.filename + ' (' + d.size + ' bytes)\\n\\n' + d.content.substring(0, 2000) + (d.content.length > 2000 ? '\\n…' : ''), false);
      } catch (e) {
        showUploadResult('Upload failed: ' + (e.message || ''), true);
      }
    });
    document.getElementById('uploadLatexBtn').addEventListener('click', async () => {
      const file = latexFileEl.files[0];
      if (!file) { showUploadResult('Please select a .tex file.', true); return; }
      showUploadResult('Converting with ' + llmProviderEl.value + '… (may take a minute)', false);
      try {
        const form = new FormData();
        form.append('file', file);
        form.append('provider', llmProviderEl.value);
        const r = await fetch('/api/upload/latex', { method: 'POST', body: form });
        const d = await r.json();
        if (!r.ok) {
          const err = Array.isArray(d.detail) ? d.detail.map(x => x.msg || JSON.stringify(x)).join('; ') : (d.detail || 'Conversion failed.');
          showUploadResult(err, true);
          return;
        }
        showUploadResult('Converted with ' + d.provider + '\\n\\n--- Lean 4 output ---\\n\\n' + (d.lean_code || '(no output)'), false);
      } catch (e) {
        showUploadResult('Conversion failed: ' + (e.message || ''), true);
      }
    });
    document.getElementById('videoSummaryDownloadBtn').addEventListener('click', async () => {
      const btn = document.getElementById('videoSummaryDownloadBtn');
      btn.disabled = true;
      try {
        const r = await fetch('/api/video-summary/script');
        const text = await r.text();
        const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'frontier-video-summary-script.txt';
        a.click();
        URL.revokeObjectURL(a.href);
      } catch (_) {}
      btn.disabled = false;
    });
    (function() {
      const voiceInput = document.getElementById('voiceInput');
      const voiceMicBtn = document.getElementById('voiceMicBtn');
      const voiceMicLabel = document.getElementById('voiceMicLabel');
      const voiceStatus = document.getElementById('voiceStatus');
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRecognition) {
        voiceStatus.textContent = '""" + msg.VOICE_UNSUPPORTED + """';
        voiceMicBtn.disabled = true;
        return;
      }
      const recognition = new SpeechRecognition();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.lang = 'en-US';
      let isListening = false;
      function setListening(listening) {
        isListening = listening;
        voiceMicBtn.classList.toggle('listening', listening);
        voiceMicLabel.textContent = listening ? '""" + msg.VOICE_MIC_STOP + """' : '""" + msg.VOICE_MIC_BUTTON + """';
        voiceStatus.textContent = listening ? '""" + msg.VOICE_LISTENING + """' : '';
      }
      recognition.onresult = function(event) {
        let final = '';
        let interim = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) final += transcript;
          else interim += transcript;
        }
        if (final) {
          const start = voiceInput.value;
          voiceInput.value = start + (start && !start.endsWith(' ') ? ' ' : '') + final;
        }
      };
      recognition.onerror = function(event) {
        if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
          voiceStatus.textContent = '""" + msg.VOICE_ERROR + """';
        }
        setListening(false);
      };
      recognition.onend = function() {
        if (isListening) recognition.start();
      };
      voiceMicBtn.addEventListener('click', function() {
        if (isListening) {
          recognition.stop();
          setListening(false);
        } else {
          voiceStatus.textContent = '';
          recognition.start();
          setListening(true);
        }
      });
    })();
  </script>
</body>
</html>
"""


def get_landing_html() -> str:
    """Return the landing page HTML."""
    return LANDING_HTML
