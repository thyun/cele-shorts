# 2s hook (laughing picture 1079.75, her voice 1074.55) + excerpts of orig.mp4 at 14-22, 818-842, 980-986, 1040-1092
cd "$(dirname "$0")"
I="-ss 1079.75 -t 1.4 -i orig.mp4 -ss 1074.55 -t 1.4 -i orig.mp4 -ss 14 -t 8 -i orig.mp4 -ss 818 -t 24 -i orig.mp4 -ss 980 -t 6 -i orig.mp4 -ss 1040 -t 52 -i orig.mp4"
F="[0:v]fps=30000/1001,setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=duration=2,setpts=PTS-STARTPTS[v0];[1:a]aresample=48000,apad,atrim=duration=2,asetpts=PTS-STARTPTS[a0];"
n=1; for d in 8 24 6 52; do i=$((n+1)); F="$F[$i:v]fps=30000/1001,setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=duration=$d,setpts=PTS-STARTPTS[v$n];[$i:a]aresample=48000,apad,atrim=duration=$d,asetpts=PTS-STARTPTS[a$n];"; n=$((n+1)); done
ffmpeg -v error -y $I -filter_complex "$F[v0][a0][v1][a1][v2][a2][v3][a3][v4][a4]concat=n=5:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -c:a aac -b:a 192k long.mp4
