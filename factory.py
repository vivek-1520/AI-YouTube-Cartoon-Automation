"""Local cartoon service; run from any directory. No paid endpoints."""
import argparse, asyncio, array, sys, hmac, json, math, re, secrets, shutil, struct, subprocess, threading, uuid, wave
from pathlib import Path
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
ROOT=Path(__file__).resolve().parent
CONFIG=ROOT/"config.json"
OUT=ROOT/"output"
LOCK=threading.Lock()
PROPS={"phone","cup","dumbbell","remote"}
ACTIONS={"ask","point","shrug","celebrate","laugh"}
def read(p):return json.loads(p.read_text(encoding="utf-8"))
def save(p,data):
    tmp=p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(p)
def cfg():
    defaults=read(ROOT/"config.example.json")
    defaults.update(read(CONFIG))
    if not isinstance(defaults["key"],str) or len(defaults["key"])<24 or defaults["key"].startswith("REPLACE_"):
        raise ValueError("Configure a strong private key using factory.py init")
    return defaults
def init():
    if CONFIG.exists():raise RuntimeError("config.json already exists; refusing to overwrite")
    c=read(ROOT/"config.example.json");c["key"]=secrets.token_urlsafe(32);save(CONFIG,c)
    print("Created",CONFIG,"\nOpen config.json and copy key into the two n8n HTTP nodes.")
def validate(e):
    if not isinstance(e,dict) or set(e)!={"title","prop","scenes"}:raise ValueError("Bad episode fields")
    if not isinstance(e["title"],str) or not 1<=len(e["title"])<=80 or e["prop"] not in PROPS or not isinstance(e["scenes"],list) or len(e["scenes"])!=4:raise ValueError("Bad title, prop or scene count")
    for s in e["scenes"]:
        if set(s)!={"speaker","action","line","caption"} or s["speaker"] not in {"Aman","Papa"} or s["action"] not in ACTIONS:raise ValueError("Bad scene")
        for k in ("line","caption"):
            if not isinstance(s[k],str) or not 1<=len(s[k])<=120 or len(s[k].split())>14 or any(ord(ch)<32 for ch in s[k]):raise ValueError("Bad or long dialogue")
        if not re.search(r"[\u0900-\u097f]",s["line"]):raise ValueError("Hindi text required")
        if not s["caption"].isascii() or any(ch in s["caption"] for ch in "{}\\"):raise ValueError("Roman caption required")
    return e
def history():
    return [read(p) for p in OUT.glob("*/manifest.json") if p.is_file()]
def choose(c):
    old=history()
    used={x["episode"]["title"].strip().casefold() for x in old if not x.get("smoke")}
    if c["story_mode"]=="library":
        for e in read(ROOT/"episodes.json"):
            if e["title"].strip().casefold() not in used:return validate(e)
        raise RuntimeError("All starter episodes used. Add new entries to episodes.json or switch to ollama mode.")
    if c["story_mode"]!="ollama":raise ValueError("story_mode must be library or ollama")
    sample=read(ROOT/"episodes.json")[0]
    prompt=f"""Write one ORIGINAL lighthearted Indian family comedy with adult Aman and Papa in a living room. Four short beats: visual hook, setup, escalation, twist. NOT the same situation or ending as previous titles {list(used)[-25:]}. Use only a prop {sorted(PROPS)} and actions {sorted(ACTIONS)}. No other characters or locations, no abuse or stereotypes, no copyright characters. Each line in Devanagari Hindi <=12 words; Roman Hinglish caption <=12 words, accurate translation. Exactly this JSON field structure, different story: {json.dumps(sample,ensure_ascii=False)}"""
    body={"model":c["ollama_model"],"prompt":prompt,"stream":False,"format":"json","options":{"temperature":0.8,"num_predict":850}}
    req=Request("http://127.0.0.1:11434/api/generate",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    with urlopen(req,timeout=300) as res:e=validate(json.loads(json.load(res)["response"]))
    if e["title"].strip().casefold() in used:raise RuntimeError("Duplicate title; run again or provide new story.")
    return e
def run(args,log=None,cwd=None):
    args=list(map(str,args))
    if log:
        with log.open("a",encoding="utf-8") as f:subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,cwd=cwd,check=True)
    else:subprocess.run(args,cwd=cwd,check=True)
def probe(path,c):
    return json.loads(subprocess.check_output([c["ffprobe"],"-v","error","-show_streams","-show_format","-of","json",str(path)],text=True))
