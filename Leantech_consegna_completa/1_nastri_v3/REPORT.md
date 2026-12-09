# Leantech – Render v3: unificazione del nastro (2026-12-09)

## Cosa è stato fatto
Il materiale di riferimento del nastro (render `PX0000381782_rete`, materiale `RETE_STD`) è stato applicato a **tutti** i nastri di tutte le scene. Nessun'altra modifica: inquadrature, luci, camera, nomi e formati invariati. File con suffisso `_v3`; i file v2 approvati non sono stati toccati.

## Materiale di riferimento
- File: `scripts/scene.py`, funzione `make_materials`, materiale `RETE_STD`
- Parametri: colore #3B4044 (antracite, RAL 7016), roughness 0.5, sss 0.01, micro 0.05, specular 0.25. Nessuna texture/UV, nessun pattern a moduli, griglia o pattini.
- Profilo `PROFILE=v3`: `RETE_ACC` e `RETE_FRE` ora puntano a `RETE_STD`.

## File rigenerati
- `render_FHD/` – 22 JPG FHD v3 (nastri 380493, 381687, 381735; assieme 381686 con viste hero, 34alta, 34bassa, alto, laterale, giunzione 1-3; FTC 381771)
- `render_4K/` – 5 PNG 4K v3 (380493, 381686 hero, 381687, 381735, 381771)
- `confronto/` – 22 immagini affiancate v2 vs v3
- `glb_nastri/` + `viewer.html` – GLB v3 con visore 3D (381782 e 381774 invariati v2)
- `glb_RAT_layout/` + `visore_layout_RAT.html` – layout collegato, RAT, Z00000005863 (1/2/3 elementi)
- `invariati_v2_riferimento/` – render v2 di 381782 (riferimento) e 381774 (FTC), non rigenerati

## Verifiche
- Ogni immagine aperta e controllata; confronti in `confronto/`.
- 381687 e 381735: già identici alla v3 in v2 (0% pixel diversi).
- 380493: il nastro blu diventa antracite; il resto della scena invariato.
- Tutti i GLB caricati nel visore web senza errori.

## Problemi / note
- Nessun vuoto fra moduli riscontrato sulle mesh.
- Giunzioni dell'assieme: 38/38 verificate a 200%, nessun artefatto; resta uno scalino di 2 mm sul bordo dei raccordi.
- Mancano i CAD di 381782 e 381774: non rigenerati (381782 è il riferimento; 381774 FTC resta in v2).
- Il GLB del layout usa un ingombro semplificato del RAT.

## Da confermare con il cliente
1. Nastri prima blu ora antracite (380493).
2. Le testate delle guide (`PL_BLU`) restano blu.
3. Il freno a pattini non compare più (già assente in v2).
4. Video assieme/360° e clip RAT non rigenerati in questa consegna.

## Aggiornamento
- Layout e RAT: versione ufficiale = V2 (giunzioni collegate, nessuno spazio), in `../2_layout_RAT_V2/`. Il layout V3 con scalino di 2 mm è scartato.
- I GLB dei RAT sono identici a quelli approvati.
- I render 4K non sono inclusi (non richiesti).
