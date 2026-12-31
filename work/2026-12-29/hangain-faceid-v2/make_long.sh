# 2s hook (both faces 75.9, his own line 26.72) + face.mp4 24-98; face.mp4 0s = original 19:00
cd "$(dirname "$0")"
V="fps=30000/1001,setsar=1,tpad=stop_mode=clone:stop_duration=1"
ffmpeg -v error -y -ss 75.9 -t 1.4 -i orig.mp4 -ss 26.72 -t 1.36 -i orig.mp4 -ss 24 -t 74 -i orig.mp4 -filter_complex "[0:v]$V,trim=duration=2,setpts=PTS-STARTPTS[v0];[1:a]aresample=48000,apad,atrim=duration=2,asetpts=PTS-STARTPTS[a0];[2:v]$V,trim=duration=74,setpts=PTS-STARTPTS[v1];[2:a]aresample=48000,apad,atrim=duration=74,asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -c:a aac -b:a 192k long.mp4
