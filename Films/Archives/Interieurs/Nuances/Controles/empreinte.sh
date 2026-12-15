set -e
ffmpeg -nostdin -y -loglevel error -xerror -threads 4 -i "$1" -filter_threads 1 -map 0:v -c:v rawvideo -threads 1 -pix_fmt yuv420p10le -f framemd5 "$2.md5" -map 0:v -vf 'scale=320:134:flags=area:in_color_matrix=bt709,format=rgb24' -c:v rawvideo -threads 1 -f rawvideo - | python3 mesures.py "$2"
