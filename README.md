# Stemroom

App per esercitarsi con la musica, tutta nel browser: separa un brano in **voce, batteria, basso e altro**, cambia velocità e tonalità, ripete una sezione in loop e suona un metronomo agganciato al tempo del brano.

**Apri l'app:** https://montezaga.github.io/stemroom/

## Installare su iPhone

1. Apri il link sopra in **Safari**.
2. Tocca **Condividi** → **Aggiungi alla schermata Home**.
3. Avvia Stemroom dall'icona: si apre a schermo intero e, dopo la prima apertura, funziona anche offline.

## Cosa fa

- **Separazione degli stem:** voce, batteria, basso, altro. Ogni traccia ha muto, solo, volume e pan, più preset come "No vocals" e "Drums + bass".
- **Velocità e tonalità:** velocità dal 50% al 150% senza cambiare tonalità; tonalità ±12 semitoni.
- **Metronomo:** rilevamento automatico del tempo, tap tempo, metri da 2/4 a 7/8, accento sul primo tempo, conteggio iniziale di una battuta.
- **Pratica:** loop A–B agganciato ai beat; "speed trainer" che accelera a ogni ripetizione.
- **Esportazione:** WAV del mix o dei singoli stem, salvabili con il menu Condividi di iOS.

La separazione usa l'elaborazione del segnale, non una rete neurale. Gira interamente sul dispositivo, quindi nessun file viene caricato su un server, ma è meno pulita di servizi come Moises.

## Struttura del repository

```
index.html, sw.js, manifest.webmanifest, icons/, fonts/   l'app pubblicata (GitHub Pages)
source/stemroom.html                                      sorgente unico dell'app
source/build-src/                                         script: build della PWA e icone
ios-app/                                                  progetto Capacitor/Xcode per l'app nativa
```

Dopo una modifica a `source/stemroom.html`, rigenera l'app con:

```bash
python3 source/build-src/build_pwa.py source/stemroom.html .
```

**App nativa (serve un Mac con Xcode):**

```bash
cd ios-app
npm install
npm run sync
npm run open
```

In Xcode imposta il tuo Team e un Bundle Identifier tuo, poi premi Run.
