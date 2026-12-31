import sys,warnings,logging;warnings.filterwarnings("ignore")
import whisperx;logging.disable(50)
m=whisperx.load_model("large-v3-turbo","cpu",compute_type="int8",language="ko");al,md=whisperx.load_align_model(language_code="ko",device="cpu")
for a in sys.argv[1:]:
    n,o=a.split("=");x=whisperx.load_audio(f"r_{n}.wav");g=m.transcribe(x,batch_size=4)["segments"]
    print(n,[ (w["word"],round(w.get("start",0)+float(o),2),round(w.get("end",0)+float(o),2)) for w in whisperx.align(g,al,md,x,"cpu")["word_segments"]])
