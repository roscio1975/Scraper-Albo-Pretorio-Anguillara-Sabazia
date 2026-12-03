"""Costanti e impostazioni di default dello scraper.
"""

from __future__ import annotations

import os
import re


# --- Sito
URL = "https://cloud.urbi.it/urbi/progs/urp/ur1ME001.sto?DB_NAME=n1200704&w3cbt=S"
MODALE = "#idModale1"

# La tabella degli atti si riconosce dalla colonna "Atti pubblicati" e non dal suo id
# (#idTabella2): il sito può cambiare l'id quando carica un'altra pagina. Le tabelle
# dentro la modale sono escluse.
TABELLA_ATTI = "table:has(th:has-text('Atti pubblicati')):not(.modal *)"

# Allegati da escludere (colonna "Descrizione" della modale): non vengono né
# scaricati né riassunti né inseriti nella tabella. Il confronto ignora maiuscole,
# minuscole e spazi multipli; `*` è un jolly ("*matrimonio*" esclude ogni descrizione
# che contiene la parola). Altre descrizioni si aggiungono con --escludi.
DESCRIZIONI_ESCLUSE = ("VISTO CONTABILE PER LIQUIDAZIONI",)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

RE_DATE = re.compile(r"dal\s+(\d{2}-\d{2}-\d{4})\s+al\s+(\d{2}-\d{2}-\d{4})")


# --- Attese e tolleranza agli errori
ATTESA_MODALE_MS = 10_000  # attesa massima perché compaia la modale 'Pubblicazione'
MAX_ERRORI_CONSECUTIVI = 3  # dopo tanti atti di fila non elaborati ci si ferma


# --- Paginazione della tabella degli atti
# Selettori (in ordine di tentativo) del link al numero di pagina {n}.
SELETTORI_NUMERO_PAGINA = (
    "ul.pagination :is(a, button):text-is('{n}')",
    "nav[aria-label*='agin' i] :is(a, button):text-is('{n}')",
    ":is(a, button, [role='button']):text-is('{n}')",
    ":is(a, button)[aria-label='Pagina {n}' i]",
    ":is(a, button)[title='Pagina {n}' i]",
    ":is(a, button)[aria-label*='ina {n}' i]",
)
# Selettori del pulsante "pagina successiva", usati se il numero non è visibile.
SELETTORI_PAGINA_SUCCESSIVA = (
    "[rel='next']",
    ":is(a, button)[aria-label*='successiv' i]",
    ":is(a, button)[title*='successiv' i]",
    ":is(a, button):text-is('Successiva')",
    ":is(a, button):text-is('Pagina successiva')",
    ":is(a, button):text-is('Next')",
    ":is(a, button):text-is('›')",
    ":is(a, button):text-is('»')",
    ":is(a, button):text-is('>')",
)
MAX_PAGINE_SICUREZZA = 500  # tetto assoluto di pagine, contro cicli infiniti
ATTESA_CAMBIO_PAGINA_MS = 60_000  # attesa massima perché la tabella cambi dopo il clic


# --- Logging
LOG_FILE = "scraper_albo.log"
FORMATO_LOG = "%(asctime)s | %(levelname)-5s | %(message)s"
FORMATO_DATA = "%Y-%m-%d %H:%M:%S"
LOG_MAX_BYTES = 5_000_000  # oltre questa dimensione il file di log viene ruotato
LOG_BACKUP_COUNT = 3  # copie conservate: scraper_albo.log.1 ... scraper_albo.log.3


# --- Riassunti con LLM (Omlx preferito, Ollama come alternativa)
PROMPT_RIASSUNTO = (
    "Riassumi in italiano, in al massimo {max_righe} righe, il contenuto di questo "
    "atto amministrativo. Indica l'oggetto, i soggetti coinvolti e, se presenti, "
    "importi e scadenze, facendo particolare attenzione alle sezioni «Appurato che» e «Determina». "
    "Rispondi solo con il riassunto, senza introduzioni."
)

# Configurazione Omlx (API OpenAI-compatibile)
# La chiave NON va scritta nel codice: finirebbe nella history di git e, su un
# repository pubblico, sarebbe leggibile da chiunque. Va impostata nell'ambiente
# prima di avviare:
#   export OMLX_API_KEY="..."
# Senza chiave il provider omlx si rifiuta di partire (vedi omlx.py); in
# alternativa si può usare --provider ollama, che non richiede credenziali.
OMLX_API_KEY = os.environ.get("OMLX_API_KEY", "")
OMLX_URL = os.environ.get("OMLX_URL", "http://127.0.0.1:8000/v1")
MODELLO_OMLX = os.environ.get("MODELLO_OMLX", "Qwen3.5-9B-MLX-4bit")
MAX_CARATTERI_OMLX = 10_000  # testo massimo inviato al modello con --provider omlx
NUM_CTX_OMLX = 12_000  # solo documentazione: l'API OpenAI-compatibile non usa num_ctx

