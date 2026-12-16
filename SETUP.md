# Zero-budget Hindi 3D Cartoon Factory for Windows
**Local generation • n8n schedule • Hindi narration • real Blender keyframe animation • FFmpeg • private YouTube uploads**

This package generates original simple clay-like 3D cartoons with recurring adult Aman and Papa, 4 scenes, normally 24 seconds, vertical 1080×1920 delivery at 30 FPS. Blender renders actual keyframed geometry at 540×960 and 8 FPS by default, then FFmpeg upscales and duplicates frames to 30 FPS. It is not cinematic text-to-video, does not render custom characters automatically from prompts, and has no true lip sync. Its gestures and props are limited to a fixed original cast and room. Hindi offline eSpeak NG is synthetic/robotic. There is no required Claude API, paid video service or online TTS. Electricity, storage, bandwidth, YouTube quota and hardware time still matter. Ollama is optional for new story drafts.

## 1 — Prepare Windows (one time)
Extract the ZIP to a simple folder e.g. C:\cartoon_factory. This guide assumes native Windows n8n 2.x (npm), not Docker/n8n Cloud. Keep the server and n8n on your own laptop; do not expose either to the internet.

Install Python 3.10+ (tick Add Python to PATH), Node.js 20.19–24.x for npm n8n 2.x, Blender 4.3+, FFmpeg with ffprobe and libass, eSpeak NG for Windows (MSI, not original eSpeak), and optionally Ollama.
Official download pages:
- Python https://www.python.org/downloads/windows/
- Node.js https://nodejs.org/en/download
- Blender https://www.blender.org/download/
- FFmpeg https://ffmpeg.org/download.html (Windows builds)
- eSpeak NG https://github.com/espeak-ng/espeak-ng/releases
- Ollama https://ollama.com/download/windows
- n8n https://docs.n8n.io/hosting/installation/npm/

Open PowerShell, change to the extracted folder containing factory.py:
```powershell
cd C:\cartoon_factory
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe factory.py init
```
This creates config.json with a random secret. Do not share it or your Google OAuth files.

Open config.json in Notepad or VS Code. If blender/ffmpeg/ffprobe/espeak-ng are not on PATH, set their full executable locations. Example values (adjust versions and install locations yourself; JSON needs double backslashes):
```json
{
  "blender": "C:\\Program Files\\Blender Foundation\\Blender 4.3\\blender.exe",
  "ffmpeg": "C:\\ffmpeg\\bin\\ffmpeg.exe",
  "ffprobe": "C:\\ffmpeg\\bin\\ffprobe.exe",
  "espeak": "C:\\Program Files\\eSpeak NG\\espeak-ng.exe"
}
```
Change only these keys in the actual config file; do not replace it with this snippet. Check eSpeak supports Hindi with `espeak-ng --voices=hi` (or run its full path). Check FFmpeg supports libass subtitles: `ffmpeg -filters | findstr subtitles`.
If Workbench cannot run on your GPU/driver, set render_engine to CYCLES (CPU, slower). Lower render_width/height together to 360 and 640, or render_fps to 6 for slower laptops. Keep dimensions even and 9:16. Final MP4 is upscaled to 1080×1920 regardless; this isn't native full-HD detail.

## 2 — Validate local generation BEFORE n8n
```powershell
.\.venv\Scripts\python.exe factory.py smoke
.\.venv\Scripts\python.exe factory.py render
```
smoke = 8-second intentionally silent speech substitute + generated sound effect, small preview render; never uploadable. The second command makes a real episode with Hindi speech. The first real render is the Wi-Fi joke. Open output/<job-id>/short.mp4. Check audio, character movements, subtitles and the punchline. A failed job stops; open the logs under that job's folder. For an intentionally failed episode that you want to reuse, archive its job directory out of output after investigating. Do not delete an uploaded manifest or an ambiguous uploading manifest.

## 3 — Run the automation server
Open one PowerShell window:
```powershell
cd C:\cartoon_factory
.\.venv\Scripts\python.exe factory.py serve
```
Leave it open. It listens only on loopback port 8765 and requires the random X-Cartoon-Key. Do not forward this port or expose it. Only trusted local workflows should call it.

In another PowerShell window, open n8n (skip install if already installed):
```powershell
npm install -g n8n
n8n start
```
Go to http://localhost:5678.
1. Create a new workflow, choose the workflow menu -> Import from File, and select cartoon_workflow.json.
2. Open both HTTP Request nodes and replace PASTE_KEY_FROM_CONFIG_JSON in the X-Cartoon-Key header with your config.json key. Keep those workflows private; the key authorizes local renders and enabled private uploads.
3. If you changed port 8765, change both URLs.
4. Click Execute workflow. The first HTTP node renders the next unused episode. The second returns an upload-disabled response until auto_upload is enabled. Rendering is blocking and may take a long time. The HTTP timeout is 3 hours; if timeout occurs, inspect server and output folders before retrying.
5. Once you know it works, activate/publish the workflow to run every day at 10:00 AM India time (Asia/Kolkata). Edit the Schedule Trigger if you want a different time. Both the server and n8n must be running, laptop awake, and network available for YouTube. Inactive workflow by default; don't activate until setup works.

