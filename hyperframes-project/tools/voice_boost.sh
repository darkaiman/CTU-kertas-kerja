#!/usr/bin/env bash
# usage: voice_boost.sh vocals.wav instrumental.wav out.wav [music_db=-14]
set -e
VOC=$1; INST=$2; OUT=$3; MDB=${4:--14}
ffmpeg -v error -y -i "$VOC" -i "$INST" -filter_complex "
[0:a]pan=mono|c0=0.5*c0+0.5*c1,highpass=f=90,lowpass=f=11000,afftdn=nf=-32:nr=8,
dynaudnorm=f=150:g=9:m=18:p=0.9:s=12,
equalizer=f=220:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=4,equalizer=f=6500:t=q:w=1.2:g=1.5,
acompressor=threshold=-22dB:ratio=3:attack=4:release=90:makeup=3,
pan=stereo|c0=c0|c1=c0,asplit=2[v][sc];
[1:a]volume=${MDB}dB[m];
[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=450:makeup=1[md];
[v][md]amix=inputs=2:normalize=0:duration=first,
loudnorm=I=-15:TP=-1.5:LRA=9[out]" -map "[out]" -ar 48000 "$OUT"
