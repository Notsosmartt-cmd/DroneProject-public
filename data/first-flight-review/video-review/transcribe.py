import whisper,json,torch
from pathlib import Path
folder=Path(r'G:\DroneProject\data\first-flight-review\video-review')
model=whisper.load_model(r'B:\AuxCoding\VideoToText-main\whisper_models\small.pt',device='cuda' if torch.cuda.is_available() else 'cpu')
r=model.transcribe(str(folder/'flight-audio.wav'), language='en', verbose=False, word_timestamps=True, condition_on_previous_text=False)
(folder/'whisper-small.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
for s in r['segments']: print(f"{s['start']:.2f}-{s['end']:.2f} no_speech={s['no_speech_prob']:.3f}: {s['text']}")