## 4 — Optional automated new scripts using Ollama
Default library mode has five hand-written original jokes (one use per title, then it stops). Add new episodes to episodes.json or have Claude generate new ones in exactly the same structure. Do not overwrite existing job history. This is separate from Claude's custom skill uploaded in a chat account.
Install Ollama, then:
```powershell
ollama pull qwen2.5:1.5b
ollama list
```
Choose a model compatible with your hardware and intended use. qwen2.5:1.5b is a small model, may write awkward Hindi; larger compatible models may help. Set story_mode to "ollama" in config.json. Keep Ollama running at localhost:11434. Each run requests structured JSON from the local model, validates the allowed actions, cast, dialogue lengths and Hindi text, and rejects duplicate titles. If the output is malformed or too long, the run stops. This cannot guarantee a funny/unique/accurate story; review everything. For better creative control, write your own episodes or use the earlier Claude cartoon-maker skill to draft scripts and convert them to the episodes.json schema. No paid Claude integration is enabled.

## 5 — Optional automatic private YouTube upload
This is disabled by default. The workflow does not publish publicly; you review in Studio first.
1. Visit https://console.cloud.google.com/ and create a project for your own channel. Enable YouTube Data API v3.
2. Configure Google OAuth consent screen/branding/audience. If in testing, add your channel's Google account as a test user. Create OAuth client ID of type **Desktop app**. Download the JSON and rename it client_secrets.json in the factory folder. Never use API key alone for uploads.
3. Run:
```powershell
.\.venv\Scripts\python.exe factory.py auth
```
4. Your browser opens; sign in to the intended account and authorize upload/read-only channel access. Copy the printed channel ID into config.json. Confirm the printed channel name. A refresh token is cached locally as youtube-token.json. Don't share either credential file. If OAuth expires or consent is revoked, rerun auth. Testing-mode tokens may expire; follow the Google console's policy and verification process as needed.
5. Set auto_upload to true. Review made_for_kids: set true only when the content is directed to children, otherwise false; cartoon format alone does not determine audience. Set synthetic_realistic to true when realistic synthetic content requiring disclosure is present. Default false assumes obviously non-realistic fictional cartoon; review YouTube's current disclosure policy.
6. Run workflow manually again. It creates a new video, then uploads as private, verifies the authorized channel ID and stores the video ID in output/<id>/manifest.json. Find it in https://studio.youtube.com/. Review and publish from Studio. Some account/API restrictions may affect uploading; don't bypass them.
7. If you want to upload an already-rendered real job (instead of creating another), run:
```powershell
.\.venv\Scripts\python.exe factory.py upload 20261214-100000-abcdef
```
Replace example ID with your actual output folder. Confirm auto_upload=true. Upload bookkeeping prevents a second upload of a known successful job. If a job is stuck in uploading, check YouTube Studio first; do not blindly retry because an interrupted client might already have uploaded it. Only manually resolve that manifest after verifying the actual upload outcome.

Quota and account rules: https://developers.google.com/youtube/data/guides/quota_and_compliance_audits
OAuth upload documentation: https://developers.google.com/youtube/data/guides/uploading_a_video
Disclosure: https://support.google.com/youtube/answer/14328491
Monetization: https://support.google.com/youtube/answer/1311392
Create different original narratives and use suitable rights for assets. Repeated templated content may be ineligible for monetization. No guarantee of views or revenue.

## 6 — Files and trouble
- cartoon_workflow.json: n8n import; two triggers, two HTTP nodes.
- factory.py: safe local server, episode validation, offline audio + FFmpeg, uploads; no shell command execution from incoming request.
- render.py: Blender animated geometry with consistent recurring characters, limited gestures, prop, and camera framing.
- config.example.json: defaults; init makes config.json.
- episodes.json: five original story seeds. Four scenes per episode, speaker Aman/Papa; action ask/point/shrug/celebrate/laugh; prop phone/cup/dumbbell/remote; line Hindi ≤14 words and caption roman ≤14 words.
- requirements.txt: Google client packages, only needed for upload/auth.
- output: created automatically, includes manifest, .blend, audio, captions, logs, final MP4. Frame images removed after success.

If HTTP 401, check key. HTTP 409, another render/upload is running. HTTP 500, check terminal and job logs. If video has no sound, try opening voice*.wav, inspect audio.log and confirm eSpeak language/paths. If Blender -b crashes, use CPU CYCLES and lower render size/sample requirements. If subtitles filter missing, install a full FFmpeg Windows build with libass. If n8n stops, manual execution is possible using factory.py render and factory.py upload commands. Schedule activation is a user action, not performed by this package.

## Validation performed before delivery
The package's Python sources compiled, the 5 episode records passed validation, the workflow graph and placeholder headers were checked, and local HTTP tests confirmed missing/incorrect authentication is rejected and upload-disabled mode skips upload. Blender's Workbench engine rendered a reduced-resolution preview with keyframes; FFmpeg produced and ffprobe verified an 8-second 540×960 30 FPS H.264/AAC MP4. The preview substitutes silent audio for speech and contains a generated final sound effect. eSpeak NG, Windows installation, Ollama model inference, an actual n8n import/execution and Google OAuth/YouTube upload were not tested in this environment. The instructions explain how to test them safely on your laptop.