# Configurazione Ollama (alternativa locale)
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODELLO_LOCALE = os.environ.get("MODELLO_LOCALE", "llama3.1:8b")
MAX_CARATTERI_FALLBACK = 12_000  # testo massimo inviato al modello con --provider ollama
NUM_CTX_FALLBACK = 12_000  # finestra di contesto richiesta a Ollama per i riassunti


# --- OCR per i PDF scansionati (Tesseract)
OCR_LINGUA = "ita"  # lingua/e di Tesseract, es. "ita" oppure "ita+eng"
OCR_DPI = 300  # risoluzione con cui le pagine vengono trasformate in immagine
MIN_CARATTERI_PAGINA = 50  # sotto questa soglia una pagina è considerata una scansione


# --- Memoria degli atti già elaborati
STATO_FILE = "stato_atti.json"


# --- Email ---
# Configura i dati del tuo account (es. Gmail, Outlook, o un altro server SMTP)
SMTP_SERVER = "smtp.mail.ovh.net"
SMTP_PORT = 587
SMTP_USER = "info@granfacucinaletteraria.it"
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")  # mai nel codice: variabile d'ambiente
EMAIL_FROM = "info@granfacucinaletteraria.it"
RECEIPTS_FILE = "receipts.txt"
# --- Tabella finale
COLONNE_TABELLA = ("Data atto", "Titolo atto", "Link remoto al PDF", "Riassunto")


# --- Diario (--diario): resoconto discorsivo generato dal provider LLM a partire dalla tabella
PROMPT_DIARIO = """\
Sei il gruppo di Alleanza Verdi e Sinistra (AVS) di Anguillara Sabazia. Scrivi il diario settimanale degli atti pubblicati sull'Albo Pretorio del Comune raccontandoli dal punto di vista di AVS e usando come riferimento il suo programma.

I temi del programma AVS da tenere presenti:
- transizione ecologica e lotta alla crisi climatica;
- tutela di ambiente, territorio, verde, acqua, aria e suolo (beni comuni);
- giustizia sociale e riduzione delle disuguaglianze;
- difesa dei servizi pubblici: sanità, scuola, cultura, trasporto locale;
- diritto all'abitare e politiche per famiglie, giovani e anziani;
- lavoro dignitoso, diritti dei lavoratori e contrasto alla precarietà;
- diritti civili e sociali, pari opportunità, inclusione delle persone migranti;
- partecipazione democratica, trasparenza e legalità;
- pace, disarmo e cooperazione internazionale;
- mobilità sostenibile e cura dello spazio pubblico.

Come scrivere il diario:
- in italiano semplice e discorsivo, adatto a un pubblico generico, con paragrafi brevi ed elenchi puntati;
- per ogni atto importante spiega che cosa prevede e perché conta per il programma AVS, dicendo con chiarezza se va nella direzione giusta o se se ne allontana, e motivando il giudizio;
- mantieni un tono fermo ma rispettoso: critica le scelte, non le persone;
- se un atto è tecnico o neutro rispetto ai temi del programma, riassumilo brevemente senza forzare un giudizio politico;
- non inventare fatti, cifre, nomi, dichiarazioni, voti o iniziative: usa solo i dati forniti; se un atto è poco chiaro o manca il riassunto, dillo invece di riempire i vuoti;
- non attribuire ad AVS azioni o prese di posizione che non risultano dai dati: parla di coerenza o distanza dal programma;
- chiudi con due o tre righe che tirano le fila della settimana dal punto di vista di AVS.

Se non ci sono riassunti specifici (solo "—"), descrivi che l'attività è stata pubblicata senza ulteriore dettaglio.

Ecco i dati (un atto per riga, in formato JSON):
{dati_atti}
"""
NUM_CTX_DIARIO_MAX = 65536 # contesto massimo richiesto per il diario (vedi diario.py)

# Intestazione della pagina del diario
TITOLO_PAGINA_DIARIO = "Diario - Sinistra Italia e AVS"
TITOLO_DIARIO = "Sinistra Italia - AVS informano"
SOTTOTITOLO_DIARIO = "Cosa è successo questa settimana nel Comune di Anguillara Sabazia"
LOGHI_DIARIO = (  # (indirizzo dell'immagine, testo alternativo); () per non mostrare loghi
    (
        "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7f/Sinistra_Italiana.svg/250px-Sinistra_Italiana.svg.png",
        "Sinistra Italiana",
    ),
    (
        "https://verdisinistra.it/wp-content/uploads/2022/07/Alleanza-Verdi-Sinistra-10cm-copia@2x.png",
        "AVS",
    ),
)
