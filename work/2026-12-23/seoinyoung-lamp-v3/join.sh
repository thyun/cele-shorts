cd "$(dirname "$0")"
N="fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=1"
ffmpeg -v error -y -i parts/a.mp4 -i parts/b.mp4 -i parts/d.mp4 -filter_complex "
[0:v]split[hv][av];[hv]trim=start=33.2:duration=1.48,setpts=PTS-STARTPTS,$N,trim=duration=2[v0];
[av]setpts=PTS-STARTPTS,$N,trim=duration=72[v1];[1:v]setpts=PTS-STARTPTS,$N,trim=duration=84[v2];[2:v]setpts=PTS-STARTPTS,$N,trim=duration=20[v3];
[0:a]asplit[ha][aa];[ha]atrim=start=26.92:duration=1.45,asetpts=PTS-STARTPTS,apad,atrim=duration=2[s0];
[aa]apad,atrim=duration=72[s1];[1:a]apad,atrim=duration=84[s2];[2:a]apad,atrim=duration=20[s3];
[v0][s0][v1][s1][v2][s2][v3][s3]concat=n=4:v=1:a=1[vo][so]" -map "[vo]" -map "[so]" -c:v libx264 -preset veryfast -crf 15 -c:a aac -b:a 192k long.mp4
