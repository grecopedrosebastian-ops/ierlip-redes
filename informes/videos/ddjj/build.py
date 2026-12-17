"""Arma los videos "cómo leer tu DDJJ". Uso: python build.py agip arba cm"""
import json, sys, subprocess, os, requests, pathlib
D = pathlib.Path(__file__).parent; ROOT = D.parents[2]
env = {l.split('=',1)[0]: l.split('=',1)[1].strip() for l in open(ROOT/'.env', encoding='utf-8') if '=' in l}
KEY, VOZ = env['ELEVENLABS_API_KEY'], env['ELEVENLABS_VOICE_ID']   # Franco
G = json.load(open(D/'guiones.json', encoding='utf-8'))
dur = lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]).decode())
GAP, LEAD = 0.35, 0.3
for v in sys.argv[1:]:
    g = G[v]; (D/'voz').mkdir(exist_ok=True); partes = []
    for i, t in enumerate(g['lineas']):
        f = D/'voz'/f'{v}-{i:02d}.mp3'
        if not f.exists():
            r = requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZ}?output_format=mp3_44100_128', headers={'xi-api-key': KEY},
                json={'text': t, 'model_id': 'eleven_multilingual_v2', 'voice_settings': {'stability': .5, 'similarity_boost': .8, 'style': .25}})
            r.raise_for_status(); f.write_bytes(r.content)
        partes.append(f)
    subs, t = [], LEAD
    for i, f in enumerate(partes):
        d = dur(f); extra = 0.5 if i in [e['l'][-1] for e in g['escenas']] else 0
        subs.append([round(t,2), round(t+d,2), g['lineas'][i]]); t += d + GAP + extra
    total = round(t + 1.2, 2)
    # audio: cada línea en su lugar
    args = ['ffmpeg','-v','error','-y']; fl = []
    for i, f in enumerate(partes): args += ['-i', str(f)]; fl.append(f'[{i}]adelay={int(subs[i][0]*1000)}|{int(subs[i][0]*1000)}[a{i}]')
    fl.append(''.join(f'[a{i}]' for i in range(len(partes))) + f'amix=inputs={len(partes)}:normalize=0,apad,atrim=0:{total}[o]')
    subprocess.run(args + ['-filter_complex', ';'.join(fl), '-map', '[o]', '-b:a', '192k', str(D/f'voz_{v}.mp3')], check=True)
    esc = []
    for k, e in enumerate(g['escenas']):
        s = 0 if k == 0 else subs[e['l'][0]][0] - 0.25
        nx = g['escenas'][k+1]['l'][0] if k+1 < len(g['escenas']) else None
        en = total if nx is None else subs[nx][0] - 0.25
        x = {kk: vv for kk, vv in e.items() if kk not in ('l', 'hl')}; x.update(s=round(s,2), e=round(en,2))
        x['hl'] = [[key, round(subs[li][0] + fr*(subs[li][1]-subs[li][0]), 2)] for key, li, fr in e.get('hl', [])]
        esc.append(x)
    c = g['escenas'][-1]['l']; a = subs[c[0]][0]
    cfg = {'total': total, 'scenes': esc, 'subs': subs, 'closeT': [a, a + (subs[c[0]][1]-a)*0.45, subs[c[1]][0]]}
    (D/f'cfg_{v}.js').write_text('window.CFG=' + json.dumps(cfg, ensure_ascii=False) + ';', encoding='utf-8')
    print(v, 'total', total)
