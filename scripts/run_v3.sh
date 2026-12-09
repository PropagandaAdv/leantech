#!/bin/bash
# Render v3: nastro unico (PROFILE=v3). Cartella nuova, file *_v3; riprendibile (salta i file presenti).
cd "$(dirname "$0")/.."
export PROFILE=v3 FRENO_VARIANT=a
OUT=render_v3_nastro-unificato_2026-12-09/_render
P="python3 -I scripts/render_all.py --out $OUT --suffix _v3 --samples 96"
# viste principali dell'assieme (stessi nomi/inquadrature dell'approvato)
$P --only PX0000381686 --views giunzione3,34alta --res 1920x1080
$P --only PX0000381686 --views 34hero --res 3840x2160 --masters
$P --only PX0000381686 --views 34hero --res 1920x1080
$P --only PX0000381686 --skip 34hero,34alta,giunzione3 --res 1920x1080
for c in PX0000380493 PX0000381687 PX0000381735 PX0000381771; do $P --only $c --res 1920x1080; done
for c in PX0000380493 PX0000381687 PX0000381735 PX0000381771; do $P --only $c --views 34 --res 3840x2160 --masters; done
echo V3_RENDER_DONE
