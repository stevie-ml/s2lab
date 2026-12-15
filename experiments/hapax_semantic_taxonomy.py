"""
Hapax Semantic Taxonomy: What KINDS of words are hapaxes in each era?

Building on hapax_legomena_s2.py (which showed hapaxes have S2 = +1.74),
this experiment asks: what semantic fields do hapax tokens belong to?
Do Romantic poets favor Nature hapaxes while Modernists favor Urban ones?
Does the semantic field of a hapax predict how surprising it is?

Method:
- Load corpus, identify hapax tokens per poem (frequency=1)
- Classify hapax tokens into 10 semantic fields via keyword matching
- Group by era: which fields dominate each era's hapax vocabulary?
- Correlate semantic field with S2: do some fields produce higher deviation?
- The "unclassified" residue reveals what eludes our taxonomy
"""

import json
import re
from collections import defaultdict, Counter
import statistics

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH = "results/hapax_semantic_taxonomy.json"

ARTIFACT_TOKENS = {'\n', ' \n', '\n\n', ' –', ' —', '–', '—'}

STOPWORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'of',
    'for', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
    'been', 'has', 'have', 'had', 'do', 'did', 'does', 'not', 'no', 'nor',
    'that', 'this', 'it', 'its', 'i', 'my', 'me', 'we', 'our', 'you', 'your',
    'he', 'she', 'his', 'her', 'they', 'their', 'them', 'who', 'what', 'which',
    'will', 'would', 'could', 'should', 'may', 'might', 'shall', 'must',
    'up', 'out', 'all', 'so', 'if', 'then', 'when', 'where', 'how', 'why',
    'more', 'than', 'can', 'into', 'upon', 'o', 'th', 'thou', 'thee', 'thy',
    'yet', 'still', 'now', 'even', 'just', 'one', 'two', 'like', 'too', 'also',
}

