import whisperx,warnings,logging
warnings.filterwarnings("ignore");logging.disable(50)
A=whisperx.load_audio("../concepts/face.mp4")
m,md=whisperx.load_align_model(language_code="ko",device="cpu")
r=whisperx.load_model("large-v3-turbo","cpu",compute_type="int8",language="ko")
for a,b,t in [(23.8,30.0,"저희가 이거를 다시 해봐야 될 것 같아요 그때 왜 페이스 아이디가 안 됐냐고 사람들이 다들 불만이 되게 많았어요"),(32.6,35,"안 열리네 안 열려"),(40,46,"안 될 텐데 머리 모양이 비슷하면 그래도 된다는 말이 있어가지고 그래요 한번 해보시죠"),(48.3,52.8,"안 되는 거야 진짜 이게 안 돼야 정상이야 어떻게 해야 될까요"),(52.4,55.6,"그 동준님 얼굴을 인식하고 제가 먼저 해놓을까요"),(59.2,62.6,"됐어요 어 열려요"),(67.5,71.2,"안 되는 거 아니야 안 열려요 지금 안 열려요"),(76.8,80.6,"전 열리거든요 지금 어디가 변해야 되는 거야 누나 여기 봐야 돼요"),(85.8,89.4,"열어줄래"),(89.4,92.1,"안 돼 확실하게 안 돼"),(91.4,94.5,"확실하게 안 됩니다 여러분 안 되는 건 안 되는 거예요"),(94,98.6,"머리도 똑같이 했고요 다 했는데 확실하게 안 됩니다")]:
    x=A[int(a*16000):int(b*16000)]
    print("##",a,"ASR:"," ".join(s["text"] for s in r.transcribe(x,batch_size=4)["segments"]))
    w=whisperx.align([{"start":0,"end":b-a,"text":t}],m,md,x,"cpu")["word_segments"]
    print(" ".join(f'{q["word"]}[{q.get("start",0)+a:.2f}-{q.get("end",0)+a:.2f}]' for q in w))
