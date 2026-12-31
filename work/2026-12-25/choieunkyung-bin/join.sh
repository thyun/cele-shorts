# long.mp4 = hook (bottom-of-the-bin shot 16.55 s + "이게 뭐냐면" said 3 s earlier) padded to 2 s + src.mp4
cd "$(dirname "$0")"
N="fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=2"
ffmpeg -v error -y -i src.mp4 -filter_complex "
[0:v]split[hv][av];[hv]trim=start=16.55:duration=0.8,setpts=PTS-STARTPTS,$N,trim=duration=2[v0];
[av]setpts=PTS-STARTPTS,$N,trim=duration=35[v1];
[0:a]asplit[ha][aa];[ha]atrim=start=13.58:duration=0.76,asetpts=PTS-STARTPTS,apad,atrim=duration=2[s0];
[aa]apad,atrim=duration=35,asetpts=PTS-STARTPTS[s1];
[v0][s0][v1][s1]concat=n=2:v=1:a=1[vo][so]" -map "[vo]" -map "[so]" -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p -c:a aac -b:a 192k long.mp4