# Semantic field keyword sets (lowercase, stripped)
FIELDS = {
    "nature": {
        'tree', 'trees', 'flower', 'flowers', 'grass', 'leaf', 'leaves', 'branch',
        'branches', 'root', 'roots', 'river', 'stream', 'ocean', 'sea', 'wave',
        'waves', 'shore', 'hill', 'hills', 'mountain', 'mountains', 'valley',
        'forest', 'wood', 'woods', 'meadow', 'field', 'fields', 'garden', 'gardens',
        'bird', 'birds', 'wind', 'rain', 'snow', 'ice', 'cloud', 'clouds', 'sky',
        'sun', 'moon', 'star', 'stars', 'stone', 'stones', 'earth', 'soil', 'sand',
        'water', 'fire', 'air', 'spring', 'summer', 'autumn', 'winter', 'dawn',
        'dusk', 'twilight', 'night', 'morning', 'evening', 'noon', 'rose', 'roses',
        'oak', 'pine', 'elm', 'ash', 'thorn', 'moss', 'fern', 'blossom', 'bloom',
        'bee', 'bees', 'bee', 'moth', 'butterfly', 'hawk', 'crow', 'sparrow',
        'robin', 'swallow', 'nightingale', 'dove', 'eagle', 'wren', 'thrush',
        'fox', 'deer', 'wolf', 'bear', 'fish', 'lake', 'pond', 'brook', 'cliff',
        'horizon', 'landscape', 'wilderness', 'island', 'coast', 'tide', 'storm',
        'fog', 'mist', 'frost', 'dew', 'thunder', 'lightning', 'rainbow', 'petal',
        'petals', 'stem', 'seeds', 'seed', 'bark', 'bough', 'boughs', 'grove',
        'heath', 'moor', 'moorland', 'glen', 'dell', 'thicket', 'copse',
        'verdant', 'sylvan', 'arbor', 'arbour', 'wildflower', 'snowflake',
    },
    "body": {
        'hand', 'hands', 'eye', 'eyes', 'face', 'heart', 'blood', 'bone', 'bones',
        'arm', 'arms', 'leg', 'legs', 'foot', 'feet', 'finger', 'fingers', 'lip',
        'lips', 'mouth', 'tongue', 'ear', 'ears', 'hair', 'skin', 'flesh', 'body',
        'breast', 'breasts', 'chest', 'head', 'brow', 'cheek', 'cheeks', 'neck',
        'throat', 'shoulder', 'shoulders', 'knee', 'knees', 'back', 'spine',
        'breath', 'breathing', 'pulse', 'tear', 'tears', 'sweat', 'vein', 'veins',
        'muscle', 'sinew', 'wrist', 'ankle', 'thigh', 'hip', 'rib', 'ribs',
        'jaw', 'temple', 'forehead', 'nape', 'palm', 'palms', 'heel', 'heels',
        'womb', 'belly', 'navel', 'tongue', 'eyelid', 'eyelids', 'nostril',
    },
    "death_loss": {
        'death', 'die', 'dying', 'dead', 'grave', 'tomb', 'burial', 'bury',
        'coffin', 'corpse', 'ghost', 'spirit', 'soul', 'mourn', 'mourning',
        'grief', 'grieve', 'loss', 'lost', 'gone', 'absence', 'absent',
        'memorial', 'elegy', 'lament', 'woe', 'sorrow', 'tears', 'weep',
        'fade', 'fading', 'perish', 'perished', 'vanish', 'vanished', 'end',
        'ending', 'final', 'last', 'forever', 'eternal', 'eternity', 'silence',
        'ashes', 'ruin', 'ruins', 'decay', 'rot', 'rotting', 'dust', 'bones',
        'requiem', 'dirge', 'urn', 'shroud', 'pall', 'pallor', 'mortal',
        'mortality', 'immortal', 'immortality', 'shadow', 'shadows',
    },
    "love_desire": {
        'love', 'lover', 'lovers', 'beloved', 'desire', 'longing', 'passion',
        'kiss', 'kisses', 'embrace', 'touch', 'hold', 'tender', 'tenderness',
        'sweet', 'gentle', 'softly', 'whisper', 'caress', 'devotion', 'faithful',
        'ache', 'yearning', 'adore', 'adoration', 'fond', 'affection', 'warm',
        'warmth', 'intimate', 'intimacy', 'darling', 'dear', 'dearest', 'beloved',
        'mistress', 'bride', 'bridegroom', 'marriage', 'wed', 'wedding',
        'betrothed', 'courtship', 'romance', 'romantic', 'infatuation', 'entwined',
        'joined', 'union', 'bonding', 'entangled', 'tryst', 'paramour',
    },
    "time_memory": {
        'time', 'times', 'year', 'years', 'day', 'days', 'hour', 'hours',
        'moment', 'moments', 'past', 'present', 'future', 'memory', 'memories',
        'remember', 'remembered', 'forgotten', 'forgetting', 'ago', 'once',
        'ancient', 'old', 'young', 'childhood', 'age', 'youth', 'aging',
        'century', 'centuries', 'millennia', 'history', 'historical', 'era',
        'epoch', 'era', 'generation', 'eternal', 'transient', 'fleeting',
        'long', 'brief', 'instant', 'eternity', 'duration', 'passing',
        'yesterday', 'tomorrow', 'today', 'meanwhile', 'meanwhile', 'since',
        'before', 'after', 'while', 'during', 'until', 'forever', 'always',
        'never', 'seldom', 'recollection', 'reminisce', 'nostalgia',
    },
    "spiritual_transcendent": {
        'god', 'gods', 'goddess', 'divine', 'heaven', 'angel', 'angels',
        'holy', 'sacred', 'prayer', 'pray', 'soul', 'spirit', 'spiritual',
        'eternal', 'infinite', 'paradise', 'blessing', 'grace', 'mercy',
        'glory', 'glorify', 'worship', 'faith', 'salvation', 'sanctify',
        'hallowed', 'celestial', 'paradise', 'saint', 'saints', 'prophet',
        'prophets', 'scripture', 'psalm', 'biblical', 'eden', 'eden',
        'transcendence', 'transcendent', 'mystical', 'mysticism', 'sublime',
        'ineffable', 'numinous', 'void', 'cosmos', 'cosmos', 'infinite',
        'universe', 'creation', 'creator', 'almighty', 'thou', 'thee',
        'temple', 'altar', 'incense', 'cathedral', 'chapel', 'hymn',
    },
    "urban_industrial": {
        'city', 'cities', 'street', 'streets', 'road', 'roads', 'town',
        'house', 'houses', 'door', 'doors', 'window', 'windows', 'wall',
        'walls', 'bridge', 'bridges', 'tower', 'towers', 'building', 'buildings',
        'machine', 'machines', 'factory', 'factories', 'industry', 'industrial',
        'smoke', 'smog', 'noise', 'traffic', 'crowd', 'crowds', 'market',
        'shop', 'store', 'newspaper', 'telephone', 'car', 'train', 'subway',
        'electric', 'electricity', 'light', 'lights', 'neon', 'cement',
        'concrete', 'steel', 'metal', 'wire', 'wire', 'asphalt', 'pavement',
        'alley', 'avenue', 'boulevard', 'plaza', 'square', 'corner', 'block',
        'neighborhood', 'apartment', 'room', 'rooms', 'staircase', 'hallway',
    },
    "mind_thought": {
        'mind', 'thought', 'thoughts', 'thinking', 'dream', 'dreams', 'vision',
        'imagine', 'imagination', 'wonder', 'wonder', 'know', 'knowledge',
        'wisdom', 'understanding', 'consciousness', 'aware', 'awareness',
        'perceive', 'perception', 'sense', 'feeling', 'emotion', 'doubt',
        'belief', 'believe', 'idea', 'ideas', 'concept', 'meaning', 'meaning',
        'reason', 'logic', 'truth', 'falsehood', 'illusion', 'reality',
        'fantasy', 'nightmare', 'meditation', 'contemplation', 'reflection',
        'question', 'answer', 'paradox', 'mystery', 'secret', 'unknown',
        'unconscious', 'subconscious', 'self', 'identity', 'existence',
        'being', 'nothingness', 'void', 'absurd', 'absurdity',
    },
    "sound_music": {
        'sound', 'sounds', 'voice', 'voices', 'music', 'musical', 'song',
        'songs', 'sing', 'singing', 'cry', 'cries', 'call', 'calls', 'echo',
        'echoes', 'silence', 'silent', 'whisper', 'whispers', 'thunder',
        'roar', 'murmur', 'murmurs', 'hum', 'humming', 'melody', 'melodies',
        'harmony', 'harmonies', 'chord', 'chords', 'note', 'notes', 'tone',
        'tones', 'rhythm', 'rhyme', 'meter', 'beat', 'pulse', 'resonance',
        'resonant', 'symphony', 'orchestra', 'instrument', 'instruments',
        'piano', 'violin', 'flute', 'drum', 'drums', 'lute', 'lyre',
        'discord', 'cacophony', 'chorus', 'refrain', 'verse', 'lyric',
    },
    "color_light": {
        'white', 'black', 'red', 'blue', 'green', 'yellow', 'gold', 'golden',
        'silver', 'dark', 'darkness', 'bright', 'brightness', 'light', 'pale',
        'pallor', 'shadow', 'shadows', 'gloom', 'gloomy', 'luminous',
        'radiant', 'radiance', 'gleam', 'gleaming', 'glimmer', 'glimmering',
        'glow', 'glowing', 'shine', 'shining', 'sparkle', 'sparkling', 'flame',
        'purple', 'crimson', 'scarlet', 'azure', 'emerald', 'amber', 'ivory',
        'ebony', 'ochre', 'violet', 'indigo', 'auburn', 'tawny', 'russet',
        'grey', 'gray', 'brown', 'orange', 'pink', 'coral', 'bronze',
        'translucent', 'transparent', 'opaque', 'luminescent', 'iridescent',
    },
}


