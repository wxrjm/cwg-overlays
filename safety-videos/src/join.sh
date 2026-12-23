set -e
join(){ k=$1; n=$2; name=$3; rm -f $k.txt; for i in $(seq 0 $((n-1))); do echo "file 'seg/$k$i.mp4'" >> $k.txt; done
ffmpeg -y -loglevel error -f concat -safe 0 -i $k.txt -i $k.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart "$name.mp4"; ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,nb_frames -of compact "$name.mp4"; }
join tornado 6 "CWG Tornado Safety"; join flood 5 "CWG Flood Safety"; join storm 6 "CWG Thunderstorm Safety"
