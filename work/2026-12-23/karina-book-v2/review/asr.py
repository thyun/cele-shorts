import os
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8')
for f in ['output/2026-12-23/karina-book-v2/s1_book.upload.mp4','work/2026-12-23/karina-book-v2/review/src.wav']:
  s,_=m.transcribe(f,language='ko',word_timestamps=True)
  for x in s:
    print(f[-14:],' '.join(f'{w.word}@{w.start:.2f}-{w.end:.2f}' for w in x.words))