def duration(path,c):return float(probe(path,c)["format"]["duration"])
def tone(path,dur=.23):
    rate=24000
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,rate,0,"NONE","not compressed"))
        w.writeframes(b"".join(struct.pack("<h",int(4000*math.exp(-12*i/rate)*math.sin(2*math.pi*(550+120*i/rate)*i/rate))) for i in range(int(rate*dur))))
def silent(path,duration):
    with wave.open(str(path),"wb") as w:w.setparams((1,2,24000,0,"NONE","not compressed"));w.writeframes(b"\0\0"*int(duration*24000))
def ass_time(t):
    cs=round(t*100);return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"
def speech(c,scene,raw,line,log):
    mode=c.get("tts_mode","edge")
    if mode=="edge":
        try:
            import edge_tts
        except ImportError as ex:
            raise RuntimeError("Install edge-tts from requirements.txt") from ex
        mp3=raw.with_suffix(".mp3")
        speaker=scene["speaker"]
        async def synth():
            voice=c.get("voice_"+speaker.lower(),"hi-IN-MadhurNeural")
            pitch="+12Hz" if speaker=="Aman" else "-12Hz"
            rate="+5%" if speaker=="Aman" else "-5%"
            await asyncio.wait_for(edge_tts.Communicate(scene["line"],voice,rate=rate,pitch=pitch).save(str(mp3)),timeout=90)
        asyncio.run(synth())
        run([c["ffmpeg"],"-y","-i",mp3,"-ar","24000","-ac","1","-c:a","pcm_s16le",raw],log)
    elif mode=="espeak":
        run([c["espeak"],"-v","hi","-b","1","-s","155","-p","58" if scene["speaker"]=="Aman" else "37","-w",raw,"-f",line],log)
    else:raise ValueError("tts_mode must be edge or espeak")

def mouth_envelope(path,fps,count):
    # RMS of the exact padded/time-stretched speech track used in the video.
    with wave.open(str(path),"rb") as w:
        if w.getsampwidth()!=2 or w.getnchannels()!=1:raise ValueError("Expected mono PCM16")
        rate=w.getframerate();samples=array.array("h",w.readframes(w.getnframes()))
    if sys.byteorder!="little":samples.byteswap()
    levels=[]
    for i in range(count):
        chunk=samples[round(i*rate/fps):round((i+1)*rate/fps)]
        rms=math.sqrt(sum(x*x for x in chunk)/max(1,len(chunk)))
        levels.append(rms)
    peak=max(levels,default=0)
    return [round(min(1,max(0,(x-max(70,peak*.035))/max(100,peak*.55))),3) for x in levels]

