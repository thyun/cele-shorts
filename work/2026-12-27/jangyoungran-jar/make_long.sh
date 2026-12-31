# 2s hook (scream picture 46.80, appraiser's voice 48.66) + src.mp4
cd "$(dirname "$0")"
ffmpeg -v error -y -ss 46.80 -t 1.6 -i src.mp4 -ss 48.66 -t 1.6 -i src.mp4 -i src.mp4 -filter_complex \
"[0:v]fps=30000/1001,setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=duration=2,setpts=PTS-STARTPTS[hv];[1:a]aresample=48000,apad,atrim=duration=2,asetpts=PTS-STARTPTS[ha];[2:v]fps=30000/1001,setsar=1,setpts=PTS-STARTPTS[bv];[2:a]aresample=48000,asetpts=PTS-STARTPTS[ba];[hv][ha][bv][ba]concat=n=2:v=1:a=1[v][a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -c:a aac -b:a 192k long.mp4