def is_artifact(token: str) -> bool:
    stripped = token.strip()
    if not stripped or stripped in ('', '\n', '–', '—', '-', ',', '.', '!', '?',
                                     ';', ':', '"', "'", '(', ')', '[', ']',
                                     '...', '..', '``', "''"):
        return True
    return token in ARTIFACT_TOKENS


def normalize_token(tok: str) -> str:
    t = tok.strip().lower()
    t = re.sub(r"[^a-z]", "", t)
    return t


def classify_token(word: str) -> list[str]:
    """Return list of semantic fields (can be in multiple, or empty)."""
    matches = []
    for field, keywords in FIELDS.items():
        if word in keywords:
            matches.append(field)
    return matches if matches else ["unclassified"]


def analyze_corpus(poems: list) -> dict:
    """
    For each poem, find hapax tokens.
    Classify each hapax token's semantic field.
    Return per-era and global summaries.
    """
    era_data: dict = defaultdict(lambda: defaultdict(list))  # era -> field -> [s2]
    global_data: dict = defaultdict(list)  # field -> [s2]
    per_poem_examples: dict = defaultdict(list)  # field -> [(token, s2, title, era)]

    for poem in poems:
        tokens = poem.get("tokens", [])
        meta = poem.get("metadata", {})
        era = meta.get("era", "unknown")
        title = meta.get("title", "")

        if len(tokens) < 15:
            continue

        # Build frequency table per poem
        freq: Counter = Counter()
        clean_tokens = []
        for t in tokens:
            tok = t["token"]
            if is_artifact(tok):
                continue
            norm = normalize_token(tok)
            if not norm or norm in STOPWORDS or len(norm) < 3:
                continue
            freq[norm] += 1
            clean_tokens.append((norm, t["s2"]))

        if len(clean_tokens) < 10:
            continue

        # Collect hapax tokens (frequency == 1)
        for norm, s2 in clean_tokens:
            if freq[norm] != 1:
                continue
            # This is a hapax
            fields = classify_token(norm)
            for field in fields:
                era_data[era][field].append(s2)
                global_data[field].append(s2)
                if s2 > 2.0 and len(per_poem_examples[field]) < 30:
                    per_poem_examples[field].append({
                        "token": norm, "s2": round(s2, 2),
                        "title": title, "era": era
                    })

    # Summarize
    def summarize_field_data(field_dict: dict) -> dict:
        result = {}
        for field, s2_list in field_dict.items():
            if len(s2_list) < 5:
                continue
            result[field] = {
                "n": len(s2_list),
                "mean_s2": round(statistics.mean(s2_list), 3),
                "median_s2": round(statistics.median(s2_list), 3),
                "pct_positive": round(100 * sum(1 for s in s2_list if s > 0) / len(s2_list), 1),
            }
        return result

    # Per-era summary: for each era, rank fields by count and by mean S2
    era_summaries = {}
    for era, field_dict in era_data.items():
        era_summaries[era] = summarize_field_data(field_dict)

    global_summary = summarize_field_data(dict(global_data))

    # Find "signature fields" per era: fields that are overrepresented vs global
    global_counts = {f: len(s2s) for f, s2s in global_data.items()}
    total_global = sum(global_counts.values())

    era_signatures = {}
    for era, field_dict in era_data.items():
        era_total = sum(len(s2s) for s2s in field_dict.values())
        if era_total < 20:
            continue
        sigs = {}
        for field, s2s in field_dict.items():
            era_pct = len(s2s) / era_total if era_total > 0 else 0
            global_pct = global_counts.get(field, 0) / total_global if total_global > 0 else 0
            if global_pct > 0:
                overrep = era_pct / global_pct
            else:
                overrep = 0
            sigs[field] = {
                "count": len(s2s),
                "era_pct": round(100 * era_pct, 1),
                "global_pct": round(100 * global_pct, 1),
                "overrepresentation": round(overrep, 2),
                "mean_s2": round(statistics.mean(s2s), 3),
            }
        # Sort by overrepresentation
        era_signatures[era] = dict(sorted(sigs.items(),
                                          key=lambda x: -x[1]["overrepresentation"]))

    # Examples: for each field, highest-S2 hapax tokens
    field_examples = {}
    for field, examples in per_poem_examples.items():
        sorted_ex = sorted(examples, key=lambda x: -x["s2"])[:10]
        field_examples[field] = sorted_ex

    return {
        "global_summary": global_summary,
        "era_summaries": era_summaries,
        "era_signatures": era_signatures,
        "field_examples": field_examples,
        "total_hapaxes_analyzed": sum(len(v) for v in global_data.values()),
    }


