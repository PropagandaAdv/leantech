# Layout RAT collegato v3 – movimento a 30° e zona di ricircolo

Data: 2026-12-11. Base: film V2 approvato (`layout_RAT_collegato_v2`). Cambiano solo le due cose richieste; materiali, nastri (nastro unico), luci, camera, sfondo, durata (10 s), fps (24) e formati sono quelli della V2. Nessun file V2 è stato sovrascritto.

## Limite da dichiarare subito
Le tre immagini di riferimento del cliente (`ref1`, `ref2`, `ref3`) **non erano disponibili nell'ambiente di lavoro** (nessun file `ref*.png`): ho lavorato solo dal testo del prompt, come già nella fase 1. Quanto non è deducibile dal testo è marcato `[ASSUNZIONE]`.

## 1. Movimento sul RAT a 30°
**Implementazione.** `scripts/ring_motion.py` definisce le traiettorie come polilinee continue percorse a velocità costante. Il collo deviato viaggia dritto sulla linea principale, entra nel RAT dal bordo e da lì va a 30° rispetto alla linea fino ad allinearsi con l'asse del nastro inclinato (retta a 30°, poi la curva a 90° già presente nel ramo). L'unico raccordo è un arco breve (R = 0,8 m) 0°→30° centrato sul bordo d'ingresso del RAT. Non c'è mai un tratto con moto solo laterale e nessun cartone si ferma.

**Angolo misurato.** Dalle posizioni reali degli oggetti nella scena Blender (file `anteprima/posizioni_scena.csv`, 97 frame di anteprima): traiettoria sul RAT **30,00°** (collo 1) e **29,99°** (collo 2); direzione del moto sempre tra 0° e 30°, mai 90°. Velocità min/max **0,700/0,700 m/s**. Nessuna sovrapposizione tra cartoni in tutti i 240 frame (controllo con rettangoli orientati e margine 3 cm).

**Cartoni.** Su RAT 0: tre cartoni uno dopo l'altro a passo ~0,9 m (deviato, dritto, deviato). Il cartone non deviato attraversa il RAT dritto senza rallentare. Il cartone dritto viaggia a quota diversa dai deviati, quindi non si tocca nemmeno nel punto di deviazione. Gli stessi movimenti a 30° sono applicati ai RAT nuovi dell'anello (vedi sotto).

**Orientamento del cartone `[ASSUNZIONE]`.** Sul RAT trasla in obliquo senza ruotare su sé stesso; dopo il RAT si allinea gradualmente (0,8 m) al nastro inclinato.
**Quota di marcia sulla linea `[ASSUNZIONE]`.** Il cartone deviato viaggia sulla linea a 0,346 m dall'asse: è la quota per cui la retta a 30° dal bordo del RAT cade esattamente sull'asse del nastro inclinato (nessuna correzione laterale dopo il RAT).
**Velocità `[ASSUNZIONE]`.** 0,70 m/s costante (il cliente non ne indica una).

## 2. Zona di ricircolo
**Cosa è stato aggiunto**, a entrambe le estremità dell'anello: un RAT sulla linea principale (stesso modello Z00000005863 a 3 elementi dei RAT dello smistamento, stesse istanze) e una via inclinata a 30° lunga 0,70 m che dal bordo del RAT si raccorda tangenzialmente alla curva dell'anello. Il piano del nastro è continuo (stesso taglio a parallelogramma delle uscite dello smistamento), le sponde sono interrotte esattamente sull'apertura e chiuse con gli stessi cunei di raccordo; nessuna fessura visibile.
**Componenti riusati**: modello RAT reale, generatore di nastri/sponde/cunei del layout, materiali V2. Nessun componente nuovo.
**Senso di marcia scelto `[ASSUNZIONE, dedotto]`**: orario (visto dall'alto, linea principale verso destra). **Ingresso** al RAT a valle (x = 33,75 m): la via inclinata va in avanti (−30°) e si innesta sull'arco di destra; **uscita** al RAT a monte (x = 19,25 m): la via inclinata risale a +30° e immette sulla linea principale in avanti. Deduzione: la linea principale scorre verso +x (ventaglio in ingresso a sinistra, smistamento a destra) e una via a 30° può solo divergere o confluire *in avanti*; solo il senso orario permette di raccordarla tangenzialmente alle curve esistenti, che restano invariate come forma e posizione. È un anello di ricircolo (preleva a valle, riporta a monte).
**Cartoni nell'anello**: uno entra (da RAT in ingresso, a 30°), uno esce e rientra in linea (dal RAT in uscita, a 30°). Partono da posizioni ferme già visibili dal primo frame: nessuno compare o sparisce. Per non sovrapporli ai cartoni fermi, ho liberato i corridoi percorsi dai cartoni animati (a monte di RAT 0 e dell'uscita anello): gli altri cartoni fermi restano dove erano nella V2 (stesso seme casuale).

