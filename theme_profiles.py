"""Musical identities shared by the library renderer and suona's selector."""
DEFAULT_THEME = 'INFO'
# All melody and chord pitches remain within the C-major pitch collection.
CHORDS = {
    'C': (60, 64, 67), 'F': (53, 57, 60), 'G7': (55, 59, 62, 65),
    'Am': (45, 48, 52), 'Dm': (50, 53, 57), 'Bdim': (47, 50, 53),
    'Gsus4': (55, 60, 62), 'Gsus2': (55, 57, 62),
    'Cmaj7': (48, 52, 55, 59), 'Fmaj7': (53, 57, 60, 64),
    'Dm7': (50, 53, 57, 60), 'C6': (48, 52, 55, 57), 'Am7': (45, 48, 52, 55),
}
PROFILES = {
    'SUCCESS': {
        'label': 'Successo', 'alarms': [1, 3, 14, 20],
        'description': 'Campane luminose, salita melodica e cadenza maggiore conclusiva.',
        'timbre': 'campane luminose', 'transpose': 0,
        'partials': [(1, 1), (2, .22), (3, .10), (4, .04)],
        'attack': .008, 'decay': 3.2, 'sustain': .15, 'tremolo': 0,
        'vibrato': 0, 'chord_style': 'strum', 'chord_gain': .34,
        'chords': ['C', 'F', 'G7', 'C'],
    },
    'ERROR': {
        'label': 'Errore', 'alarms': [5, 11, 18],
        'description': 'Legno grave, motivi discendenti, accordi minori e doppio accento.',
        'timbre': 'legno grave', 'transpose': -12,
        'partials': [(1, 1), (2, .05), (3, .30), (5, .10)],
        'attack': .012, 'decay': 4.0, 'sustain': .10, 'tremolo': 0,
        'vibrato': 0, 'chord_style': 'double', 'chord_gain': .40,
        'chords': ['Am', 'Bdim', 'Dm', 'Am'],
    },
    'WARNING': {
        'label': 'Avvertimento', 'alarms': [8, 10, 15],
        'description': 'Ancia pulsata, note alternate e armonia sospesa senza risoluzione.',
        'timbre': 'ancia pulsata', 'transpose': -12,
        'partials': [(1, 1), (2, .30), (3, .18), (5, .08)],
        'attack': .018, 'decay': 2.0, 'sustain': .42, 'tremolo': 3.5,
        'vibrato': 0, 'chord_style': 'slow_pulse', 'chord_gain': .32,
        'chords': ['Gsus4', 'G7'],
    },
    'ALARM': {
        'label': 'Allarme', 'alarms': [6, 12, 19],
        'description': 'Synth brillante, pulsazioni rapide e alternanza di accordi in tensione.',
        'timbre': 'synth pulsante', 'transpose': 0,
        'partials': [(1, 1), (2, .28), (3, .25), (5, .14), (7, .07)],
        'attack': .008, 'decay': 1.5, 'sustain': .55, 'tremolo': 7.0,
        'vibrato': 0, 'chord_style': 'fast_pulse', 'chord_gain': .36,
        'chords': ['Bdim', 'G7'],
    },
    'INFO': {
        'label': 'Informazione', 'alarms': [2, 7],
        'description': 'Marimba morbida e accordi maggiori di settima, discreti e distesi.',
        'timbre': 'marimba morbida', 'transpose': 0,
        'partials': [(1, 1), (2, .10), (3, .04)],
        'attack': .012, 'decay': 5.0, 'sustain': .12, 'tremolo': 0,
        'vibrato': 0, 'chord_style': 'pad', 'chord_gain': .24,
        'chords': ['Cmaj7', 'Fmaj7', 'Cmaj7'],
    },
    'QUESTION': {
        'label': 'Domanda', 'alarms': [4, 16, 17],
        'description': 'Flauto ascendente e arpeggio sospeso, con finale aperto.',
        'timbre': 'flauto ascendente', 'transpose': 0,
        'partials': [(1, 1), (2, .035), (3, .06)],
        'attack': .04, 'decay': 1.5, 'sustain': .62, 'tremolo': 0,
        'vibrato': .0025, 'chord_style': 'strum', 'chord_gain': .22,
        'chords': ['Fmaj7', 'Dm7', 'Gsus2'],
    },
    'WAIT': {
        'label': 'Attesa', 'alarms': [9, 13],
        'description': 'Pizzicato soffice e ostinato regolare, senza accenti urgenti.',
        'timbre': 'pizzicato soffice', 'transpose': -12,
        'partials': [(1, 1), (2, .08), (3, .025)],
        'attack': .008, 'decay': 7.0, 'sustain': .06, 'tremolo': 0,
        'vibrato': 0, 'chord_style': 'pluck', 'chord_gain': .20,
        'chords': ['C6', 'Am7'],
    },
}
THEMES = tuple(PROFILES)
ALARM_THEMES = {number: theme for theme, profile in PROFILES.items() for number in profile['alarms']}
assert sorted(ALARM_THEMES) == list(range(1, 21))

# Refine the existing numbered motifs while retaining their note counts/rhythms.
MELODIES = {
    4: [72, 76, 74, 77, 76, 79, 81, 83],
    5: [76, 74, 72, 71, 69],
    6: [79, 83, 79, 83, 77, 83, 79, 83, 77, 79],
    8: [79, 79, 81, 79, 77, 79],
    9: [72, 76, 79, 76, 72, 76],
    10: [79, 81, 79, 77, 79, 81, 79, 77, 79],
    11: [76, 72, 71, 69, 69],
    12: [83, 77, 83, 77, 79, 83, 77, 83, 79, 83],
    13: [72, 76, 79, 76, 72, 74, 77, 74, 72],
    15: [77, 79, 77, 79, 81, 79, 77, 79],
    16: [72, 76, 79, 81, 83],
    17: [72, 74, 76, 74, 77, 79, 81, 83],
    18: [79, 76, 74, 72, 71, 69],
    19: [79, 83, 77, 83, 79, 83, 77, 83, 79, 84],
}
NAMES = {
    2: 'Messaggio', 3: 'Conferma', 4: 'Domanda', 5: 'Operazione fallita',
    6: 'Allarme', 7: 'Informazione', 8: 'Attenzione', 9: 'Attesa',
    10: 'Verifica richiesta', 11: 'Errore rilevato', 12: 'Urgenza',
    13: 'Elaborazione', 15: 'Prudenza', 16: 'In attesa di risposta',
    17: 'Confermi?', 18: 'Interruzione', 19: 'Intervento immediato', 20: 'Vittoria',
}

# Preserve the original twenty global IDs, extending each theme to twelve entries.
BASE_IDS = {theme: list(profile['alarms']) for theme, profile in PROFILES.items()}
next_id = 21
for theme, profile in PROFILES.items():
    while len(profile['alarms']) < 12:
        profile['alarms'].append(next_id)
        ALARM_THEMES[next_id] = theme
        next_id += 1
