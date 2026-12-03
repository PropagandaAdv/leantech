#!/bin/bash
# Video serie CD (assieme PX0000381686): partenza 34alta, 360 gradi, ritorno, zoom fino a 34hero. Materiali v2 (satinati, blu unico, freno variante a).
# Frame in cartella NUOVA (work/video_frames_v2): i frame del video precedente avevano i materiali vecchi. Riprendibile.
cd "$(dirname "$0")/.."
export PROFILE=v2 FRENO_VARIANT=a
python3 -I scripts/video_orbit_zoom.py --fps 25 --orbit 9 --hold 1 --zoom 4 --res 1920x1080 --samples 16 --frames-dir work/video_frames_v2
N=$(ls work/video_frames_v2/frame_*.jpg 2>/dev/null | wc -l)
if [ "$N" -ge 350 ]; then
  O=Leantech_render_correzioni_2026-12-03
  ffmpeg -y -loglevel error -framerate 25 -i work/video_frames_v2/frame_%04d.jpg -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -movflags +faststart $O/serieCD_360_zoom_v1.mp4
  ffmpeg -y -loglevel error -framerate 25 -i work/video_frames_v2/frame_%04d.jpg -vf scale=1280:720 -c:v libx264 -preset veryfast -crf 28 -pix_fmt yuv420p -movflags +faststart $O/web/serieCD_360_zoom_v1_web.mp4
  echo VIDEO2_DONE
fi