## File consegnati (cartella `layout_RAT_collegato_v3/`)
- `layout_RAT_collegato_v3.mp4` master 1920x1080, 24 fps, 10,0 s, H.264 (4,6 MB); `layout_RAT_collegato_v3_web.mp4` 1280x720, stessi fps/durata, H.264 `-preset veryfast` (0,6 MB)
- `anteprima_RAT_30gradi.mp4`: solo punto RAT 0, vista dall'alto (sinistra) e 3/4 (destra), 4 s, 640x360 per vista; posizioni dalla scena in `anteprima/posizioni_scena.csv`
- `still/`: `layout_L1_FHD.jpg` (vista intera a volo d'angelo), `layout_L2_FHD.jpg`, `layout_L6_FHD.jpg` (come V2) + dettaglio ricircolo: `layout_RC_FHD.jpg` (zona intera), `layout_RCin_FHD.jpg` (RAT di ingresso), `layout_RCout_FHD.jpg` (RAT di uscita). 1920x1080, 96 campioni come V2
- `confronto_v2_v3/`: 6 frame affiancati V2 | V3 | differenze + `differenze.txt`
- Script: `scripts/ring_motion.py`, `layout_build_ring.py`, `layout_film_ring.py`, `ring_compare.py`, `run_ring_stills.sh`
Gli still V2 restano invariati in `render_v2_2026-11-24/`; i nuovi sono solo in `still/`.

## Verifiche eseguite
1. **Frame prima/durante/dopo la deviazione su tre RAT** (RAT 0, ingresso e uscita anello): traiettoria a 30° e non a 90°, nessuna sosta, nessuna compenetrazione tra cartoni o con le guide (controllo numerico su tutti i 240 frame + controllo visivo dei frame).
2. **Confronto V2/V3** a pari inquadratura (`confronto_v2_v3/`): le differenze sono solo anello/RAT nuovi e cartoni animati. Esempio frame 0: 0,17 % dei pixel, tutti nella zona anello; la zona di smistamento a destra è identica (frame 60: nessuna differenza oltre x = 891 px). Il confronto è con il film V2 compresso H.264 (soglia 40/255).
3. **Anello**: RAT a entrambe le estremità, vie inclinate raccordate alle curve, piano e sponde continui (still `RCin`/`RCout` a piena risoluzione), nessuna fessura visibile; nessun cartone compare o sparisce (tutti partono fermi da posizioni visibili nel primo frame).
4. **Video web riguardato per intero** (contact sheet a 2 fps + decodifica completa senza errori): nessuno scatto o glitch.

## Limiti
- Il film è renderizzato a 8 campioni come la V2, quindi lo stesso livello di rumore residuo.
- Il fallback statico non è scattato: il moto a 30° è risultato credibile (nessuna collisione, nessuno scatto).

## Da confermare con il cliente
1. Senso di marcia dell'anello (orario) e posizione dei due RAT (dedotti dalla geometria, senza i `ref`).
2. Velocità e passo dei cartoni (0,70 m/s, ~0,9 m), non indicati.
3. Orientamento del cartone sul RAT (traslazione senza rotazione).
4. Le curve dell'anello non sono state modificate; i cartoni fermi sull'anello sono ricalcolati (percorso più lungo di 0,7 m per lato).
