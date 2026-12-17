cd /home/ubuntu/fse-render; C="-pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
one(){ # dir name wh_av1 wh_h264 
 I="-framerate 30 -i $1/png/%04d.png"; DN="hqdn3d=2:1.5:3:3"; T="out_color_matrix=bt709:out_range=tv:flags=lanczos"
 for crf in 30 32 34 36 38 40 42 45; do ffmpeg -v error -y $I -vf "scale=$3:$T,$DN" -c:v libsvtav1 -preset 4 -crf $crf -svtav1-params tune=0:enable-variance-boost=1:film-grain=6 ${C/yuv420p/yuv420p10le} -an -movflags +faststart $2.av1.mp4 2>/dev/null; s=$(stat -c%s $2.av1.mp4); echo $2 av1 $crf $s; [ $s -lt 1960000 ] && break; done
 b=$((1930*8*1000/7800))
 for p in 1 2; do ffmpeg -v error -y $I -vf "scale=$3:$T,$DN" -c:v libx265 -preset slow -b:v ${b}k $C -tag:v hvc1 -x265-params "log-level=error:pass=$p:stats=$W/x265_$2:aq-mode=3:vbv-maxrate=$((b*4)):vbv-bufsize=$((b*4)):colorprim=bt709:transfer=bt709:colormatrix=bt709" -an -movflags +faststart $2.hevc.mp4; done
 for p in 1 2; do ffmpeg -v error -y $I -vf "scale=$4:$T,$DN" -c:v libx264 -preset veryslow -b:v ${b}k -maxrate $((b*4))k -bufsize $((b*4))k $C -x264-params "aq-mode=3:aq-strength=1.1:deblock=1,1" -an -movflags +faststart -pass $p -passlogfile x264_$2 $2.h264.mp4; done; }
one full_d wide 1920:1080 1600:900; one full_p tall 810:1440 720:1280; ls -l *.h264.mp4 *.hevc.mp4 *.av1.mp4; echo ENCDONE
