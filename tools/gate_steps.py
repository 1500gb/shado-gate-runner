import sys, os, json
import yaml

root, gate, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
cands = []
for d in ('gates', os.path.join('.github', 'workflows')):
    for ext in ('.yml', '.yaml', '.ps1'):
        cands.append(os.path.join(root, d, gate + ext))
path = next((c for c in cands if os.path.exists(c)), None)
if not path:
    sys.exit('gate not found: ' + gate)
manifest = []
if path.endswith('.ps1'):
    dst = os.path.join(out, 'step_0.ps1')
    with open(path, encoding='utf-8') as f: body = f.read()
    with open(dst, 'w', encoding='utf-8') as f: f.write(body)
    manifest.append({'index': 0, 'name': gate, 'file': dst, 'always': False})
else:
    with open(path, encoding='utf-8') as f: doc = yaml.safe_load(f)
    job = list(doc['jobs'].values())[0]
    i = 0
    for s in job.get('steps', []):
        name = str(s.get('name') or s.get('uses') or 'step').strip()
        run = s.get('run')
        if run is None:
            print('skip (no run block):', name)
            continue
        low = name.lower()
        if 'publish evidence' in low or 'upload' in low and 'artifact' in low:
            print('skip (evidence step, handled by the runner):', name)
            continue
        fn = os.path.join(out, 'step_%d.ps1' % i)
        with open(fn, 'w', encoding='utf-8') as f: f.write(run)
        manifest.append({'index': i, 'name': name, 'file': fn,
                         'always': str(s.get('if', '')).strip().lower() == 'always()'})
        i += 1
with open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8') as f:
    json.dump(manifest, f)
print('gate file:', path)
print('steps:', len(manifest))
