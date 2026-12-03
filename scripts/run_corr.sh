#!/bin/bash
# Correzioni 02/12: film layout collegato + clip RAT A/B (resumabile: salta i frame esistenti) + poi video serie CD
cd /home/user/leantech; export PROFILE=v2 FRENO_VARIANT=a
python3 -I scripts/layout_film.py --fps 24 --res 1920x1080 --samples 8 --dir work/film_v3 && echo FILM_DONE
for code in Z3elementi Z1elemento; do for mv in A B; do
  python3 -I scripts/rat_anim.py $code --move $mv --secs 4 --fps 24 --res 1920x1080 --samples 8 && echo CLIP_DONE $code $mv
done; done
bash scripts/run_video_v2.sh
echo CORR_ALL_DONE
