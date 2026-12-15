#!/bin/bash
# 6 s synchronisées, puis un arrêt de 3 s sur la terrasse ouest à l’image 475.
set -euo pipefail
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-/tmp}"
police="${POLICE:-/usr/share/fonts/opentype/urw-base35/P052-Roman.otf}"
ffmpeg -v error -xerror -nostdin -y -ss 15.5 -threads 2 -i "$1" -threads 2 -i "$2" \
 -filter_complex_threads 2 -filter_complex "
 [0:v]trim=end_frame=144,setpts=PTS-STARTPTS,split[a][c];
 [1:v]trim=end_frame=144,setpts=PTS-STARTPTS,split[b][d];
 [a]crop=1140:1056:710:8,scale=950:880:flags=lanczos,setsar=1[a1];
 [b]crop=1140:1056:710:8,scale=950:880:flags=lanczos,setsar=1[b1];
 [c]trim=start_frame=103:end_frame=104,setpts=PTS-STARTPTS,crop=760:704:936:362,scale=950:880:flags=lanczos,setsar=1,loop=loop=71:size=1:start=0,setpts=N/(24*TB)[c1];
 [d]trim=start_frame=103:end_frame=104,setpts=PTS-STARTPTS,crop=760:704:936:362,scale=950:880:flags=lanczos,setsar=1,loop=loop=71:size=1:start=0,setpts=N/(24*TB)[d1];
 [a1][c1]concat=n=2:v=1:a=0,setpts=N/(24*TB),pad=960:956:5:72:color=0x101d23[l];
 [b1][d1]concat=n=2:v=1:a=0,setpts=N/(24*TB),pad=960:956:5:72:color=0x101d23[r];
 [l][r]hstack,drawtext=fontfile=$police:text='V19   ·   Avant':fontcolor=0xf5eddc:fontsize=34:x=(960-tw)/2:y=(72-th)/2,
 drawtext=fontfile=$police:text='V20   ·   Versant ouest revu':fontcolor=0xf5eddc:fontsize=34:x=960+(960-tw)/2:y=(72-th)/2,format=yuv420p[v]" \
 -map '[v]' -an -r 24 -frames:v 216 -threads 4 -c:v libx264 -preset medium -crf 15 -maxrate 14500k -bufsize 20000k -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart \
 -metadata 'title=Mont-Saint-Michel | Versant ouest | V19 et V20' -metadata 'comment=Maquette remaniée. Drones-Center / CMN, CC BY 4.0. IGN, Licence Ouverte. © contributeurs OpenStreetMap, ODbL. Poly Haven. Crédits dans le dossier de montage.' "$3"
