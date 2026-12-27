"""Render music to assets/audio/music/*.ogg.

    .tools/venv-audio/bin/python tools/audio/build_music.py [name ...]
Without names everything is rendered, three songs at a time.
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import samples
from master import balance, master_stems, report, to_lufs, write_ogg
from samples import ROOT
from songs import blackmarket, bosses, cooling, deadinternet, junkyard, mainframe, motherboard, rooms

OUT = ROOT / 'assets' / 'audio' / 'music'
CACHE = ROOT / '.tools' / 'audio_cache'
REGIONS = {'motherboard': motherboard.build, 'junkyard': junkyard.build, 'cooling': cooling.build,
           'blackmarket': blackmarket.build, 'deadinternet': deadinternet.build, 'mainframe': mainframe.build}
# name -> (builder, target LUFS)
SINGLES = {'menu': (rooms.menu, -19.0), 'shop': (rooms.shop, -19.0), 'event': (rooms.event, -20.0),
           'boss_a': (bosses.boss_a, -16.5), 'boss_b': (bosses.boss_b, -16.5), 'final_boss': (bosses.final_boss, -16.0),
           'ending': (rooms.ending, -18.0)}
STINGS = {'victory': (rooms.victory, -17.5, 11.0), 'defeat': (rooms.defeat, -19.0, 13.0)}
QUALITY = 0.6
CEILING_DB = -1.7


def save(name, x):
    path = OUT / f'{name}.ogg'
    write_ogg(path, x, QUALITY)
    return path.name


def build(name):
    started = time.time()
    samples.track(f'music/{name}')
    if name in REGIONS:
        song = REGIONS[name]()
        stems = song.render()
        calm, combat = master_stems(stems['calm'], stems['combat'], ceiling_db=CEILING_DB)
        save(f'{name}_calm', calm)
        save(f'{name}_combat', combat)
        info = {'calm': report(calm), 'combat': report(combat), 'sum': report(calm + combat)}
    elif name in SINGLES:
        maker, target = SINGLES[name]
        song = maker()
        x = to_lufs(balance(song.render()['calm']), target, CEILING_DB)
        save(name, x)
        info = {'mix': report(x)}
    else:
        maker, target, length = STINGS[name]
        song = maker()
        x = rooms.finish_sting(to_lufs(balance(song.render()['calm']), target, CEILING_DB), length)
        save(name, x)
        info = {'mix': report(x)}
    info['drums_over_rest'] = {k: round(float(20 * np.log10(v + 1e-9)), 1) for k, v in song.levels.items()}
    meta = {'bpm': song.bpm, 'beats': song.beats, 'bars': song.bars, 'loop': song.loop, 'info': info,
            'harmony': song.harmony, 'score': [[round(float(v), 4) if not isinstance(v, str) else v for v in n] for n in song.score],
            'samples': samples.usage().get(f'music/{name}', [])}
    CACHE.mkdir(exist_ok=True)
    (CACHE / f'{name}.json').write_text(json.dumps(meta))
    return name, info, round(time.time() - started, 1)


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    names = names or [*REGIONS, *SINGLES, *STINGS]
    with ProcessPoolExecutor(3) as pool:
        for name, info, took in pool.map(build, names):
            print(name, json.dumps(info), f'{took}s', flush=True)


if __name__ == '__main__':
    np.seterr(all='raise', under='ignore')
    main(sys.argv[1:])