def render(c,smoke=False,preview=False):
    for k in ("blender","ffmpeg","ffprobe")+(("espeak",) if not smoke and c.get("tts_mode")=="espeak" else ()):
        if not shutil.which(c[k]) and not Path(c[k]).is_file():raise RuntimeError(f"Cannot find {k}: edit config.json")
    e=validate(read(ROOT/"episodes.json")[0]) if smoke or preview else choose(c)
    uid=datetime.now().strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:6]
    d=OUT/uid; d.mkdir(parents=True)
    sec=2 if smoke else int(c["scene_seconds"]);fps=4 if smoke else min(12,int(c["render_fps"])) if preview else int(c["render_fps"])
    if not 5<=int(c["scene_seconds"])<=9 or not 4<=int(c["render_fps"])<=24:raise ValueError("scene_seconds 5–9; render_fps 4–24")
    width,height=(270,480) if smoke else (540,960) if preview else (int(c["render_width"]),int(c["render_height"]))
    if width*16!=height*9 or width%2 or height%2:raise ValueError("Render dimensions must be even and 9:16")
    job={"episode":e,"fps":fps,"scene_seconds":sec,"width":width,"height":height,"engine":"BLENDER_WORKBENCH" if smoke else c["render_engine"]}
    m={"id":uid,"episode":e,"state":"rendering","smoke":bool(smoke or preview)};save(d/"manifest.json",m);save(d/"job.json",job)
    try:
        for i,s in enumerate(e["scenes"]):
            raw=d/f"voice{i}.wav";line=d/f"line{i}.txt";line.write_text(s["line"],encoding="utf-8")
            if smoke:silent(raw,.6)
            else:
                speech(c,s,raw,line,d/"audio.log")
            spoken=duration(raw,c)
            speed=max(1.0,spoken/(sec-.65))
            if speed>1.35:raise RuntimeError(f"Scene {i+1} line too long ({spoken:.1f}s). Shorten dialogue in episodes.json or increase scene_seconds.")
            # Each scene audio slot has 250ms silence, then speech, then silence.
            run([c["ffmpeg"],"-y","-i",raw,"-af",f"atempo={speed:.5f},adelay=250:all=1,apad,atrim=duration={sec}","-ar","24000","-ac","1",d/f"slot{i}.wav"],d/"audio.log")
        (d/"concat.txt").write_text("".join(f"file 'slot{i}.wav'\n" for i in range(4)))
        run([c["ffmpeg"],"-y","-f","concat","-safe","0","-i","concat.txt","-c:a","pcm_s16le","speech.wav"],d/"audio.log",d)
        job["mouth"]=[mouth_envelope(d/f"slot{i}.wav",fps,fps*sec) for i in range(4)]
        save(d/"job.json",job)
        tone(d/"pop.wav")
        # Roman Hindi captions: safe margin and high contrast.
        lines=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 0","[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding","Style: Default,Arial,65,&H00FFFFFF,&H000000FF,&H00191919,&H80000000,-1,0,0,0,100,100,0,0,1,5,1,2,100,100,290,1","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
        for i,s in enumerate(e["scenes"]):
            lines.append(f"Dialogue: 0,{ass_time(i*sec+.25)},{ass_time((i+1)*sec-.12)},Default,,0,0,0,,{s['caption']}")
        (d/"captions.ass").write_text("\n".join(lines)+"\n",encoding="utf-8")
        run([c["blender"],"-b","--python",ROOT/"render.py","--",d/"job.json",d],d/"blender.log")
        expected=fps*sec*4
        if len(list(d.glob("frame_*.png")))!=expected:raise RuntimeError("Missing render frames; see blender.log")
        w,h=(540,960) if smoke else (1080,1920)
        # Captions scale to output resolution; dialogue/SFX mixed with clipping protection.
        vf=f"scale={w}:{h}:flags=lanczos,setsar=1,fps=30,subtitles=captions.ass"
        delay=int((4*sec-.38)*1000)
        run([c["ffmpeg"],"-y","-framerate",str(fps),"-start_number","1","-i","frame_%04d.png","-i","speech.wav","-i","pop.wav","-filter_complex",f"[1:a]volume=0.95[v];[2:a]adelay={delay}:all=1[p];[v][p]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]","-vf",vf,"-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-preset","fast","-crf","18","-c:a","aac","-b:a","128k","-t",str(4*sec),"short.mp4"],d/"edit.log",d)
        info=probe(d/"short.mp4",c)
        v=next(x for x in info["streams"] if x["codec_type"]=="video")
        assert (v["width"],v["height"])==(w,h) and any(x["codec_type"]=="audio" for x in info["streams"])
        assert abs(float(info["format"]["duration"])-4*sec)<.5
        m.update(state="ready",video=str(d/"short.mp4"),duration=4*sec,width=w,height=h)
        save(d/"manifest.json",m)
        # Save editable .blend, voice files, captions and video; discard render intermediates.
        for p in d.glob("frame_*.png"):p.unlink()
        return {"job_id":uid,"title":e["title"],"video":m["video"],"duration":m["duration"],"auto_upload":bool(c["auto_upload"] and not smoke and not preview)}
    except Exception as ex:
        m.update(state="failed",error=str(ex));save(d/"manifest.json",m);raise
SCOPES=["https://www.googleapis.com/auth/youtube.upload","https://www.googleapis.com/auth/youtube.readonly"]
def youtube(auth=False):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request as GoogleRequest
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    token=ROOT/"youtube-token.json";creds=None
    if token.exists():creds=Credentials.from_authorized_user_file(str(token),SCOPES)
    if creds and creds.expired and creds.refresh_token:
        try:creds.refresh(GoogleRequest())
        except Exception:
            if not auth:raise RuntimeError("YouTube authorization expired; run python factory.py auth")
            creds=None
    if not creds or not creds.valid:
        if not auth:raise RuntimeError("Run python factory.py auth first")
        creds=InstalledAppFlow.from_client_secrets_file(str(ROOT/"client_secrets.json"),SCOPES).run_local_server(port=0)
    token.write_text(creds.to_json(),encoding="utf-8")
    return build("youtube","v3",credentials=creds,cache_discovery=False)
def channel(yt):
    results=yt.channels().list(part="id,snippet",mine=True).execute().get("items",[])
    if len(results)!=1:raise RuntimeError("Expected exactly one authorized YouTube channel.")
    return results[0]["id"],results[0]["snippet"]["title"]
def upload(c,uid):
    if not c["auto_upload"]:return {"job_id":uid,"uploaded":False,"reason":"auto_upload is false; review output locally"}
    if not re.fullmatch(r"[0-9]{8}-[0-9]{6}-[a-f0-9]{6}",uid):raise ValueError("Invalid job ID")
    d=OUT/uid;p=d/"manifest.json";m=read(p)
    if m.get("youtube_id"):return {"job_id":uid,"uploaded":True,"video_id":m["youtube_id"],"url":"https://youtu.be/"+m["youtube_id"],"duplicate_prevented":True}
    if m["state"]!="ready" or m["smoke"]:raise RuntimeError("Only completed real videos can be uploaded; interrupted uploads require manual review.")
    if not c["channel_id"]:raise RuntimeError("Set channel_id after running auth.")
    yt=youtube(); actual,name=channel(yt)
    if actual!=c["channel_id"]:raise RuntimeError("Authorized YouTube channel does not match config.")
    from googleapiclient.http import MediaFileUpload
    body={"snippet":{"title":(m["episode"]["title"]+" | Desi 3D Cartoon")[:100],"description":"An original Hindi cartoon comedy featuring Aman and Papa. #Shorts #DesiComedy #FunnyCartoon","categoryId":"23","defaultLanguage":"hi","tags":["Hindi cartoon","Desi comedy","Shorts"]},"status":{"privacyStatus":"private","selfDeclaredMadeForKids":bool(c["made_for_kids"]),"containsSyntheticMedia":bool(c["synthetic_realistic"])}}
    m["state"]="uploading";save(p,m)
    req=yt.videos().insert(part="snippet,status",body=body,media_body=MediaFileUpload(str(d/"short.mp4"),mimetype="video/mp4",chunksize=4*1024*1024,resumable=True))
    result=None
    while result is None:
        _,result=req.next_chunk(num_retries=3)
    vid=result["id"]
    m.update(state="uploaded",youtube_id=vid,channel_id=actual);save(p,m)
    return {"job_id":uid,"uploaded":True,"privacy":"private","video_id":vid,"url":"https://youtu.be/"+vid}
class Handler(BaseHTTPRequestHandler):
    def respond(self,code,obj):
        data=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(code);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
    def do_POST(self):
        c=cfg()
        if not hmac.compare_digest(self.headers.get("X-Cartoon-Key",""),c["key"]):return self.respond(401,{"error":"Check X-Cartoon-Key"})
        if not LOCK.acquire(False):return self.respond(409,{"error":"A job is already running"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n>4096 or n<0:raise ValueError("Invalid body length")
            body=json.loads(self.rfile.read(n) or b"{}")
            if self.path=="/render":result=render(c)
            elif self.path=="/upload":result=upload(c,body["job_id"])
            else:return self.respond(404,{"error":"Unknown endpoint"})
            self.respond(200,result)
        except Exception as e:
            print(type(e).__name__,str(e),flush=True)
            self.respond(500,{"error":str(e),"hint":"Check the output folder logs; do not retry ambiguous uploads."})
        finally:LOCK.release()
def main():
    parser=argparse.ArgumentParser();parser.add_argument("command",choices=["init","serve","auth","smoke","preview","render","upload","voice-test"]);parser.add_argument("job_id",nargs="?");a=parser.parse_args()
    if a.command=="init":init();return
    c=cfg()
    if a.command=="serve":
        print(f"Local cartoon factory: http://127.0.0.1:{c['port']} — keep window open",flush=True)
        ThreadingHTTPServer(("127.0.0.1",c["port"]),Handler).serve_forever()
    elif a.command=="auth":
        i,n=channel(youtube(True));print(f"Authorized channel: {n}\nChannel ID: {i}\nCopy ID to config.json.")
    elif a.command=="voice-test":
        d=ROOT/"output"/"voice-test";d.mkdir(parents=True,exist_ok=True)
        for i,scene in enumerate(read(ROOT/"episodes.json")[0]["scenes"][:2]):
            line=d/f"line{i}.txt";line.write_text(scene["line"],encoding="utf-8")
            speech(c,scene,d/f"voice{i}.wav",line,d/"audio.log")
        print("Listen to the two WAV files in",d)
    elif a.command=="upload":print(json.dumps(upload(c,a.job_id),ensure_ascii=False))
    else:print(json.dumps(render(c,a.command=="smoke",a.command=="preview"),ensure_ascii=False))
if __name__=="__main__":main()
