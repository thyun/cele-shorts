one(){ yt-dlp -q --no-warnings -f "bv*[height<=854]+ba/b" --merge-output-format mp4 --write-auto-subs --sub-langs "ko-orig,ko" --sub-format json3 --write-info-json -o "v/$1.%(ext)s" "https://www.youtube.com/watch?v=$1"; 
ffmpeg -v error -y -i v/$1.mp4 -vf "fps=1/2,scale=200:-1,tile=9x2" -frames:v 1 v/$1.jpg
echo "$1 cuts=$(ffmpeg -i v/$1.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -c pts_time) dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 v/$1.mp4)"; }
