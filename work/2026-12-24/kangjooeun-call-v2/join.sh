# long.mp4 = hook (phone-up shot + the line said 1 s earlier in the same moment) + the clip from 2 s
cd "$(dirname "$0")"
N="fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=1"
ffmpeg -v error -y -i ../concepts/kang_call.mp4 -filter_complex "
[0:v]split[hv][av];[hv]trim=start=30.6:duration=1.12,setpts=PTS-STARTPTS,$N,trim=duration=2[v0];
[av]setpts=PTS-STARTPTS,$N,trim=duration=94[v1];
[0:a]asplit[ha][aa];[ha]atrim=start=29.56:duration=1.12,asetpts=PTS-STARTPTS,apad,atrim=duration=2[s0];
[aa]atrim=duration=94,asetpts=PTS-STARTPTS[s1];
[v0][s0][v1][s1]concat=n=2:v=1:a=1[vo][so]" -map "[vo]" -map "[so]" -c:v libx264 -preset veryfast -crf 15 -c:a aac -b:a 192k long.mp4
