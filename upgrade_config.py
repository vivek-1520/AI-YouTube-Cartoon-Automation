"""Optional in-place settings upgrade. Never prints keys or copies tokens."""
import json
from pathlib import Path
from datetime import datetime

root=Path(__file__).resolve().parent
path=root/"config.json"
if not path.is_file():
    raise SystemExit("No config.json found. Run factory.py init for a fresh install.")
config=json.loads(path.read_text(encoding="utf-8"))
backup=path.with_name("config.backup-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".json")
backup.write_bytes(path.read_bytes())
config.update(tts_mode="edge",voice_aman="hi-IN-MadhurNeural",voice_papa="hi-IN-MadhurNeural",
              render_width=720,render_height=1280,render_fps=24,
              render_engine="BLENDER_EEVEE_NEXT",auto_upload=False)
tmp=path.with_suffix(".tmp")
tmp.write_text(json.dumps(config,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
tmp.replace(path)
print("Upgraded settings; existing key, paths, port and story history preserved. Private uploads disabled for testing. Keep backup private.")
