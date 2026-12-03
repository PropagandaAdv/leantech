# Leantech – Interpretazione delle correzioni (FASE 1)
Data: 2026-12-03 · Stato: **da validare con Fernando prima dei render definitivi**

## 0. Cosa mi manca (blocca la verifica completa)
Nell'ambiente di lavoro NON ho trovato: gli screenshot annotati della mail del 02/12 (layout con riquadri rossi/verdi e linee nere; due frame RAT con frecce rosse e linee nere), la cartella del 30/11, la trascrizione della telefonata, un DWG leggibile (libreria di lettura non installabile). Le variabili del brief (SOFTWARE_RENDER, CARTELLA_*, FILE_ANNOTAZIONI) non erano compilate.
Quanto segue si basa solo sul testo del brief: ogni punto non verificabile sulle immagini è marcato **INFERENZA**.

## 1. Layout – raccordo nastri 30° ↔ RAT  (fig1_layout_raccordo_prima_dopo.png)
| Annotazione (come descritta nel brief) | Cosa indica | Modifica implicata | Stato |
|---|---|---|---|
| Frecce/traslazione dei nastri a 30° | spostare ogni nastro lungo il proprio asse | testata del nastro a filo del bordo laterale del RAT; angolo 30° invariato; nessun vuoto/sovrapposizione | indicato dal brief |
| Linee nere | percorso dei colli | il collo deviato passa dalla linea principale al nastro a 30° esattamente sul RAT | da verificare sugli screenshot |
| Riquadri verdi (anello a sinistra) | tratti di nastro da spostare/unire | stessa logica del RAT; se non applicabile → dubbio, non invento | **INFERENZA** |
| Riquadri rossi del layout | zone da correggere (la mail non li spiega) | vedi dubbio D1 | **INFERENZA** |

Stato attuale (render L2): i nastri a 30° partono a monte del RAT con triangoli di stacco sul bordo della linea; non toccano il RAT. Proposta: parallelogramma con testata sul lato del RAT, superficie grigia continua (stesso materiale della linea principale = "un'unica banda grigia"), offset uniforme su tutta la serie.

## 2. Modulo RAT – movimenti  (fig2_modulo_RAT_percorsi.png)
- Attuale (clip 3 s): il collo percorre una **diagonale a 30°** sul modulo → da eliminare.
- **A** nessun comando: collo dritto lungo l'asse longitudinale del modulo.
- **B** comando: traslazione laterale a 90° verso uno dei due lati, senza curve né rotazione del collo.
- Ruote: nel CAD tutte le ruote ruotano sul piano dell'asse del modulo (0°); solo le ruote di estremità sono ~10°/80°/103°. Non è modellato uno sterzo: **non invento** l'orientamento delle ruote durante B (segnalato come limite).

## 3. Serie CD
Gli still `34alta`, `34hero_4K`, `giunzione3` v2 esistono già (blu uniforme, alluminio e inox satinati, freno grigio variante A). Verranno rinominati `serieCD_*_v2` dopo ricontrollo. Il video 360°+zoom è in rendering con i materiali v2.

## 4. Dubbi aperti (per Fernando)
- **D1** Cosa indicano esattamente i riquadri rossi del layout (zone da correggere? nastri da eliminare? da ridisegnare)?
- **D2** "Tre elementi collegati": linea principale → RAT → nastro 30°, confermi?
- **D3** I nastri in ingresso (a ventaglio) hanno un RAT proprio o si innestano direttamente sulla linea?
- **D4** Anello a sinistra (riquadri verdi): quale tratto va unito a quale? Il DWG prevale sul render.
- **D5** Movimento B: quale lato è ingresso e quale uscita? Entrambi i lati per i render?
- **D6** Scala del layout: ho assunto lato lungo RAT 1134 mm = larghezza linea principale; verificare col DWG.
- **D7** Passo/offset uniforme dei nastri: va bene l'offset determinato dal bordo del RAT (nessun valore da DWG disponibile)?

## 5. Prossimi passi
1. Invio di questo documento a Fernando (+ richiesta degli screenshot annotati/DWG leggibile).
2. Dopo conferma: Fase 2 (layout + film), Fase 3 (clip A e B), verifica a zoom 200% di ogni giunzione.
