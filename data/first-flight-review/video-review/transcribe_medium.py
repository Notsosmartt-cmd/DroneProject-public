import whisper,json,torch
from pathlib import Path
p=Path(r'G:\DroneProject\data\first-flight-review\video-review')
m=whisper.load_model(str(Path.home()/'.cache/whisper/medium.en.pt'),device='cuda' if torch.cuda.is_available() else 'cpu')
r=m.transcribe(str(p/'flight-audio.wav'),language='en',verbose=False,word_timestamps=True,condition_on_previous_text=False)
(p/'whisper-medium-en.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
for s in r['segments']:print(f"{s['start']:.2f}-{s['end']:.2f}, no_speech={s['no_speech_prob']:.3f}: {s['text']}")