def main():
    print("Loading corpus results...")
    with open(RESULTS_PATH) as f:
        poems = json.load(f)
    print(f"Loaded {len(poems)} poems")

    results = analyze_corpus(poems)
    print(f"Total hapaxes analyzed: {results['total_hapaxes_analyzed']}")

    # Save
    with open(OUTPUT_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved to {OUTPUT_PATH}")

    # Print summary
    print("\n=== GLOBAL SEMANTIC FIELD DISTRIBUTION (hapax tokens) ===")
    global_s = results["global_summary"]
    sorted_fields = sorted(global_s.items(), key=lambda x: -x[1]["n"])
    for field, stats in sorted_fields:
        print(f"  {field:25s}: n={stats['n']:5d}  mean S2={stats['mean_s2']:+.2f}  "
              f"pct_pos={stats['pct_positive']:.0f}%")

    print("\n=== ERA SIGNATURE FIELDS (top 3 overrepresented per era) ===")
    for era in sorted(results["era_signatures"]):
        sigs = results["era_signatures"][era]
        top3 = list(sigs.items())[:3]
        parts = [f"{f} ({v['overrepresentation']:.1f}x, S2={v['mean_s2']:+.2f})"
                 for f, v in top3]
        print(f"  {era:25s}: {', '.join(parts)}")


if __name__ == "__main__":
    main()
