#!/bin/bash
# Still del layout v3 (anello completato): stessi formati degli still v2 (FHD jpg, 96 campioni) + dettaglio zona di ricircolo
cd "$(dirname "$0")/.."
O=layout_RAT_collegato_v3/still
mkdir -p $O
python3 -I scripts/layout_build_ring.py --views L1,L2,L6,RC,RCin,RCout --res 1920x1080 --samples 96 --out $O
echo STILLS_DONE
