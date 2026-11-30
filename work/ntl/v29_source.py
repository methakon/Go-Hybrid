

# ===== CELL 0 (markdown) =====
# Name That LLM | GLM Queue Ramp from Alpha 0.50

**What this is:** [dennis6886's GLM queue calibration](https://www.kaggle.com/code/dennis6886/glm-user-prefix-guarded-fable-return) (the 0.727 line with the 3-way log-odds share ramped from 0.35 to 0.45 at the end of the likelihood queue), run as published except:

| | base | this notebook |
|---|---|---|
| 3-way GLM log-odds share, first 30 % of the queue | 0.35 | **0.50** |
| the same at the end of the queue (30-40 %) | ramps to 0.45 | **ramps to 0.60** |

**Why:** the share of the 3-way GLM-5.3 / Flash / other log-odds has gained at every step on the public board (0.50 scored 0.728 on [lightningv08's 0.727](https://www.kaggle.com/code/lightningv08/0-727-qwen3-8-27b-pb115-hybrid-sibling-odds)). Here dennis6886's ramp starts from that 0.50 instead of 0.35 and keeps its own +0.10 at the tail.

**How it works, in one line:** an ensemble of readers ranks the 18 models for every passage, two GLM models score the words of the passages that look like GLM's, and a last stage settles close calls between sibling models.

**Score noise:** the same code moves by about 0.001-0.003 from run to run.

**Credits:** lightningv08 (this pipeline, the Qwen3.8-27B GSQ reader and its artifacts), lumibee (the PB-115 likelihood head and its [public features](https://www.kaggle.com/datasets/lumibee/ntl-prefixb-full-115)), [ranjeet258](https://www.kaggle.com/code/ranjeet258/name-that-llm-sibling-odds) (Sibling Odds), dennis6886 (guarded fable return, the queue calibration), [estopadilla](https://www.kaggle.com/code/estopadilla/0-716-robust-glm-5-3-likelihood-user-prefix) (GLM likelihood stage, user prefix), and every author in the list at the end. GPU T4 x2, internet off; a saved version takes the short path, the scoring run executes everything.

# ===== CELL 1 (code) =====
from pathlib import Path
import os
import pandas as pd

DATA = next(root for root in ('/kaggle/input/competitions/name-that-llm', '/kaggle/input/name-that-llm') if (Path(root) / 'train.csv').is_file())
V1_TEST_CSV = str(Path(DATA) / 'test.csv')
OUT = '/kaggle/working/submission.parquet'
FAST_COMMIT = os.getenv('KAGGLE_IS_COMPETITION_RERUN') is None and len(pd.read_csv(V1_TEST_CSV)) < 50
if FAST_COMMIT:
    Path('/kaggle/temp/v1').mkdir(parents=True, exist_ok=True)
    ids = pd.read_csv(V1_TEST_CSV).id
    pd.DataFrame({'id': ids, 'model': 'gpt-5.5'}).to_parquet(OUT, index=False)


# ===== CELL 2 (code) =====
# ours: the saved version takes a short path that loads nothing, so check here that every input the scoring run needs is attached
if FAST_COMMIT:
    import glob
    _SLUGS = ["glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror", "nlm-l24-adapters", "ntl-olmo2-native24-final-inference-assets", "name-that-llm-open-pool", "ntl-extra-api-passages", "ntl-generations", "ntl-proxy-generations", "ntl-qwen3-8b-lora-claude-head", "nlm-matched-clean", "nlm-offline-wheels", "ntl-atlas-qwen3-8b-v1", "ntl-free-proxy-generations", "ntl-q14-lora", "ntl-q14-lora-v4", "ntl-prefixb-full-115", "ntl-spectral-style-heads-paired-4404", "ntl-svc-prefit-pool-v4n", "nlm-enc-v5", "ntl-two-stage-encoders", "ntl-two-stage-lora", "ntl-handwriting-blend", "nlm-l24-adapters-v5", "prvsiyans-extended-name-that-llm-dataset", "qwen35-9b-safetensors", "ultrabert-380m-ntl", "name-that-llm-glm4-9b-trunc25", "name-that-llm-extract-encoders2", "name-that-llm-electra-large-weights", "name-that-llm-desklib-weights", "name-that-llm-train-lora24-s7", "name-that-llm-train-tokattn", "name-that-llm-train-tokattn2", "ntl-train-lora-qwen25-instyle", "ntl-glm-likelihood-train"]
    _mounted = lambda s: bool(glob.glob(f'/kaggle/input/{s}') + glob.glob(f'/kaggle/input/*/{s}') + glob.glob(f'/kaggle/input/*/*/{s}'))
    _absent = [s for s in _SLUGS if not _mounted(s)]
    _models = [m for m in ["llama-3-1-8b-base/transformers/default/1", "qwen-3/transformers/8b-base/1", "qwen-3/transformers/14b-base/1", "qwen-3/transformers/8b/1", "qwen-3/transformers/4b-base/1", "qwen-3/transformers/14b/1", "qwen-3-embedding/transformers/8b/1", "qwen2.5/transformers/14b/1", "qwen2.5/transformers/7b/1"] if not glob.glob(f'/kaggle/input/models/*/{m}') and not glob.glob(f'/kaggle/input/{m}')]
    print('inputs checked:', len(_SLUGS), 'absent:', _absent, '| models missing:', _models, flush=True)
    assert not _absent and not _models, (_absent, _models)


# ===== CELL 3 (code) =====
# Picture: what changes (drawn once, never needed by the pipeline)
import os
if os.getenv('KAGGLE_IS_COMPETITION_RERUN') is None:
    try:
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 3))
        b = ax.bar(['base: first 30 %', 'base: tail', 'this: first 30 %', 'this: tail'], [0.35, 0.45, 0.5, 0.6], color=['#9ca3af'] * 2 + ['#2563eb'])
        ax.bar_label(b, fmt='%.2f'); ax.set_ylim(0, 0.7); ax.set_title('share of the 3-way GLM log-odds by queue position')
        plt.tight_layout(); plt.show()
    except Exception as _e_pic:
        print('picture skipped:', repr(_e_pic))


# ===== CELL 4 (code) =====
if not FAST_COMMIT:
    # Picture: where the new step sits (drawn once, never needed by the pipeline)
    import os
    if os.getenv('KAGGLE_IS_COMPETITION_RERUN') is None:
        try:
            import matplotlib.pyplot as plt
    
            fig, ax = plt.subplots(figsize=(10, 2.2)); ax.axis('off')
            steps = [('reader\nensemble', '#e5e7eb'), ('GLM likelihood\n40% of texts', '#bfdbfe'), ('sibling residual\n+ fable return', '#e5e7eb'),
                     ('sibling odds\n(added here)', '#a7f3d0'), ('typography\nrules', '#e5e7eb')]
            for i, (t, c) in enumerate(steps):
                ax.add_patch(plt.Rectangle((i * 2.1, 0), 1.75, 1, fc=c, ec='#374151')); ax.text(i * 2.1 + 0.875, 0.5, t, ha='center', va='center', fontsize=9)
                if i: ax.annotate('', xy=(i * 2.1, 0.5), xytext=(i * 2.1 - 0.35, 0.5), arrowprops=dict(arrowstyle='->'))
            ax.set_xlim(-0.1, 10.3); ax.set_ylim(-0.1, 1.1)
            plt.tight_layout(); plt.show()
        except Exception as _e_pic:
            print('picture skipped:', repr(_e_pic))


# ===== CELL 5 (code) =====
if not FAST_COMMIT:
    # ours: every source in kernel-metadata.json must be mounted (either mount layout). The commit takes the
    # FAST_COMMIT path and loads no weights, so this and the author's asserts in the next cell are the only
    # commit-time checks of the scoring rerun's inputs. The optional counts are printed, not asserted.
    import fnmatch, glob, os
    _SLUGS = [
     "glm53-flash-iq3xxs-segs-mirror",
     "glm53-iq3xxs-segs-a-mirror",
     "glm53-iq3xxs-segs-b-mirror",
     "name-that-llm-desklib-weights",
     "name-that-llm-electra-large-weights",
     "name-that-llm-extract-encoders2",
     "name-that-llm-glm4-9b-trunc25",
     "name-that-llm-open-pool",
     "name-that-llm-train-lora24-s7",
     "name-that-llm-train-tokattn",
     "name-that-llm-train-tokattn2",
     "nlm-enc-v5",
     "nlm-l24-adapters",
     "nlm-l24-adapters-v5",
     "nlm-matched-clean",
     "nlm-offline-wheels",
     "ntl-atlas-qwen3-8b-v1",
     "ntl-extra-api-passages",
     "ntl-free-proxy-generations",
     "ntl-generations",
     "ntl-glm-likelihood-train",
     "ntl-prefixb-full-115",
     "ntl-handwriting-blend",
     "ntl-olmo2-native24-final-inference-assets",
     "ntl-proxy-generations",
     "ntl-q14-lora",
     "ntl-q14-lora-v4",
     "ntl-qwen3-8b-lora-claude-head",
     "ntl-spectral-style-heads-paired-4404",
     "ntl-svc-prefit-pool-v4n",
     "ntl-train-lora-qwen25-instyle",
     "ntl-two-stage-encoders",
     "ntl-two-stage-lora",
     "prvsiyans-extended-name-that-llm-dataset",
     "qwen35-9b-safetensors",
     "ultrabert-380m-ntl"
    ]
    _MODELS = [
     "llama-3-1-8b-base/transformers/default/1",
     "qwen-3-embedding/transformers/8b/1",
     "qwen-3/transformers/14b-base/1",
     "qwen-3/transformers/14b/1",
     "qwen-3/transformers/4b-base/1",
     "qwen-3/transformers/8b-base/1",
     "qwen-3/transformers/8b/1",
     "qwen2.5/transformers/14b/1",
     "qwen2.5/transformers/7b/1"
    ]
    _OPTIONAL = [
     "**/bitsandbytes-*.whl",
     "**/ntl_extra_passages_claude.csv",
     "**/gen_passages.csv",
     "**/ntl_generations.csv",
     "**/ntl_proxy_generations.csv",
     "**/ntl_generated*.csv",
     "**/passages_clean.csv",
     "**/ntl_open_pool.parquet",
     "**/lora24/final/COMPLETE.json",
     "**/name-that-llm-train-lora24-s7/lora_out/job_final/COMPLETE.json",
     "**/ntl-qwen3-8b-lora-claude-head/**/final/COMPLETE.json",
     "**/ntl-train-lora-qwen25-instyle/lora_out/job_final/COMPLETE.json",
     "**/tokattn_final.pt",
     "**/tokattn_debl23_final.pt",
     "**/deberta-v3-large/config.json",
     "**/electra-large-discriminator/config.json",
     "**/desklib-detector/config.json",
     "**/ultrabert-380m-ntl/fold*/config.json"
    ]
    def _mounted(s):
        return bool(glob.glob(f'/kaggle/input/{s}') + glob.glob(f'/kaggle/input/*/{s}') + glob.glob(f'/kaggle/input/*/*/{s}'))
    _absent = [s for s in _SLUGS if not _mounted(s)]
    _missing = [s for s in _MODELS if not (os.path.isdir(f'/kaggle/input/{s}') or glob.glob(f'/kaggle/input/models/*/{s}'))]
    _files = [os.path.join(r, f) for r, _, fs in os.walk('/kaggle/input') for f in fs]
    _opt = {p: len(fnmatch.filter(_files, '/kaggle/input/' + p.replace('**/', '*'))) for p in _OPTIONAL}
    print('sources checked:', len(_SLUGS), 'absent:', _absent, 'models checked:', len(_MODELS), 'missing:', _missing,
          'files under /kaggle/input:', len(_files), flush=True)
    print('optional inputs:', _opt, flush=True)
    print('optional inputs with no hit:', [p for p, n in _opt.items() if not n], flush=True)
    assert not _absent and not _missing, (_absent, _missing)

# ===== CELL 6 (code) =====
if not FAST_COMMIT:
    # ours: every attached input must be mounted somewhere under /kaggle/input; fail the commit early if one is missing.
    import glob, os
    _SLUGS = ["glm53-flash-iq3xxs-segs-mirror", "glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror", "name-that-llm-desklib-weights", "name-that-llm-electra-large-weights", "name-that-llm-extract-encoders2", "name-that-llm-glm4-9b-trunc25", "name-that-llm-open-pool", "name-that-llm-train-lora24-s7", "name-that-llm-train-tokattn", "name-that-llm-train-tokattn2", "nlm-enc-v5", "nlm-l24-adapters", "nlm-l24-adapters-v5", "nlm-matched-clean", "nlm-offline-wheels", "ntl-atlas-qwen3-8b-v1", "ntl-extra-api-passages", "ntl-free-proxy-generations", "ntl-generations", "ntl-glm-likelihood-train", "ntl-prefixb-full-115", "ntl-handwriting-blend", "ntl-olmo2-native24-final-inference-assets", "ntl-proxy-generations", "ntl-q14-lora", "ntl-q14-lora-v4", "ntl-qwen3-8b-lora-claude-head", "ntl-spectral-style-heads-paired-4404", "ntl-svc-prefit-pool-v4n", "ntl-train-lora-qwen25-instyle", "ntl-two-stage-encoders", "ntl-two-stage-lora", "prvsiyans-extended-name-that-llm-dataset", "qwen35-9b-safetensors", "ultrabert-380m-ntl"]
    _MODELS = ["alexchilton/llama-3-1-8b-base/Transformers/default/1", "qwen-lm/qwen-3-embedding/Transformers/8b/1", "qwen-lm/qwen-3/Transformers/14b-base/1", "qwen-lm/qwen-3/Transformers/14b/1", "qwen-lm/qwen-3/Transformers/4b-base/1", "qwen-lm/qwen-3/Transformers/8b-base/1", "qwen-lm/qwen-3/Transformers/8b/1", "qwen-lm/qwen2.5/Transformers/14b/1", "qwen-lm/qwen2.5/Transformers/7b/1"]
    _found = {s: ([p for p in ['/kaggle/input/' + s] if os.path.isdir(p)] + glob.glob('/kaggle/input/datasets/*/' + s) + glob.glob('/kaggle/input/notebooks/*/' + s)) for s in _SLUGS}
    _miss = [s for s, v in _found.items() if not v]
    print('input roots checked:', len(_SLUGS), 'missing:', _miss)
    print('top-level:', sorted(s for s, v in _found.items() if '/kaggle/input/' + s in v))
    print('competition:', [p for p in ('/kaggle/input/competitions/name-that-llm', '/kaggle/input/name-that-llm') if os.path.isdir(p)])
    for _m in _MODELS:
        _o, _n, _f, _v = _m.split('/')[:4]
        print('model', _m, glob.glob('/kaggle/input/models/%s/%s/*/%s' % (_o, _n, _v)) or glob.glob('/kaggle/input/%s/*/%s' % (_n, _v)) or 'NOT FOUND')
    assert not _miss, _miss


# ===== CELL 7 (code) =====
if not FAST_COMMIT:
    import glob
    import json
    import os
    import re
    import shutil
    import subprocess
    import sys
    import time
    
    import numpy as np
    import pandas as pd
    
    NB_T0 = time.time()
    RUN_LIMIT_S = 7.0 * 3600  # V1 (GLM likelihood) owns the last ~1.8 h
    FINAL_LOGITS = '/kaggle/temp/final-logits.npz'
    
    wheels = glob.glob('/kaggle/input/**/bitsandbytes-*.whl', recursive=True)
    if wheels:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-index', '--no-deps', '-q'] + wheels, capture_output=True, text=True)
    
    configs = sorted(glob.glob('/kaggle/input/**/config.json', recursive=True), key=lambda _p, _m={"glm53-iq3xxs-segs-a-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror": "/kaggle/input/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror", "ntl-olmo2-native24-final-inference-assets": "/kaggle/input/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets", "ntl-spectral-style-heads-paired-4404": "/kaggle/input/datasets/kirilltym/ntl-spectral-style-heads-paired-4404", "nlm-enc-v5": "/kaggle/input/datasets/dhruvtibarewal/nlm-enc-v5", "qwen35-9b-safetensors": "/kaggle/input/datasets/bbucxi/qwen35-9b-safetensors", "ntl-glm-likelihood-train": "/kaggle/input/notebooks/estopadilla/ntl-glm-likelihood-train"}: next((_m[_s] + _p[len(_s) + 14:] for _s in _m if _p.startswith("/kaggle/input/" + _s + "/")), _p))
    
    
    def model_dir(*parts):
        hits = [os.path.dirname(c) for c in configs if all(p in c.lower() for p in parts)]
        assert hits, parts
        return hits[0]
    
    
    def adapter_dir(name):
        hits = glob.glob(f'/kaggle/input/**/{name}/heads.pt', recursive=True)
        assert hits, name
        return os.path.dirname(hits[0])
    
    
    def meta_dir(name):
        hits = glob.glob(f'/kaggle/input/**/{name}/meta.json', recursive=True)
        assert hits, name
        return os.path.dirname(hits[0]), json.load(open(hits[0]))['cfg']
    
    
    def first(pattern):
        hits = glob.glob(pattern, recursive=True)
        assert hits, pattern
        return hits[0]
    
    
    DATA = next(p for p in ['/kaggle/input/competitions/name-that-llm', '/kaggle/input/name-that-llm'] if os.path.exists(p + '/train.csv'))
    FAST_COMMIT = os.getenv('KAGGLE_IS_COMPETITION_RERUN') is None and len(pd.read_csv(DATA + '/test.csv')) < 50   # ours: the scoring rerun never takes the fast path
    # ---- ours (S14): V1 rehearsal, commit only: N train texts as a fake test.csv (docs/12 §2.15) ----
    V1_REHEARSAL_N = 0
    V1_REHEARSAL = V1_REHEARSAL_N > 0 and os.getenv('KAGGLE_IS_COMPETITION_RERUN') is None
    if V1_REHEARSAL:
        _fake = '/kaggle/temp/ntl-rehearsal-data'
        os.makedirs(_fake, exist_ok=True)
        for _f in os.listdir(DATA):
            if _f != 'test.csv' and not os.path.exists(os.path.join(_fake, _f)):
                os.symlink(os.path.join(DATA, _f), os.path.join(_fake, _f))
        _tr = pd.read_csv(os.path.join(DATA, 'train.csv'), dtype={'id': str})
        _tr.sample(n=min(V1_REHEARSAL_N, len(_tr)), random_state=0)[['id', 'text']].to_csv(os.path.join(_fake, 'test.csv'), index=False)
        DATA = _fake
        os.environ['NTL_REHEARSAL_DATA'] = _fake
        FAST_COMMIT = False
        print('V1 REHEARSAL:', V1_REHEARSAL_N, 'train texts as the test, full pipeline', flush=True)
    print('FAST_COMMIT', FAST_COMMIT)
    
    open_pool = pd.read_parquet(first('/kaggle/input/**/ntl_open_pool.parquet'), columns=['text', 'model', 'flag_train_prompt_regen', 'match_weight'])
    open_pool = open_pool[~open_pool.flag_train_prompt_regen.astype(bool)]
    open_pool[['text', 'model']].to_parquet('/kaggle/working/open_pool.parquet')
    POOL = '/kaggle/working/open_pool.parquet'
    print('svc pool rows', len(open_pool))
    
    
    def draw(g, n):
        w = np.nan_to_num(g.match_weight.to_numpy(dtype=np.float64))
        return g.take(np.random.RandomState(0).choice(len(g), size=n, replace=False, p=w / w.sum()).astype(np.intp))
    
    
    matched_counts = pd.read_parquet(first('/kaggle/input/**/nlm_matched_clean.parquet'), columns=['model']).model.value_counts()
    extra = pd.concat([draw(g, min(len(g), int(matched_counts.get(m, 0)))) for m, g in open_pool.groupby('model')])
    EXTRA = '/kaggle/working/extra_matched.parquet'
    extra[['text', 'model']].to_parquet(EXTRA)
    print('external rows', len(extra), 'matched_clean rows', int(matched_counts.sum()))
    del open_pool, extra
    
    B8 = model_dir('/qwen-3/', '/8b-base/')
    B14 = model_dir('/qwen-3/', '/14b-base/')
    B25_14 = model_dir('/qwen2.5/', '/14b/')
    BL = model_dir('/llama-3-1-8b-base/')
    SHARDS = {'model-00001-of-00004.safetensors': 4976698672, 'model-00002-of-00004.safetensors': 4999802720,
              'model-00003-of-00004.safetensors': 4915916176, 'model-00004-of-00004.safetensors': 1168138808}
    assert all(os.path.getsize(os.path.join(BL, f)) == n for f, n in SHARDS.items()), BL
    if not FAST_COMMIT:
        shutil.copytree(BL, '/tmp/llama-3.1/8b', dirs_exist_ok=True)
        BL = '/tmp/llama-3.1/8b'
    
    AQ8V5 = [adapter_dir(f'q8v5_f{k}') for k in range(5)] + [adapter_dir('q8v5')]
    AQ14V5 = [adapter_dir(f'q14v5_f{k}') for k in range(5)] + [adapter_dir('q14v5')]
    ALL8V5 = [adapter_dir(f'll8v5_f{k}') for k in range(5)] + [adapter_dir('ll8v5')]
    N14B, N14BC = meta_dir('lora_qwen3_14b')
    Q25_14, Q25_14C = meta_dir('lora_qwen25_14b')
    OQ1 = os.path.dirname(first('/kaggle/input/**/ntl-q14-lora/heads.safetensors'))
    OQ4 = os.path.dirname(first('/kaggle/input/**/ntl-q14-lora-v4/heads.safetensors'))
    
    NATIVE = os.path.dirname(first('/kaggle/input/**/ntl-native-q8-multidepth-fivefold-0679/manifest.json'))
    NATIVE_BASE = model_dir('/qwen-3-embedding/', '/8b/')
    assert all(os.path.exists(f'{NATIVE}/fold{k}/trainables.safetensors') and os.path.exists(f'{NATIVE}/calibration/fold{k}.json') for k in range(5)), NATIVE
    assert os.path.exists(f'{NATIVE}/base/model.safetensors.index.json') and os.path.exists(f'{NATIVE_BASE}/model.safetensors.index.json'), (NATIVE, NATIVE_BASE)
    
    LB_ROOT = os.path.dirname(first('/kaggle/input/**/ntl666-cache-parts.json'))
    GSQ_ASSETS = LB_ROOT
    PREFIT = '/kaggle/temp/ntl666-prefit'
    import zipfile
    from pathlib import PurePosixPath
    parts_meta = json.loads(open(f'{LB_ROOT}/ntl666-cache-parts.json').read())
    assert parts_meta['format'] == 'ntl666-cache-parts-v1'
    assert [x['name'] for x in parts_meta['parts']] == [f'ntl666-prefit.part{i:03d}.bin' for i in range(len(parts_meta['parts']))]
    os.makedirs('/kaggle/temp', exist_ok=True)
    shutil.rmtree(PREFIT, ignore_errors=True)
    prefit_zip = '/kaggle/temp/ntl666-prefit.zip'
    try:
        with open(prefit_zip, 'wb') as joined:
            for part in parts_meta['parts']:
                assert os.path.getsize(f"{LB_ROOT}/{part['name']}") == part['bytes'], part['name']
                with open(f"{LB_ROOT}/{part['name']}", 'rb') as stream:
                    shutil.copyfileobj(stream, joined, 16 * 1024 * 1024)
        assert os.path.getsize(prefit_zip) == parts_meta['archive_bytes']
        with zipfile.ZipFile(prefit_zip) as archive:
            entries = archive.infolist()
            assert len(entries) == parts_meta['files'] and len({e.filename for e in entries}) == len(entries)
            for entry in entries:
                path = PurePosixPath(entry.filename)
                assert not path.is_absolute() and '..' not in path.parts and chr(92) not in entry.filename and path.parts[0] == 'ntl666-prefit' and not entry.is_dir()
            assert archive.read('ntl666-prefit/COMPLETE') == b'ntl666-v14-data-numeric-v1' + chr(10).encode()
            provenance = json.loads(archive.read('ntl666-prefit/provenance.json'))
            assert provenance['status'] == 'COMPLETE' and provenance['pool_rows'] == 190588 and provenance['dataset_version'] == 13
            archive.extractall('/kaggle/temp')
    finally:
        if os.path.exists(prefit_zip):
            os.remove(prefit_zip)
    for name in ('core/svc4', 'core/tfidf', 'core/distort'):
        assert os.path.isdir(f'{PREFIT}/{name}'), name
    assert os.path.exists(f'{GSQ_ASSETS}/gsq3-base/qwen38-27b-gsq3/config.json') and os.path.exists(f'{GSQ_ASSETS}/gsq120k-trained/gsq120k-inference/gsq/final.safetensors')
    assert len(glob.glob(f'{GSQ_ASSETS}/name-that-llm-artifacts/qwen38-offline-linux/*.whl')) >= 6
    
    DEB = os.path.dirname(first('/kaggle/input/**/deberta_v3_large/meta.json'))
    if not FAST_COMMIT:
        shutil.copytree(DEB, '/kaggle/working/deberta_v3_large', dirs_exist_ok=True)
        DEB = '/kaggle/working/deberta_v3_large'
    
    for name, value in dict(B8=B8, B14=B14, B25_14=B25_14, BL=BL, N14B=N14B, Q25_14=Q25_14, OQ1=OQ1, OQ4=OQ4, NATIVE=NATIVE, NATIVE_BASE=NATIVE_BASE, PREFIT=PREFIT, GSQ_ASSETS=GSQ_ASSETS, DEB=DEB).items():
        print(f'{name:10s} {value}')
    PB115_DIR = os.path.dirname(first('/kaggle/input/**/paired_token_features.parquet'))
    assert os.path.isfile(os.path.join(PB115_DIR, 'spec.json')), PB115_DIR
    print('PB115_DIR  ', PB115_DIR)
    print('setup', round(time.time() - NB_T0), 's')


# ===== CELL 8 (code) =====
if not FAST_COMMIT:
    # Commit-only diagnostic audit and GroupKFold validation (skipped during 9h competition rerun)
    if FAST_COMMIT:
        try:
            import matplotlib.pyplot as plt
            from sklearn.model_selection import GroupKFold
            from sklearn.preprocessing import StandardScaler
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import balanced_accuracy_score
    
            _tr = pd.read_csv(os.path.join(DATA, 'train.csv'), dtype={'id': str})
            _tx = _tr['text'].fillna('').astype(str)
            _has_spaced = _tx.str.contains(' — ', regex=False)
            _has_em = _tx.str.contains('—', regex=False)
            _has_curly = _tx.apply(lambda t: any(c in t for c in ('’', '‘', '“', '”')))
    
            _spaced_ok = {'claude-opus-4-6', 'claude-opus-5', 'glm-5.3', 'glm-5.3-flash'}
            _audit = {
                'Spaced em-dash total': int(_has_spaced.sum()),
                'Spaced em-dash violations': int((_has_spaced & ~_tr['model'].isin(_spaced_ok)).sum()),
                'Curly quotes total': int(_has_curly.sum()),
                'Curly quotes in Claude+GLM': int((_has_curly & (_tr['model'].str.startswith('claude-') | _tr['model'].str.startswith('glm-'))).sum()),
                'Em-dash total': int(_has_em.sum()),
                'Em-dash in Gemini': int((_has_em & _tr['model'].str.startswith('gemini-')).sum()),
                'Em-dash + Curly overlap': int((_has_em & _has_curly).sum()),
            }
            print('Train Typographic Invariant Audit (2,699 passages):', json.dumps(_audit, indent=2))
    
            _spec = json.loads((Path(PB115_DIR) / 'spec.json').read_text())
            _tr_ids = _tr['id'].tolist()
            _labels = sorted(_tr['model'].unique())
            _l2i = {l: i for i, l in enumerate(_labels)}
            _y = _tr['model'].map(_l2i).to_numpy(dtype=np.int64)
            _groups = _tr['prompt_id'].to_numpy()
            _f_df = pd.read_csv(os.path.join(PB115_DIR, 'flash_features.csv'), dtype={'id': str}).set_index('id').loc[_tr_ids]
            _g_df = pd.read_csv(os.path.join(PB115_DIR, 'glm53_features.csv'), dtype={'id': str}).set_index('id').loc[_tr_ids]
            _F = pd.concat([_f_df.add_prefix('flash:'), _g_df.add_prefix('glm53:')], axis=1).reindex(_tr_ids)
            for _c in _spec['diff_features']:
                _F[f'd:{_c}'] = _F[f'flash:{_c}'] - _F[f'glm53:{_c}']
            _X54 = _F[_spec['features_54']].to_numpy(np.float64)
            _X61 = pd.read_parquet(os.path.join(PB115_DIR, 'paired_token_features.parquet')).loc[_tr_ids][_spec['features_61']].to_numpy(np.float64)
            _X115 = np.hstack([_X54, _X61])
    
            _gkf = GroupKFold(n_splits=5)
            _oof54 = np.zeros((len(_y), 18))
            _oof115 = np.zeros((len(_y), 18))
            for _ti, _vi in _gkf.split(_X115, _y, _groups):
                _sc54 = StandardScaler().fit(_X54[_ti])
                _oof54[_vi] = LogisticRegression(C=0.05, max_iter=500).fit(_sc54.transform(_X54[_ti]), _y[_ti]).predict_proba(_sc54.transform(_X54[_vi]))
                _sc115 = StandardScaler().fit(_X115[_ti])
                _oof115[_vi] = LogisticRegression(C=0.025, max_iter=500).fit(_sc115.transform(_X115[_ti]), _y[_ti]).predict_proba(_sc115.transform(_X115[_vi]))
    
            _g53, _gf = _l2i['glm-5.3'], _l2i['glm-5.3-flash']
            _y_bin = np.isin(_y, [_g53, _gf])
            print(f'5-fold GroupKFold(prompt_id) LR54  BA18={balanced_accuracy_score(_y, _oof54.argmax(1)):.4f}, GLM_bin_BA={balanced_accuracy_score(_y_bin, (_oof54[:,_g53]+_oof54[:,_gf])>0.5):.4f}')
            print(f'5-fold GroupKFold(prompt_id) LR115 BA18={balanced_accuracy_score(_y, _oof115.argmax(1)):.4f}, GLM_bin_BA={balanced_accuracy_score(_y_bin, (_oof115[:,_g53]+_oof115[:,_gf])>0.5):.4f}')
    
            fig, axes = plt.subplots(1, 2, figsize=(12, 4))
            _bars = ['Spaced\nem-dash', 'Curly\nquotes', 'Em-dash\n(total)', 'Em-dash +\nCurly overlap']
            _vals = [_audit['Spaced em-dash total'], _audit['Curly quotes total'], _audit['Em-dash total'], _audit['Em-dash + Curly overlap']]
            axes[0].bar(_bars, _vals, color=['#2563eb', '#059669', '#d97706', '#dc2626'])
            axes[0].set_title('Train Typographic Invariant Counts (N=2,699)')
            axes[0].set_ylabel('Passage Count')
            for _idx, _v in enumerate(_vals):
                axes[0].text(_idx, _v + 15, str(_v), ha='center', fontsize=9)
    
            _models = ['LR-54\n(Legacy)', 'LR-115\n(PB-115)']
            _ba18s = [balanced_accuracy_score(_y, _oof54.argmax(1)), balanced_accuracy_score(_y, _oof115.argmax(1))]
            _binbas = [balanced_accuracy_score(_y_bin, (_oof54[:, _g53] + _oof54[:, _gf]) > 0.5),
                       balanced_accuracy_score(_y_bin, (_oof115[:, _g53] + _oof115[:, _gf]) > 0.5)]
            _x = np.arange(len(_models))
            axes[1].bar(_x - 0.18, _ba18s, width=0.35, label='18-Class BA', color='#3b82f6')
            axes[1].bar(_x + 0.18, _binbas, width=0.35, label='GLM Binary BA', color='#10b981')
            axes[1].set_xticks(_x)
            axes[1].set_xticklabels(_models)
            axes[1].set_ylim(0, 0.9)
            axes[1].set_title('GroupKFold(prompt_id) Likelihood Separation')
            axes[1].legend()
            plt.tight_layout()
            plt.show()
        except Exception as _diag_e:
            print('Commit diagnostic skipped:', repr(_diag_e))


# ===== CELL 9 (code) =====
%%writefile pngy_residual.py
"""Mass-preserving sibling log-ratio refinement; operates on post-blend logits."""
import re
import numpy as np
from scipy.special import logsumexp, softmax
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MARKERS = (",", ".", ";", ":", "!", "?", "—", "–", "’", "“", "”",
           "'", '"', "(", ")", "[", "]", "*", "", "**", " - ", "  ")
FUNCTIONS = ("the", "and", "but", "which", "however", "therefore", "moreover", "because", "perhaps",
             "might", "would", "could", "should", "also", "although", "overall", "finally", "we", "you", "i")
WORDS = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")

def features(texts):
    rows = []
    for value in texts:
        if not isinstance(value, str):
            value = str(value)
        counts = np.array([value.count(m) for m in MARKERS], dtype=np.float64)
        tokens = WORDS.findall(value)
        n, chars = max(1, len(tokens)), max(1, len(value))
        lengths = np.array([len(t) for t in tokens] or [0], dtype=float)
        lower = [t.lower() for t in tokens]
        shape = [np.log1p(len(tokens)), np.log1p(len(value)), chars/n,
                 len(set(lower))/n, lengths.mean(), lengths.std(),
                 sum(c.isupper() for c in value)/chars, sum(c.isdigit() for c in value)/chars,
                 sum(ord(c) > 127 for c in value)/chars, sum(c.isspace() for c in value)/chars]
        rows.append(np.r_[shape, counts/n, [lower.count(w)/n for w in FUNCTIONS]])
    return np.asarray(rows, dtype=np.float64)

def family_columns(labels):
    return [np.array([i for i, label in enumerate(labels) if label.startswith(f + "-")])
            for f in ("claude", "gpt", "gemini", "glm")]

def refine(log_probability, evidence, families, strength=0.10):
    z, style = np.asarray(log_probability, dtype=float), np.asarray(evidence, dtype=float)
    result = z.copy()
    for columns in families:
        if len(columns) < 2:
            continue
        p = softmax(z[:, columns], axis=1)
        q = np.maximum(style[:, columns], 1e-15)
        q /= q.sum(1, keepdims=True)
        top = np.partition(p, -2, axis=1)[:, -2:]
        gate = np.clip((0.65 - (top[:, 1] - top[:, 0])) / 0.65, 0, 1) * strength
        mixed = (1 - gate[:, None]) * p + gate[:, None] * q
        result[:, columns] = logsumexp(z[:, columns], axis=1, keepdims=True) + np.log(mixed)
    return result

class Residual:
    def __init__(self, labels):
        self.labels = list(labels)
        self.families = family_columns(labels)

    def fit(self, texts, target):
        x = features(texts)
        target = np.asarray(target)
        self.models = []
        for columns in self.families:
            if len(columns) < 2:
                continue
            selected = np.isin(target, np.asarray(self.labels)[columns])
            model = make_pipeline(StandardScaler(), LogisticRegression(
                C=0.03, max_iter=500, class_weight="balanced", random_state=166))
            model.fit(x[selected], target[selected])
            self.models.append((columns, model))
        return self

    def predict_log_probability(self, base, texts):
        x = features(texts)
        evidence = np.ones((len(x), len(self.labels)), dtype=float)
        for columns, model in self.models:
            p = model.predict_proba(x)
            for j, label in enumerate(model.classes_):
                evidence[:, self.labels.index(label)] = p[:, j]
        return refine(base, evidence, self.families)



# ===== CELL 10 (code) =====
%%writefile pipe.py
import gc
import os
import threading
import time
from collections import deque

import numpy as np


def _flat(x):
    if isinstance(x, dict):
        parts = [x[k] for k in sorted(x)]
    else:
        parts = x if isinstance(x, (tuple, list)) else [x]
    return np.concatenate([np.ravel(np.asarray(p, dtype=np.float64)) for p in parts])


def _agree(batches, work, workers, tag, log):
    probe = [batches[len(batches) // 2 + i] for i in range(workers)]
    try:
        ref = [work(b) for b in probe]
        if any(r is None for r in ref):
            return False
        got = [None] * workers
        err = []

        def go(i):
            try:
                got[i] = work(probe[i])
            except Exception as e:
                err.append(e)

        threads = [threading.Thread(target=go, args=(i,)) for i in range(workers)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        ok = not err and all(g is not None and np.abs(_flat(r) - _flat(g)).max() <= 2e-2 * (np.abs(_flat(r)).mean() + 1e-6) for r, g in zip(ref, got))
    except Exception as e:
        log(f'{tag}: concurrent check raised {e!r:.100}')
        ok = False
    log(f'{tag}: concurrent check {"passed" if ok else "failed, single worker"}')
    return ok


def pipelined(batches, work, store, fallback, workers=2, deadline=None, tag='pipe', log=print):
    batches = list(batches)
    t0 = time.time()
    workers = min(workers, int(os.environ.get('NTL_PIPE_WORKERS', workers)))
    if workers < 2 or len(batches) < 6 or not _agree(batches, work, workers, tag, log):
        workers = 1
    queue = deque(batches)
    redo = []
    lock = threading.Lock()
    stop = threading.Event()

    def loop():
        while not stop.is_set():
            if deadline is not None and time.time() >= deadline:
                return
            with lock:
                if not queue:
                    return
                b = queue.popleft()
            try:
                r = work(b)
            except Exception:
                with lock:
                    redo.append(b)
                stop.set()
                return
            with lock:
                if r is None:
                    redo.append(b)
                else:
                    store(b, r)

    if workers == 1:
        while queue and not (deadline is not None and time.time() >= deadline):
            b = queue.popleft()
            r = work(b)
            if r is None:
                redo.append(b)
            else:
                store(b, r)
    else:
        threads = [threading.Thread(target=loop) for _ in range(workers)]
        [t.start() for t in threads]
        [t.join() for t in threads]
    rest = redo + list(queue)
    if rest:
        gc.collect()
        try:
            import torch
            torch.cuda.empty_cache()
        except Exception:
            pass
    for b in rest:
        if deadline is not None and time.time() >= deadline:
            break
        fallback(b)
    log(f'{tag}: {len(batches)} batches, {workers} worker(s), {len(redo)} redone sequentially, {time.time() - t0:.0f}s')


def spans_devices(model):
    return len({p.device for p in model.parameters()}) > 1


# ===== CELL 11 (code) =====
%%writefile gauss.py
import itertools
import numpy as np
K = 18
DEFAULT = {"red": "wpca", "d": 256, "se_shrink": "lw", "sp_shrink": "lw", "lam_floor": 1e-4, "n_exact": 3, "inj": True,
           "iters": 5, "repel": True, "sp_scale": 1.0}

def _lse(A, axis=None, keepdims=False):
    m = np.max(A, axis=axis, keepdims=True); m = np.where(np.isfinite(m), m, 0.0)
    out = np.log(np.sum(np.exp(A - m), axis=axis, keepdims=True)) + m
    if keepdims: return out
    return np.squeeze(out, axis=axis) if axis is not None else float(out.item())

def log_softmax(L): return L - _lse(L, axis=1, keepdims=True)

def _lw_shrinkage(X):
    from sklearn.covariance import ledoit_wolf_shrinkage
    return float(ledoit_wolf_shrinkage(X, assume_centered=True))

def _shrunk(S, a):
    d = S.shape[0]; return (1 - a) * S + a * (np.trace(S) / d) * np.eye(d)

def _two_way(Z, y, pinv, G, iters=4):
    P = np.zeros((G, Z.shape[1])); cnt_p = np.bincount(pinv, minlength=G).astype(float)
    cls = np.unique(y); mu = np.zeros((K, Z.shape[1]))
    for _ in range(iters):
        R = Z - P[pinv]
        for c in cls: mu[c] = R[y == c].mean(0)
        R = Z - mu[y]; P = np.zeros_like(P); np.add.at(P, pinv, R); P /= cnt_p[:, None]
    return mu, P, cnt_p

def fit(X, y, prompts, cfg=None):
    c = dict(DEFAULT); c.update(cfg or {})
    X = np.asarray(X, dtype=np.float64); y = np.asarray(y); N, D = X.shape
    pu, pinv = np.unique(np.asarray(prompts), return_inverse=True); G = len(pu)
    mx = X.mean(0); sx = X.std(0); sx = np.where(sx > 1e-8, sx, 1.0); Xs = (X - mx) / sx
    if c["red"] == "none":
        V = np.eye(D)
    else:
        if c["red"] == "wpca":
            Pm = np.zeros((G, D)); np.add.at(Pm, pinv, Xs); Pm /= np.bincount(pinv)[:, None]; R = Xs - Pm[pinv]
        elif c["red"] == "pca": R = Xs
        else: raise ValueError(c["red"])
        d = int(min(c["d"], N - G - 1, D))
        if N < D:
            w, U = np.linalg.eigh(R @ R.T); o = np.argsort(w)[::-1][:d]; w, U = np.clip(w[o], 1e-12, None), U[:, o]
            V = (R.T @ U) / np.sqrt(w)
        else:
            _, _, Vt = np.linalg.svd(R, full_matrices=False); V = Vt[:d].T
    Z = Xs @ V; d = Z.shape[1]
    mu, P, ng = _two_way(Z, y, pinv, G)
    E = Z - mu[y] - P[pinv]; dof = max(N - G - len(np.unique(y)) + 1, 1)
    Se_raw = E.T @ E / dof
    ae = _lw_shrinkage(E) if c["se_shrink"] == "lw" else float(c["se_shrink"]); Se = _shrunk(Se_raw, ae)
    Pc = P - P.mean(0); Sp_raw = Pc.T @ Pc / max(G - 1, 1) - np.mean(1.0 / ng) * Se_raw
    ap = _lw_shrinkage(Pc) if c["sp_shrink"] == "lw" else float(c["sp_shrink"])
    tr = max(np.trace(Sp_raw), 1e-8 * np.trace(Se)); Sp = (1 - ap) * Sp_raw + ap * (tr / d) * np.eye(d); Sp *= c["sp_scale"]
    L = np.linalg.cholesky(Se); Li = np.linalg.inv(L); M = Li @ Sp @ Li.T; M = 0.5 * (M + M.T)
    lam, Q = np.linalg.eigh(M); lam = np.clip(lam, c["lam_floor"], None); A = Q.T @ Li
    W = V @ A.T
    return {"mx": mx, "sx": sx, "W": W, "m": mu @ A.T, "lam": lam, "T1": 1.0, "Tg": 1.0,
            "info": {"d": int(d), "a_e": round(ae, 4), "a_p": round(ap, 4), "lam_pct": np.round(np.percentile(lam, [5, 50, 95, 100]), 3).tolist()}, "cfg": c}

def transform(X, prm): return ((np.asarray(X, dtype=np.float64) - prm["mx"]) / prm["sx"]) @ prm["W"]

_MASK = {}
def _inj_mask(n, C):
    if (n, C) not in _MASK:
        grids = np.meshgrid(*[np.arange(C)] * n, indexing="ij"); bad = np.zeros([C] * n, bool)
        for i, j in itertools.combinations(range(n), 2): bad |= grids[i] == grids[j]
        _MASK[(n, C)] = bad
    return _MASK[(n, C)]

def singleton_ll(U, m, lam):
    R = U[:, None, :] - m[None]; return -0.5 * (R ** 2 / (1 + lam)).sum(-1)

def joint_terms(U, m, lam):
    n = len(U); gam = lam / (1 + n * lam); R = U[:, None, :] - m[None]
    a = -0.5 * (R ** 2 * (1 - gam)).sum(-1); G = R * np.sqrt(gam); B = np.einsum("icd,jed->ijce", G, G)
    return a, B

def joint_table(a, B):
    n, C = a.shape; Q = np.zeros([C] * n)
    for i in range(n):
        sh = [1] * n; sh[i] = C; Q = Q + a[i].reshape(sh)
    for i, j in itertools.combinations(range(n), 2):
        sh = [1] * n; sh[i] = C; sh[j] = C; Q = Q + B[i, j].reshape(sh)
    return Q

def exact_marginals(Q, T=1.0, inj=True):
    n = Q.ndim; C = Q.shape[0]; Qt = Q / T
    if inj and n >= 2: Qt = np.where(_inj_mask(n, C), -np.inf, Qt)
    lz = _lse(Qt); out = np.empty((n, C))
    for i in range(n):
        ax = tuple(k for k in range(n) if k != i); out[i] = (_lse(Qt, axis=ax) if ax else Qt) - lz
    return out

def em_marginals(U, m, lam, T=1.0, iters=5, repel=False, q0=None):
    n = len(U); v = lam / (1 + (n - 1) * lam)
    L = singleton_ll(U, m, lam) / T if q0 is None else np.log(np.clip(q0, 1e-300, None))
    q = np.exp(log_softmax(L))
    for _ in range(iters):
        s = U - q @ m; S = s.sum(0); Pm = (S[None] - s) * v
        R = U[:, None, :] - Pm[:, None, :] - m[None]; L = -0.5 * (R ** 2 / (1 + v)).sum(-1) / T
        if repel:
            lo = np.log(np.clip(1 - q, 1e-6, None)); L = L + (lo.sum(0)[None] - lo)
        q = np.exp(log_softmax(L))
    return log_softmax(L)

LAM_DIFF = 1e6
def lam_g(prm, cfg=None):
    c = dict(prm.get("cfg", DEFAULT)); c.update(cfg or {})
    return np.full_like(prm["lam"], LAM_DIFF) if c.get("diff") else prm["lam"]

def group_logpost(U, prm, T1=None, Tg=None, cfg=None):
    c = dict(prm.get("cfg", DEFAULT)); c.update(cfg or {}); n = len(U); lg = lam_g(prm, cfg)
    T1 = prm["T1"] if T1 is None else T1; Tg = prm["Tg"] if Tg is None else Tg
    if n == 1: return log_softmax(singleton_ll(U, prm["m"], prm["lam"]) / T1)
    if n <= c["n_exact"]:
        a, B = joint_terms(U, prm["m"], lg); return exact_marginals(joint_table(a, B), Tg, c["inj"])
    return em_marginals(U, prm["m"], lg, Tg, c["iters"], c["repel"])

def scores(X_pool, lab, prm, T1=None, Tg=None, cfg=None, U=None):
    U = transform(X_pool, prm) if U is None else U; lab = np.asarray(lab); n = len(U); out = np.empty((n, prm["m"].shape[0]))
    sizes = np.bincount(lab); s1 = sizes[lab] == 1
    T1 = prm["T1"] if T1 is None else T1
    if s1.any(): out[s1] = log_softmax(singleton_ll(U[s1], prm["m"], prm["lam"]) / T1)
    for g in np.where(sizes >= 2)[0]:
        ii = np.where(lab == g)[0]; out[ii] = group_logpost(U[ii], prm, T1, Tg, cfg)
    return out


# ===== CELL 12 (code) =====
%%writefile atlas_infer.py
import gc
import json
import os
import re
import threading
import time

import numpy as np
import torch
from safetensors.torch import load_file
from torch import nn
from torch.nn import functional as F

from pipe import pipelined

TEMPERATURES = (1.0, 2.0, 4.0, 8.0)
HEAD_CHUNK_TOKENS = 64


class Route(threading.local):
    labels = None


class SourceLinear(nn.Module):
    def __init__(self, base, sources, rank, alpha, route):
        super().__init__()
        self.base = base
        self.route = route
        self.scaling = alpha / rank
        dev = base.weight.device
        self.a = nn.Parameter(torch.zeros(rank, base.in_features, device=dev, dtype=torch.float32), requires_grad=False)
        self.b = nn.Parameter(torch.zeros(sources, base.out_features, rank, device=dev, dtype=torch.float32), requires_grad=False)

    def forward(self, x):
        labels = self.route.labels
        if labels is None or labels.numel() != x.shape[0]:
            raise ValueError('source label missing for a batch row')
        out = self.base(x)
        delta = torch.bmm(F.linear(x.float(), self.a), self.b.index_select(0, labels.to(self.b.device)).transpose(1, 2))
        return out + (delta * self.scaling).to(out.dtype)


def score_columns(logp, mask):
    lp = logp.float()
    valid = mask.float().unsqueeze(1)
    mean_lp = (lp * valid).sum(-1) / valid.sum(-1).clamp_min(1)
    gap = (lp.unsqueeze(1) - lp.unsqueeze(2)).clamp_min(0).sum(2)
    cols = [mean_lp] + [(torch.exp(-gap / t) * valid).sum(-1) / valid.sum(-1).clamp_min(1) for t in TEMPERATURES]
    return torch.stack(cols, -1)


class AtlasModel(nn.Module):
    def __init__(self, base, labels, rank, alpha):
        super().__init__()
        self.base = base
        self.labels = list(labels)
        self.route = Route()
        self.base.requires_grad_(False)
        self.base.config.use_cache = False
        hit = [(n, m) for n, m in self.base.named_modules() if n.split('.')[-1] in ('q_proj', 'k_proj', 'v_proj', 'o_proj') and isinstance(m, nn.Linear)]
        if not hit:
            raise ValueError('no attention projections found')
        for name, m in hit:
            parent, leaf = name.rsplit('.', 1)
            setattr(self.base.get_submodule(parent), leaf, SourceLinear(m, len(labels), rank, alpha, self.route))
        emb = self.base.get_input_embeddings().weight
        self.control = nn.Parameter(torch.zeros(len(labels), 1, emb.shape[1], device=emb.device, dtype=torch.float32), requires_grad=False)

    @property
    def device(self):
        return self.control.device

    def load_state(self, state):
        own = {n: p for n, p in self.named_parameters() if n.endswith(('.a', '.b')) or n == 'control'}
        if set(own) != set(state):
            raise ValueError(f'adapter key mismatch: {sorted(set(own) ^ set(state))[:6]}')
        with torch.no_grad():
            for n, p in own.items():
                t = state[n]
                if tuple(t.shape) != tuple(p.shape) or not torch.isfinite(t).all():
                    raise ValueError(f'bad adapter tensor {n}')
                p.copy_(t.to(device=p.device, dtype=p.dtype))

    def token_logp(self, ids, mask, labels):
        self.route.labels = labels
        tok = self.base.get_input_embeddings()(ids)
        ctrl = self.control.index_select(0, labels).to(tok.dtype)
        embeds = torch.cat([ctrl, tok], 1)
        attn = torch.cat([mask.new_ones(len(ids), 1), mask], 1)
        hid = self.base.model(inputs_embeds=embeds, attention_mask=attn, use_cache=False).last_hidden_state[:, 1:-1]
        tgt = ids[:, 1:]
        head = self.base.get_output_embeddings()
        parts = []
        for s in range(0, hid.shape[1], HEAD_CHUNK_TOKENS):
            h, y = hid[:, s:s + HEAD_CHUNK_TOKENS], tgt[:, s:s + HEAD_CHUNK_TOKENS]
            logits = head(h.to(head.weight.device)).float()
            parts.append(-F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.to(logits.device).reshape(-1), reduction='none').reshape(y.shape))
        return torch.cat(parts, 1).to(ids.device)

    @torch.no_grad()
    def score(self, ids, mask, chunk=3):
        outs = []
        for first in range(0, len(self.labels), chunk):
            last = min(len(self.labels), first + chunk)
            src = torch.arange(first, last, device=ids.device).repeat_interleave(len(ids))
            lp = self.token_logp(ids.repeat(last - first, 1), mask.repeat(last - first, 1), src)
            outs.append(lp.reshape(last - first, len(ids), -1).transpose(0, 1))
        cols = score_columns(torch.cat(outs, 1), mask[:, 1:])
        return cols, torch.isfinite(cols).flatten(1).all(1)


def split_device_map(base_path, n_gpu, head_weight=2.4):
    from accelerate import init_empty_weights
    from transformers import AutoConfig, AutoModelForCausalLM
    if n_gpu < 2:
        return {'': 0}
    cfg = AutoConfig.from_pretrained(base_path)
    with init_empty_weights():
        meta = AutoModelForCausalLM.from_config(cfg, torch_dtype=torch.float16)
    first = int(round((cfg.num_hidden_layers + head_weight) / 2.0))
    dm = {'model.embed_tokens': 0, 'model.rotary_emb': 0, 'model.norm': 1, 'lm_head': 1}
    for i in range(cfg.num_hidden_layers):
        dm[f'model.layers.{i}'] = 0 if i < first else 1
    tensors = [n for n, _ in meta.named_parameters()] + [n for n, _ in meta.named_buffers()]
    missing = [n for n in tensors if not any(n == k or n.startswith(k + '.') for k in dm)]
    if missing:
        raise RuntimeError(f'device map does not cover {missing[:3]}')
    return dm


class Scorer:
    def __init__(self, base_path, bundle_dir, log=print):
        self.log = log
        meta = json.load(open(os.path.join(bundle_dir, 'atlas_bundle.json'), encoding='utf-8'))
        self.labels = list(meta['labels'])
        cfg = meta['config']
        n_gpu = torch.cuda.device_count()
        t0 = time.time()
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.tok = AutoTokenizer.from_pretrained(base_path)
        self.tok.padding_side = 'right'
        if self.tok.pad_token_id is None:
            self.tok.pad_token = self.tok.eos_token
        try:
            dm = split_device_map(base_path, n_gpu)
        except Exception as e:
            self.log(f'explicit device map failed ({e!r:.100}), using device_map=auto')
            dm = 'auto'
        base = AutoModelForCausalLM.from_pretrained(base_path, dtype=torch.float16, attn_implementation='sdpa', device_map=dm)
        if any(p.device.type != 'cuda' for p in base.parameters()):
            raise RuntimeError('ATLAS base did not fit on the GPUs')
        self.model = AtlasModel(base, self.labels, cfg['rank'], cfg['alpha'])
        self.model.load_state(load_file(os.path.join(bundle_dir, 'adapters.safetensors')))
        self.model.eval()
        per_dev = {}
        for p in base.parameters():
            per_dev[str(p.device)] = per_dev.get(str(p.device), 0) + p.numel() * p.element_size()
        self.max_len = int(cfg['max_length'])
        head_path = os.path.join(bundle_dir, 'atlas_head.json')
        self.head = json.load(open(head_path)) if os.path.exists(head_path) else None
        lite_path = os.path.join(bundle_dir, 'atlas_head_meanlp.json')
        self.lite = json.load(open(lite_path)) if os.path.exists(lite_path) else None
        self.log(f'atlas loaded in {time.time() - t0:.0f}s, weights per device: ' + ', '.join(f'{k} {v / 2 ** 30:.1f} GiB' for k, v in sorted(per_dev.items())))
        self.n_gpu = n_gpu

    def encode(self, texts):
        return self.tok(list(texts), truncation=True, max_length=self.max_len)['input_ids']

    def _pack(self, enc, rows):
        pk = self.tok.pad({'input_ids': [enc[int(i)] for i in rows]}, padding=True, return_tensors='pt')
        return pk['input_ids'].to(self.model.device), pk['attention_mask'].to(self.model.device)

    def _chunks(self, enc, rows, batch, chunk, max_tokens):
        lens = np.array([len(enc[int(i)]) for i in rows])
        order = np.asarray(rows)[np.argsort(-lens, kind='stable')]
        out, a = [], 0
        while a < len(order):
            width = max(1, len(enc[int(order[a])]))
            size = max(1, min(batch, max_tokens // (chunk * width)))
            out.append(order[a:a + size])
            a += size
        return out

    def _score_rows(self, enc, rows, chunk):
        ids, mask = self._pack(enc, rows)
        p, ok = self.model.score(ids, mask, chunk)
        return p.float().cpu().numpy(), ok.cpu().numpy()

    def run(self, enc, rows, deadline, batch=4, chunk=3, max_tokens=14000, workers=2):
        out = np.zeros((len(enc), len(self.labels), 5), np.float32)
        done = np.zeros(len(enc), dtype=bool)
        chunks = self._chunks(enc, rows, batch, chunk, max_tokens)
        total = float(sum(len(enc[int(i)]) for i in rows))
        stat = {'invalid': 0, 'oom': 0, 'tokens': 0, 'rows': 0, 'next': 200, 't0': time.time()}

        def work(item):
            return self._score_rows(enc, item, chunk)

        def store(item, res):
            p, ok = res
            good = ok & np.isfinite(p).reshape(len(p), -1).all(1)
            out[item[good]] = p[good]
            done[item[good]] = True
            stat['invalid'] += int((~good).sum())
            stat['rows'] += len(item)
            stat['tokens'] += sum(len(enc[int(i)]) for i in item)
            if stat['rows'] >= stat['next']:
                stat['next'] += 200
                spent = time.time() - stat['t0']
                self.log(f"atlas {stat['rows']}/{len(rows)} rows, {spent:.0f}s elapsed, about {spent / stat['tokens'] * (total - stat['tokens']):.0f}s left")

        def fallback(item, c=chunk):
            try:
                store(item, self._score_rows(enc, item, c))
            except torch.cuda.OutOfMemoryError:
                gc.collect()
                torch.cuda.empty_cache()
                stat['oom'] += 1
                if len(item) > 1:
                    half = len(item) // 2
                    fallback(item[:half], c)
                    fallback(item[half:], c)
                elif c > 1:
                    fallback(item, 1)
                else:
                    stat['invalid'] += 1

        pipelined(chunks, work, store, fallback, workers if self.n_gpu >= 2 else 1, deadline, 'atlas', self.log)
        self.log(f"atlas scored {int(done.sum())}/{len(rows)} rows in {time.time() - stat['t0']:.0f}s (invalid {stat['invalid']}, oom retries {stat['oom']})")
        return out, done

    def run_candidates(self, enc, cand, deadline, max_seqs=16, max_tokens=8192, workers=1):
        n, k = cand.shape
        rows = np.repeat(np.arange(n), k)
        labels = cand.ravel()
        lens = np.array([len(enc[int(r)]) for r in rows])
        order = np.argsort(-lens, kind='stable')
        batches, a = [], 0
        while a < len(order):
            size = max(1, min(max_seqs, max_tokens // max(1, int(lens[order[a]]))))
            batches.append(order[a:a + size])
            a += size
        out = np.full(n * k, np.nan, np.float32)
        stat = {'done': 0, 'next': 2000, 't0': time.time(), 'oom': 0}

        @torch.no_grad()
        def work(item):
            pk = self.tok.pad({'input_ids': [enc[int(rows[i])] for i in item]}, padding=True, return_tensors='pt')
            ids, mask = pk['input_ids'].to(self.model.device), pk['attention_mask'].to(self.model.device)
            lp = self.model.token_logp(ids, mask, torch.as_tensor(labels[item], device=ids.device))
            valid = mask[:, 1:].float()
            return ((lp * valid).sum(1) / valid.sum(1).clamp_min(1)).float().cpu().numpy()

        def store(item, vals):
            out[item] = np.where(np.isfinite(vals), vals, np.nan)
            stat['done'] += len(item)
            if stat['done'] >= stat['next']:
                stat['next'] += 2000
                spent = time.time() - stat['t0']
                self.log(f"atlas lite {stat['done']}/{len(order)} sequences, {spent:.0f}s elapsed, about {spent / stat['done'] * (len(order) - stat['done']):.0f}s left")

        def fallback(item):
            try:
                store(item, work(item))
            except torch.cuda.OutOfMemoryError:
                gc.collect()
                torch.cuda.empty_cache()
                stat['oom'] += 1
                if len(item) > 1:
                    half = len(item) // 2
                    fallback(item[:half])
                    fallback(item[half:])

        pipelined(batches, work, store, fallback, workers if self.n_gpu >= 2 else 1, deadline, 'atlas lite', self.log)
        out = out.reshape(n, k)
        done = np.isfinite(out).all(1)
        self.log(f"atlas lite scored {int(done.sum())}/{n} rows ({n * k} sequences) in {time.time() - stat['t0']:.0f}s (oom retries {stat['oom']})")
        return out, done

    def candidate_logprobs(self, mean_lp, cand):
        z = self.lite['slope'] * mean_lp + np.asarray(self.lite['b'])[cand]
        z = z - z.max(1, keepdims=True)
        return z - np.log(np.exp(z).sum(1, keepdims=True))

    def calibrated(self, scores):
        feats = scores - scores.mean(1, keepdims=True)
        z = (feats / np.asarray(self.head['std'])) @ np.asarray(self.head['a']) + np.asarray(self.head['b'])
        z = z - z.max(1, keepdims=True)
        return z - np.log(np.exp(z).sum(1, keepdims=True))

    def close(self):
        del self.model
        gc.collect()
        torch.cuda.empty_cache()


# ===== CELL 13 (code) =====
%%writefile native_q8.py
import argparse
import gc
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np
import pandas as pd

INSTRUCTION = 'Instruct: Identify the language model that generated the text based on its writing style.\nQuery: '
DEPTHS = (3, 6, 9, 12, 18, 24, 30, 36)
SUFFIXES = ('q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj')
RANK = 16
SCALE = 2.0
TOKEN_LIMIT = 512
TERMINAL = 151643


def log_softmax(z):
    z = np.asarray(z, dtype=np.float64)
    z = z - z.max(axis=-1, keepdims=True)
    return z - np.log(np.exp(z).sum(axis=-1, keepdims=True))


def calibrate(plain, centered, bias, groups, selections, use_centered=True):
    plain, centered, bias = (np.asarray(x, dtype=np.float64) for x in (plain, centered, bias))
    groups = np.asarray(groups)
    folds = plain.shape[0]
    assert plain.shape == centered.shape and plain.ndim == 3 and plain.shape[-1] == 18
    assert bias.shape == (folds, 18) and groups.shape == (plain.shape[1],) and len(selections) == folds
    assert all(np.isfinite(x).all() for x in (plain, centered, bias))
    _, inverse = np.unique(groups, return_inverse=True)
    count = np.bincount(inverse)
    eligible = (count[inverse] >= 2) & (count[inverse] <= 18)
    out = []
    for k, state in enumerate(selections):
        assert not state['outer_labels_used'] and state['centered_head_trained']
        assert state['plain_scale'] > 0 and state['centered_scale'] > 0
        means = np.zeros((len(count), 18))
        np.add.at(means, inverse, centered[k])
        means /= count[:, None]
        relative = centered[k] - means[inverse] + bias[k]
        a = log_softmax(plain[k] * state['plain_scale'])
        b = log_softmax(relative * state['centered_scale'])
        weight = float(state['selected_centered_weight'])
        assert 0 <= weight <= 0.5
        fraction = np.where(eligible & use_centered, weight, 0.0)[:, None]
        out.append(log_softmax((1 - fraction) * a + fraction * b))
    return np.stack(out)


def windows(tokenizer, texts):
    prefix = tokenizer(INSTRUCTION, add_special_tokens=False)['input_ids']
    assert tokenizer('', add_special_tokens=True)['input_ids'] == [TERMINAL], 'unexpected end-of-text handling'
    capacity = TOKEN_LIMIT - len(prefix) - 1
    first_capacity = TOKEN_LIMIT - 1
    full = tokenizer([INSTRUCTION + str(t) for t in texts], truncation=False, add_special_tokens=False)['input_ids']
    seqs, owners, weights = [], [], []
    for row, tokens in enumerate(full):
        assert len(tokens) > 0
        seqs.append(tokens[:first_capacity] + [TERMINAL])
        owners.append(row)
        weights.append(max(1, min(len(tokens), first_capacity) - len(prefix)))
        pos = first_capacity
        while pos < len(tokens):
            chunk = tokens[pos:pos + capacity]
            seqs.append(prefix + chunk + [TERMINAL])
            owners.append(row)
            weights.append(len(chunk))
            pos += len(chunk)
    return seqs, np.asarray(owners), np.asarray(weights, dtype=np.float64)


class NativeQ8:
    def __init__(self, base, assets, work, log=print, gpus=None):
        import torch
        from torch import nn
        from transformers import AutoModel, AutoTokenizer
        self.torch, self.nn, self.log = torch, nn, log
        torch.set_num_threads(2)
        for key in ('allow_tf32', 'allow_fp16_reduced_precision_reduction', 'allow_bf16_reduced_precision_reduction'):
            setattr(torch.backends.cuda.matmul, key, False)
        torch.backends.cudnn.allow_tf32 = False
        self.assets = Path(assets)
        self.labels = json.loads((self.assets / 'manifest.json').read_text())['classes']
        origin = Path(base)
        index = json.loads((self.assets / 'base' / 'model.safetensors.index.json').read_text())
        shards = sorted(set(index['weight_map'].values()))
        small = ['config.json', 'model.safetensors.index.json', 'tokenizer.json', 'tokenizer_config.json', 'merges.txt', 'vocab.json']
        self.staged = Path(work) / 'native-q8-base'
        self.staged.mkdir(parents=True, exist_ok=True)
        for name in small:
            src = self.assets / 'base' / name
            assert src.is_file(), str(src)
            dst = self.staged / name
            if not dst.exists():
                shutil.copyfile(src, dst)
        for name in shards:
            src, dst = origin / name, self.staged / name
            assert src.is_file(), str(src)
            if not dst.exists():
                try:
                    os.symlink(src, dst)
                except OSError:
                    shutil.copyfile(src, dst)
        for k in range(5):
            assert (self.assets / f'fold{k}' / 'trainables.safetensors').is_file(), k
        cfg = json.loads((self.staged / 'config.json').read_text())
        self.layers, self.hidden = cfg['num_hidden_layers'], cfg['hidden_size']
        assert self.layers == 36
        gpus = gpus if gpus is not None else torch.cuda.device_count()
        assert gpus >= 1
        self.head_device = 'cuda:0'
        place = {'embed_tokens': 0, 'norm': gpus - 1, 'rotary_emb': gpus - 1}
        cut = 16 if gpus >= 2 else self.layers
        place.update({f'layers.{i}': 0 if i < cut else 1 for i in range(self.layers)})
        self.tokenizer = AutoTokenizer.from_pretrained(self.staged, local_files_only=True)
        self.tokenizer.padding_side = 'right'
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        loaded = AutoModel.from_pretrained(self.staged, local_files_only=True, dtype=torch.float16, device_map=place,
                                           attn_implementation='sdpa', output_loading_info=True)
        if isinstance(loaded, tuple):
            self.model, info = loaded
            assert not any(info.get(k) for k in ('missing_keys', 'mismatched_keys', 'error_msgs', 'unexpected_keys')), info
        else:
            self.model = loaded
        self.model.config.use_cache = False
        self.loras = {}
        for name, mod in list(self.model.named_modules()):
            if isinstance(mod, nn.Linear) and name.rsplit('.', 1)[-1] in SUFFIXES:
                wrapped = self._lora(mod)
                parent, attr = name.rsplit('.', 1)
                setattr(self.model.get_submodule(parent), attr, wrapped)
                self.loras[name] = wrapped
        assert len(self.loras) == self.layers * len(SUFFIXES), len(self.loras)
        dev = self.head_device
        self.norms = nn.ModuleList([nn.LayerNorm(self.hidden, device=dev, dtype=torch.float32) for _ in DEPTHS])
        self.plain = nn.Linear(self.hidden * len(DEPTHS), 18, device=dev, dtype=torch.float32)
        self.centered = nn.Linear(self.hidden * len(DEPTHS), 18, device=dev, dtype=torch.float32)
        self.model.requires_grad_(False).eval()
        for m in (self.norms, self.plain, self.centered):
            m.requires_grad_(False).eval()
        self.expected = {}
        for name, mod in self.loras.items():
            self.expected[f'encoder.backbone.base_model.model.{name}.lora_A.default.weight'] = mod.a.weight
            self.expected[f'encoder.backbone.base_model.model.{name}.lora_B.default.weight'] = mod.b.weight
        for prefix, m in (('norms', self.norms), ('plain', self.plain), ('centered', self.centered)):
            self.expected.update({f'{prefix}.{n}': p for n, p in m.named_parameters()})
        assert len(self.expected) == 2 * len(self.loras) + 2 * len(DEPTHS) + 4
        self.current = None

    def _lora(self, base):
        torch, nn = self.torch, self.nn

        class TaskLoRA(nn.Module):
            def __init__(self, layer):
                super().__init__()
                self.base_layer = layer
                dev = layer.weight.device
                self.a = nn.Linear(layer.in_features, RANK, bias=False, device=dev, dtype=torch.float32)
                self.b = nn.Linear(RANK, layer.out_features, bias=False, device=dev, dtype=torch.float32)

            def forward(self, x):
                result = self.base_layer(x)
                return (result + self.b(self.a(x.float())) * SCALE).to(result.dtype)

        return TaskLoRA(base)

    def load_fold(self, fold):
        if self.current == fold:
            return
        from safetensors.torch import load_file
        torch = self.torch
        state = load_file(str(self.assets / f'fold{fold}' / 'trainables.safetensors'))
        assert set(state) == set(self.expected), (sorted(set(state) - set(self.expected))[:3], sorted(set(self.expected) - set(state))[:3])
        with torch.inference_mode():
            for name, param in self.expected.items():
                assert state[name].shape == param.shape and state[name].dtype == torch.float32, name
                assert torch.isfinite(state[name]).all(), name
                param.copy_(state[name].to(param.device))
        del state
        gc.collect()
        self.current = fold

    def _features(self, seqs, idx):
        torch = self.torch
        batch = self.tokenizer.pad({'input_ids': [seqs[i] for i in idx]}, padding=True, return_tensors='pt').to('cuda:0')
        out = self.model(**batch, output_hidden_states=True, use_cache=False, return_dict=True)
        assert len(out.hidden_states) == self.layers + 1
        pos = batch['attention_mask'].sum(1) - 1
        rows = torch.arange(len(idx))
        parts = []
        for depth, norm in zip(DEPTHS, self.norms):
            hs = out.last_hidden_state if depth == self.layers else out.hidden_states[depth]
            pooled = hs[rows.to(hs.device), pos.to(hs.device)].float()
            if depth == self.layers:
                pooled = self.nn.functional.normalize(pooled, dim=-1)
            parts.append(norm(pooled.to(self.head_device)))
        return torch.cat(parts, dim=-1)

    def predict(self, texts, folds=range(5), batch_size=4, deadline=None, on_fold=None):
        torch = self.torch
        seqs, owners, weights = windows(self.tokenizer, texts)
        order = sorted(range(len(seqs)), key=lambda i: (len(seqs[i]), seqs[i]))
        n = len(texts)
        res = {'plain': [], 'centered': [], 'centered_bias': [], 'folds': []}
        finite = np.ones(n, dtype=bool)
        for fold in folds:
            if deadline is not None and time.time() > deadline:
                self.log(f'native: deadline reached before fold {fold}')
                break
            self.load_fold(fold)
            t0 = time.time()
            vals = {'plain': np.zeros((n, 18)), 'centered': np.zeros((n, 18))}
            with torch.inference_mode():
                for s in range(0, len(order), batch_size):
                    idx = order[s:s + batch_size]
                    try:
                        feats = self._features(seqs, idx)
                    except torch.cuda.OutOfMemoryError:
                        torch.cuda.empty_cache()
                        feats = torch.cat([self._features(seqs, [i]) for i in idx], 0)
                    ok = torch.isfinite(feats).all(1).cpu().numpy()
                    if not ok.all():
                        for i, good in zip(idx, ok):
                            if not good:
                                finite[owners[i]] = False
                        feats = torch.nan_to_num(feats)
                    own = owners[idx]
                    for name, head in (('plain', self.plain), ('centered', self.centered)):
                        sc = head(feats).float().cpu().numpy().astype(np.float64)
                        np.add.at(vals[name], own, sc * weights[idx][:, None])
                    del feats
            denom = np.bincount(owners, weights=weights, minlength=n)[:, None]
            for name in ('plain', 'centered'):
                res[name].append(vals[name] / denom)
            res['centered_bias'].append(self.centered.bias.detach().cpu().numpy().astype(np.float64).copy())
            res['folds'].append(int(fold))
            self.log(f'native: fold {fold} done, {n} rows, {len(seqs)} windows, {time.time() - t0:.0f}s, non-finite rows {int((~finite).sum())}')
            if on_fold is not None:
                on_fold({k: np.stack(v) if k != 'folds' else np.asarray(v) for k, v in res.items()}, finite)
        return {k: np.stack(v) if k != 'folds' else np.asarray(v) for k, v in res.items()}, finite


def save(path, ids, labels, res, finite):
    tmp = str(path) + '.tmp.npz'
    np.savez(tmp, ids=np.asarray(ids, dtype=str), labels=np.asarray(labels), finite=finite, **res)
    os.replace(tmp, path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--base', required=True)
    p.add_argument('--assets', required=True)
    p.add_argument('--query', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--work', required=True)
    p.add_argument('--batch', type=int, default=4)
    p.add_argument('--deadline', type=float, default=0.0)
    p.add_argument('--limit', type=int, default=0)
    a = p.parse_args()
    T0 = time.time()

    def log(*x):
        print(f'[{time.time() - T0:7.0f}s]', *x, flush=True)

    frame = pd.read_csv(a.query, dtype={'id': str})
    assert frame.id.is_unique and len(frame)
    if a.limit:
        frame = frame.iloc[:a.limit]
    texts = frame.text.fillna('').astype(str).tolist()
    model = NativeQ8(a.base, a.assets, a.work, log=log)
    log('native: backbone and heads built')
    res, finite = model.predict(texts, batch_size=a.batch, deadline=a.deadline or None,
                                on_fold=lambda r, f: save(a.out, frame.id.values, model.labels, r, f))
    assert len(res['folds']), 'no fold finished'
    save(a.out, frame.id.values, model.labels, res, finite)
    log('native: saved', a.out, 'folds', res['folds'].tolist())


if __name__ == '__main__':
    main()


# ===== CELL 14 (code) =====
%%writefile ntl660_readout.py
import json
import re
from pathlib import Path

import joblib
import numpy as np
from scipy.sparse import csr_matrix, diags, hstack

LABELS = sorted(['gpt-5.5', 'gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-6-astra',
                 'gemini-3.1-pro-preview', 'gemini-3.6-flash', 'gemini-3.7-flash', 'gemini-3.8-flash',
                 'claude-fable-5', 'claude-opus-4-6', 'claude-opus-4-8', 'claude-opus-5', 'claude-sonnet-5',
                 'qwen3.8-max', 'glm-5.3', 'glm-5.3-flash', 'kimi-k3'])
FUNCTION_WORDS = frozenset('a an the and or but if while although because as so than that which who whom whose this these those it its they them their theirs he him his she her hers we us our ours you your yours i me my mine in on at to from with without for of by over under between through into about is are was were be been being have has had do does did can could will would shall should may might must not no nor all any some each every both either neither other another such only also just very too more most less least here there when where why how what whether then now still yet even much many few little'.split())
VIEWS = [('char', 3, 5, 250000, 1.), ('word', 1, 3, 180000, .7),
         ('shape', 2, 6, 60000, .5), ('function', 1, 3, 50000, .5)]


def shape_view(text):
    return re.sub(r'[^\W\d_]+', lambda m: 'X' if m[0].isupper() else 'x', text)


def function_view(text):
    return ' '.join(t.lower() if t.lower() in FUNCTION_WORDS or not t.isalnum() else 'CONTENT'
                    for t in re.findall(r'\w+|[^\w\s]', text))


def prepare(texts, view, keep=()):
    if view == 'shape':
        return [shape_view(t) for t in texts]
    if view == 'function':
        return [function_view(t) for t in texts]
    if view == 'distort':
        keep = set(keep)
        return [re.sub(r"[A-Za-z’']+", lambda m: m[0] if m[0].lower() in keep else '*', t) for t in texts]
    return texts


def log_softmax(z):
    z = z - z.max(1, keepdims=True)
    return z - np.log(np.exp(z).sum(1, keepdims=True))


def softmax(z):
    z = z - z.max(1, keepdims=True)
    z = np.exp(z)
    return z / z.sum(1, keepdims=True)


def sparse_group_centre(X, groups, lo=2, hi=18):
    X = csr_matrix(X)
    _, inv, cnt = np.unique(np.asarray(groups), return_inverse=True, return_counts=True)
    keep = np.flatnonzero((cnt >= lo) & (cnt <= hi))
    if not len(keep):
        return X.copy()
    col = np.full(len(cnt), -1)
    col[keep] = np.arange(len(keep))
    rows = np.flatnonzero(col[inv] >= 0)
    M = csr_matrix((np.ones(len(rows)), (rows, col[inv][rows])), shape=(X.shape[0], len(keep)))
    means = diags(1.0 / cnt[keep]) @ (M.T @ X)
    return (X - M @ means).tocsr()


def style_groups(texts):
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform
    from sklearn.feature_extraction.text import TfidfVectorizer
    if len(texts) < 2:
        return np.ones(len(texts), dtype=int)
    try:
        X = TfidfVectorizer(stop_words='english', sublinear_tf=True, max_features=100000,
                            dtype=np.float32).fit_transform(texts)
        D = np.clip(1.0 - (X @ X.T).toarray(), 0., 1.)
    except ValueError as exc:
        if 'empty vocabulary' not in str(exc):
            raise
        D = np.ones((len(texts), len(texts)), dtype=np.float32) - np.eye(len(texts), dtype=np.float32)
    med = max(float(np.median(D[np.triu_indices(len(texts), 1)])), 1e-6)
    D = np.asarray(D / med, dtype=np.float64).copy()
    np.fill_diagonal(D, 0.)
    return fcluster(linkage(squareform(D, checks=False), method='average'), .90, criterion='distance')


class Readout:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.meta = json.loads((self.folder / 'metadata.json').read_text())
        if self.meta['labels'] != LABELS:
            raise ValueError('Unexpected canonical class order')
        self.vectorizers = [joblib.load(self.folder / e['file']) for e in self.meta['views']]
        from sklearn.feature_extraction.text import TfidfVectorizer
        assert all(type(v) is TfidfVectorizer and not callable(v.analyzer) and
                   v.preprocessor is None and v.tokenizer is None for v in self.vectorizers)

    def matrix(self, texts):
        return hstack([v.transform(prepare(texts, e['view'], self.meta.get('keep', []))) * e['weight']
                       for v, e in zip(self.vectorizers, self.meta['views'])], format='csr')

    def raw(self, X, state='model'):
        with np.load(self.folder / (state + '.npz'), allow_pickle=False) as z:
            scores = np.asarray(X @ z['coef'].T) + z['intercept']
            classes = z['classes'].copy()
        if len(classes) == 2 and scores.shape[1] == 1:
            scores = np.column_stack([-scores[:, 0], scores[:, 0]])
        return scores, classes

    def scores(self, texts, state='model'):
        return self.raw(self.matrix(texts), state)


def core_votes(root, texts):
    votes = {}
    for key, weight in [('svc4', 12.0), ('tfidf', .25), ('distort', .10)]:
        r = Readout(Path(root) / 'core' / key)
        scores, classes = r.scores(texts)
        assert classes.tolist() == list(range(len(LABELS)))
        votes[key] = log_softmax(scores) * weight
    return votes


def complementary_style(root, texts):
    root = Path(root)
    r = Readout(root / 'comp' / 'stylegram')
    X = r.matrix(texts)
    d, classes = r.raw(X, 'plain')
    assert classes.tolist() == list(range(len(LABELS)))
    P = softmax(d)
    groups = style_groups(texts)
    sizes = np.bincount(groups)[groups]
    rows = (sizes >= 2) & (sizes <= 18)
    if rows.any():
        d, _ = r.raw(sparse_group_centre(X[rows], groups[rows]), 'twin')
        P[rows] = softmax(d)
    gates = {}
    for family in ['claude', 'gpt', 'gemini', 'glm']:
        g = Readout(root / 'comp' / 'gates' / family)
        d, classes = g.scores(texts)
        expected = [i for i, label in enumerate(LABELS) if label.startswith(family)]
        assert classes.tolist() == expected
        gates[family] = d
    return P, gates, groups


# ===== CELL 15 (code) =====
%%writefile gsq_infer_model.py
import json
import math
import struct
import time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from accelerate.utils import set_module_tensor_to_device
from transformers import AutoTokenizer
from transformers.models.qwen3_5.configuration_qwen3_5 import Qwen3_5TextConfig
from transformers.models.qwen3_5 import modeling_qwen3_5 as qm
from gsq_infer_layers import GSQLinear,DenseFrozenLinear
from delta_turing import triangular_chunk_gated_delta_rule

REVISION="b5ce0b76f60020a875dee4f6ec9d934cca4121e4"


class TensorReader:
    def __init__(self,base):
        self.base=Path(base)
        self.index=json.loads((self.base/"model.safetensors.index.json").read_text())["weight_map"]
        self.headers,self.maps={},{}
        for shard in sorted(set(self.index.values())):
            path=self.base/shard
            assert path.is_file(),f"Missing exact GSQ shard: {path}"
            with path.open("rb") as stream:
                size=struct.unpack("<Q",stream.read(8))[0];assert size<2**21
                self.headers[shard]=(8+size,json.loads(stream.read(size)))
            self.maps[shard]=np.memmap(path,dtype=np.uint8,mode="r")
        missing=[key for key,shard in self.index.items() if key not in self.headers[shard][1]]
        assert all(key.startswith("mtp.") for key in missing),missing
        self.stale_mtp_keys=missing

    def has(self,key):
        return key in self.index and key in self.headers[self.index[key]][1]

    def array(self,key):
        assert self.has(key),f"Required actual GSQ tensor is missing: {key}"
        shard=self.index[key];offset,header=self.headers[shard];item=header[key]
        lo,hi=item["data_offsets"]
        dtype={"I32":"<i4","I64":"<i8","BF16":"<u2","F16":"<f2","F32":"<f4"}[item["dtype"]]
        value=self.maps[shard][offset+lo:offset+hi].view(dtype).reshape(item["shape"])
        return value,item["dtype"]

    def tensor(self,key,device="cuda",bf16_dtype=None):
        value,dtype=self.array(key)
        if dtype=="BF16":
            assert bf16_dtype in (torch.float16,torch.float32)
            fp32=(value.astype(np.uint32)<<16).view(np.float32)
            result=torch.from_numpy(fp32).to(bf16_dtype)
        else:
            result=torch.from_numpy(value.copy())
        return result.to(device)


class QuantizedCPUEmbedding(nn.Module):
    def __init__(self,reader):
        super().__init__()
        prefix="model.language_model.embed_tokens."
        self.packed,dtype=reader.array(prefix+"weight_packed");assert dtype=="I32"
        self.scale_bits,dtype=reader.array(prefix+"weight_scale");assert dtype=="BF16"
        assert self.packed.shape==(248320,640) and self.scale_bits.shape==(248320,80)
        self.cpu_packed_bytes=self.packed.nbytes+self.scale_bits.nbytes
        self.last_lookup={}

    @torch.no_grad()
    def forward(self,ids):
        began=time.perf_counter()
        assert ids.device.type=="cpu"
        flat=ids.numpy().reshape(-1)
        unique,inverse=np.unique(flat,return_inverse=True)
        words=self.packed[unique].astype(np.uint32,copy=False)
        shifts=np.arange(8,dtype=np.uint32)*4
        q=((words[:,:,None]>>shifts)&15).reshape(len(unique),5120).astype(np.int16)-8
        scales=(self.scale_bits[unique].astype(np.uint32)<<16).view(np.float32)
        values=(q.reshape(len(unique),80,64).astype(np.float32)*scales[:,:,None]).reshape(len(unique),5120)
        decoded=torch.from_numpy(values).to(torch.float16)
        selected=decoded.index_select(0,torch.from_numpy(inverse)).reshape(*ids.shape,5120)
        result=selected.to("cuda",non_blocking=False)
        self.last_lookup=dict(unique_rows=len(unique),requested_rows=len(flat),
            transferred_bytes=selected.numel()*selected.element_size(),seconds=time.perf_counter()-began)
        return result


class GSQClassifier(nn.Module):
    def __init__(self,base,*,pad_multiple=8):
        super().__init__();began=time.perf_counter()
        assert torch.cuda.device_count()==1
        self.pad_multiple=pad_multiple
        self.depths=[8,16,24,32,40,48,56,64]
        config=json.loads((Path(base)/"config.json").read_text())
        quant=config["quantization_config"]
        assert quant["quant_method"]=="compressed-tensors" and quant["format"]=="pack-quantized"
        assert quant["config_groups"]["group_0"]["weights"]["num_bits"]==3
        assert quant["config_groups"]["group_0"]["weights"]["group_size"]==128
        cfg=Qwen3_5TextConfig(**config["text_config"])
        assert cfg.num_hidden_layers==64 and cfg.hidden_size==5120
        cfg._attn_implementation="sdpa";cfg.use_cache=False
        self.cfg=cfg
        delta=triangular_chunk_gated_delta_rule
        qm.FusedRMSNormGated=None
        with torch.device("meta"):self.model=qm.Qwen3_5TextModel(cfg)
        self.model.norm=nn.Identity()
        self.reader=TensorReader(base)
        prefix="model.language_model."
        packed_count=dense_count=packed_gpu_bytes=0
        for name,module in list(self.model.named_modules()):
            if not isinstance(module,nn.Linear):continue
            assert name.startswith("layers.") and module.bias is None
            layer=int(name.split(".")[1]);rank=16 if layer>=56 else 0
            key=prefix+name+"."
            if self.reader.has(key+"weight_packed"):
                shape,_=self.reader.array(key+"weight_shape")
                assert tuple(shape)==(module.out_features,module.in_features)
                packed=self.reader.tensor(key+"weight_packed")
                scales=self.reader.tensor(key+"weight_scale",bf16_dtype=torch.float32)
                replacement=GSQLinear(packed,scales,module.in_features,module.out_features,rank)
                packed_count+=1;packed_gpu_bytes+=packed.numel()*packed.element_size()+scales.numel()*scales.element_size()
            else:
                assert ".linear_attn.in_proj_a" in name or ".linear_attn.in_proj_b" in name,name
                replacement=DenseFrozenLinear(self.reader.tensor(key+"weight",bf16_dtype=torch.float16),module.in_features,module.out_features,rank)
                dense_count+=1
            parent,_,attribute=name.rpartition(".");setattr(self.model.get_submodule(parent),attribute,replacement)
        self.model.embed_tokens=QuantizedCPUEmbedding(self.reader)
        self.model.rotary_emb=qm.Qwen3_5TextRotaryEmbedding(cfg,device="cuda")
        for name,parameter in list(self.model.named_parameters()):
            if ".lora_A" in name or ".lora_B" in name:continue
            value=self.reader.tensor(prefix+name,bf16_dtype=torch.float16)
            set_module_tensor_to_device(self.model,name,"cuda",value=value,dtype=value.dtype)
        for name,parameter in self.model.named_parameters():parameter.requires_grad_(".lora_A" in name or ".lora_B" in name)
        assert not any(value.is_meta or value.device.type!="cuda" for value in self.model.parameters())
        assert not any(value.is_meta for value in self.model.buffers())
        for layer in self.model.layers:
            if hasattr(layer,"linear_attn"):
                layer.linear_attn.chunk_gated_delta_rule=delta
                layer.linear_attn.causal_conv1d_fn=None
        assert all(not p.requires_grad for layer in self.model.layers[:56] for p in layer.parameters())
        self.norms=nn.ModuleList([nn.LayerNorm(5120) for _ in self.depths]).to("cuda")
        self.plain=nn.Linear(40960,18).to("cuda");self.centered=nn.Linear(40960,18).to("cuda")
        self.tokenizer=AutoTokenizer.from_pretrained(base,local_files_only=True)
        self.tokenizer.pad_token_id=248044;self.tokenizer.padding_side="right"
        self.load_report=dict(revision=REVISION,seconds=time.perf_counter()-began,packed_linears=packed_count,
            ignored_original_BF16_linears=dense_count,packed_gpu_bytes=packed_gpu_bytes,
            CPU_packed_embedding_bytes=self.model.embed_tokens.cpu_packed_bytes,
            trainable_parameters=sum(p.numel() for p in self.parameters() if p.requires_grad),
            delta_backend=delta.__module__,causal_convolution="native PyTorch",pad_multiple=pad_multiple,
            all_decoder_layers=64,LoRA_target_layers=list(range(56,64)),
            dtype="FP16 compute/FP32 GSQ scales+LoRA+norms+heads; BF16 decoded on CPU",
            stale_unused_MTP_index_entries=len(self.reader.stale_mtp_keys))

    def forward(self,token_rows):
        assert all(ids and ids[-1]==248044 for ids in token_rows)
        batch=self.tokenizer.pad({"input_ids":token_rows},padding=True,pad_to_multiple_of=self.pad_multiple,return_tensors="pt")
        assert batch.attention_mask.sum(1).tolist()==[len(ids) for ids in token_rows]
        assert batch.input_ids.shape[1]<=self.cfg.max_position_embeddings
        raw=[]
        with torch.no_grad():
            hidden=self.model.embed_tokens(batch.input_ids)
            attention=batch.attention_mask.to("cuda")
            pos=torch.arange(hidden.shape[1],device="cuda")[None].expand(hidden.shape[0],-1)
            kwargs=dict(config=self.cfg,inputs_embeds=hidden,attention_mask=attention,past_key_values=None,position_ids=pos)
            masks={"full_attention":qm.create_causal_mask(**kwargs),"linear_attention":qm.create_recurrent_attention_mask(**kwargs)}
            rope=self.model.rotary_emb(hidden,pos[None].expand(3,-1,-1))
            mask=attention.unsqueeze(-1).float();denominator=mask.sum(1)
            for index in range(56):
                with torch.autocast("cuda",dtype=torch.float16):
                    hidden=self.model.layers[index](hidden,position_embeddings=rope,
                        attention_mask=masks[self.cfg.layer_types[index]],position_ids=pos,past_key_values=None,use_cache=False)
                if index+1 in self.depths:raw.append((hidden.float()*mask).sum(1)/denominator)
        assert len(raw)==7 and not hidden.requires_grad
        for index in range(56,64):
            layer=self.model.layers[index]
            def apply(value,block=layer,rotary=rope,position=pos,attention_mask=masks[self.cfg.layer_types[index]]):
                with torch.autocast("cuda",dtype=torch.float16):
                    return block(value,position_embeddings=rotary,attention_mask=attention_mask,
                                 position_ids=position,past_key_values=None,use_cache=False)
            hidden=apply(hidden)
        raw.append((hidden.float()*mask).sum(1)/denominator)
        features=torch.cat([norm(value) for norm,value in zip(self.norms,raw)],-1)
        assert features.shape==(len(token_rows),40960) and torch.isfinite(features).all()
        return features


# ===== CELL 16 (code) =====
%%writefile gsq_infer_layers.py
import math
import torch
import triton
import triton.language as tl
from torch import nn
from torch.nn import functional as F


@triton.jit
def unpack3_kernel(P,S,W,N:tl.constexpr,K:tl.constexpr,PACKED_COLS:tl.constexpr,GROUPS:tl.constexpr,BLOCK:tl.constexpr):
    element=tl.program_id(0)*BLOCK+tl.arange(0,BLOCK)
    valid=element<N*K
    row=element//K;col=element%K
    bit=col*3;word=bit//32;shift=bit%32
    low=tl.load(P+row*PACKED_COLS+word,mask=valid,other=0).to(tl.uint32)
    crosses=shift>29
    high=tl.load(P+row*PACKED_COLS+word+1,mask=valid&crosses,other=0).to(tl.uint32)
    unsigned=((low>>shift)|(high<<((32-shift)&31)))&7
    signed=unsigned.to(tl.int32)-4
    scale=tl.load(S+row*GROUPS+col//128,mask=valid,other=0).to(tl.float32)
    tl.store(W+element,signed.to(tl.float32)*scale,mask=valid)


def dequantize(packed,scales):
    n,groups=scales.shape;k=groups*128
    output=torch.empty((n,k),device=packed.device,dtype=torch.float16)
    unpack3_kernel[(triton.cdiv(n*k,512),)](packed,scales,output,n,k,packed.shape[1],groups,512)
    return output


class GSQLinear(nn.Module):
    def __init__(self,packed,scales,in_features,out_features,rank):
        super().__init__()
        assert packed.dtype==torch.int32 and scales.dtype==torch.float32
        assert tuple(packed.shape)==(out_features,in_features*3//32)
        assert tuple(scales.shape)==(out_features,in_features//128)
        self.register_buffer("packed",packed,persistent=False)
        self.register_buffer("scales",scales,persistent=False)
        self.in_features,self.out_features=in_features,out_features
        self.bias=None
        initialize_lora(self,rank)
    def forward(self,value):
        base=F.linear(value,dequantize(self.packed,self.scales))
        return add_lora(self,value,base)


class DenseFrozenLinear(nn.Module):
    def __init__(self,weight,in_features,out_features,rank):
        super().__init__()
        assert tuple(weight.shape)==(out_features,in_features)
        self.register_buffer("base_weight",weight,persistent=False)
        self.in_features,self.out_features=in_features,out_features
        self.bias=None
        initialize_lora(self,rank)
    def forward(self,value):
        return add_lora(self,value,F.linear(value,self.base_weight))


def initialize_lora(module,rank):
    module.scale=2.
    module.dropout=nn.Identity()
    if rank:
        module.lora_A=nn.Parameter(torch.empty(rank,module.in_features,device="cuda",dtype=torch.float32))
        module.lora_B=nn.Parameter(torch.zeros(module.out_features,rank,device="cuda",dtype=torch.float32))
        nn.init.kaiming_uniform_(module.lora_A,a=math.sqrt(5))
    else:
        module.register_parameter("lora_A",None);module.register_parameter("lora_B",None)


def add_lora(module,value,base):
    if module.lora_A is None:return base
    with torch.autocast("cuda",dtype=torch.float16):
        extra=F.linear(F.linear(module.dropout(value),module.lora_A),module.lora_B)
    return base+module.scale*extra.to(base.dtype)


# ===== CELL 17 (code) =====
%%writefile delta_turing.py
import torch
from torch.nn import functional as F
from transformers.models.qwen3_5.modeling_qwen3_5 import l2norm

def triangular_chunk_gated_delta_rule(
    query,
    key,
    value,
    g,
    beta,
    chunk_size=64,
    initial_state=None,
    output_final_state=False,
    use_qk_l2norm_in_kernel=False,
    **kwargs,
):
    initial_dtype = query.dtype
    if use_qk_l2norm_in_kernel:
        query = l2norm(query, dim=-1, eps=1e-6)
        key = l2norm(key, dim=-1, eps=1e-6)
    query, key, value, beta, g = [
        x.transpose(1, 2).contiguous().to(torch.float32) for x in (query, key, value, beta, g)
    ]

    batch_size, num_heads, sequence_length, k_head_dim = key.shape
    v_head_dim = value.shape[-1]
    pad_size = (chunk_size - sequence_length % chunk_size) % chunk_size
    query = F.pad(query, (0, 0, 0, pad_size))
    key = F.pad(key, (0, 0, 0, pad_size))
    value = F.pad(value, (0, 0, 0, pad_size))
    beta = F.pad(beta, (0, pad_size))
    g = F.pad(g, (0, pad_size))
    total_sequence_length = sequence_length + pad_size
    scale = 1 / (query.shape[-1] ** 0.5)
    query = query * scale

    v_beta = value * beta.unsqueeze(-1)
    k_beta = key * beta.unsqueeze(-1)
    query, key, value, k_beta, v_beta = [
        x.reshape(x.shape[0], x.shape[1], -1, chunk_size, x.shape[-1]) for x in (query, key, value, k_beta, v_beta)
    ]
    g = g.reshape(g.shape[0], g.shape[1], -1, chunk_size)
    mask = torch.triu(torch.ones(chunk_size, chunk_size, dtype=torch.bool, device=query.device), diagonal=0)

    g = g.cumsum(dim=-1)
    decay_mask = ((g.unsqueeze(-1) - g.unsqueeze(-2)).tril().exp().float()).tril()
    attn = -((k_beta @ key.transpose(-1, -2)) * decay_mask).masked_fill(mask, 0)
    with torch.autocast(device_type=query.device.type, enabled=False):
        identity = torch.eye(chunk_size, dtype=torch.float32, device=attn.device)
        coefficient = identity - attn.float()
        identity = identity.expand_as(coefficient)
        attn = torch.linalg.solve_triangular(coefficient, identity,
                                             upper=False, unitriangular=True)
    value = attn @ v_beta
    k_cumdecay = attn @ (k_beta * g.exp().unsqueeze(-1))
    last_recurrent_state = (
        torch.zeros(batch_size, num_heads, k_head_dim, v_head_dim, dtype=value.dtype, device=value.device)
        if initial_state is None
        else initial_state.to(value)
    )
    core_attn_out = torch.zeros_like(value)
    mask = torch.triu(torch.ones(chunk_size, chunk_size, dtype=torch.bool, device=query.device), diagonal=1)

    for i in range(0, total_sequence_length // chunk_size):
        q_i, k_i, v_i = query[:, :, i], key[:, :, i], value[:, :, i]
        attn = q_i @ k_i.transpose(-1, -2) * decay_mask[:, :, i]
        v_prime = (k_cumdecay[:, :, i]) @ last_recurrent_state
        v_new = v_i - v_prime
        attn_inter = (q_i * g[:, :, i, :, None].exp()) @ last_recurrent_state
        core_attn_out[:, :, i] = attn_inter + attn @ v_new
        last_recurrent_state = (
            last_recurrent_state * g[:, :, i, -1, None, None].exp()
            + (k_i * (g[:, :, i, -1, None] - g[:, :, i]).exp()[..., None]).transpose(-1, -2) @ v_new
        )

    if not output_final_state:
        last_recurrent_state = None
    core_attn_out = core_attn_out.reshape(core_attn_out.shape[0], core_attn_out.shape[1], -1, core_attn_out.shape[-1])
    core_attn_out = core_attn_out[:, :, :sequence_length]
    core_attn_out = core_attn_out.transpose(1, 2).contiguous().to(initial_dtype)
    return core_attn_out, last_recurrent_state


# ===== CELL 18 (code) =====
%%writefile adapter.py
import json
from pathlib import Path

import torch
from safetensors import safe_open

REVISION = "b5ce0b76f60020a875dee4f6ec9d934cca4121e4"


def load_final(model, final_file, metadata_file, complete_file):
    final_file, metadata_file, complete_file = map(Path, (final_file, metadata_file, complete_file))
    for path in (final_file, metadata_file, complete_file):
        if not path.is_file():
            raise FileNotFoundError(f"Required final training artifact missing: {path}")
    metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
    complete = json.loads(complete_file.read_text(encoding="utf-8"))
    assert complete["status"] == "TRAINED_FULLTEXT_GSQ3_PUBLIC119899_OFFICIAL2_EPOCHS"
    assert complete["rows_seen"] == {"external": 119899, "official": 5398}
    assert complete["final_artifact"]["path"] == final_file.name == "final.safetensors"
    assert complete["contract_hash"] == metadata["checkpoint_contract_hash"]
    assert metadata["source_revision"] == REVISION
    assert metadata["rank"] == 16 and metadata["alpha"] == 32
    assert metadata["depths"] == [8, 16, 24, 32, 40, 48, 56, 64]
    assert metadata["lora_target_layer_indices"] == list(range(56, 64))
    assert metadata["executed_decoder_layers"] == 64 and metadata["text_truncation"] is False
    assert len(metadata["labels"]) == 18
    assert final_file.stat().st_size == complete["final_artifact"]["bytes"]
    expected = {name: param for name, param in model.named_parameters() if param.requires_grad}
    export_keys = {"backbone." + name.removeprefix("model.") if name.startswith("model.") else name: name
                   for name in expected}
    with safe_open(str(final_file), framework="pt", device="cpu") as weights:
        assert set(weights.keys()) == set(export_keys), "Final adapter tensor names differ from model trainable parameters"
        with torch.no_grad():
            for key, name in export_keys.items():
                source = weights.get_tensor(key)
                target = expected[name]
                assert source.dtype == target.dtype and source.shape == target.shape and torch.isfinite(source).all(), key
                target.copy_(source.to(target.device))
    model.eval()
    return metadata


# ===== CELL 19 (code) =====
%%writefile gsq_infer.py
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def read_rows(path, text_column):
    frame = pd.read_parquet(path).reset_index(drop=True)
    assert text_column in frame and frame[text_column].notna().all()
    texts = frame[text_column].astype(str).tolist()
    assert all(texts)
    return frame, texts


def worker(args):
    assert os.environ.get("CUDA_VISIBLE_DEVICES") in ("0", "1")
    import torch
    from adapter import load_final
    from gsq_infer_model import GSQClassifier

    assert torch.cuda.device_count() == 1, "GSQ worker must see one isolated GPU"
    assert torch.cuda.get_device_capability(0) >= (7, 5), "GSQ T4 path requires SM 7.5 or newer"
    torch.set_grad_enabled(False)
    frame, texts = read_rows(args.input, args.text_column)
    indices = np.arange(len(texts), dtype=np.int64)[args.worker_id::2]
    assert len(indices)
    model = GSQClassifier(args.base)
    metadata = load_final(model, args.final, args.metadata, args.complete)
    tokenizer = model.tokenizer
    features = np.empty((len(indices), 40960), dtype=np.float32)
    plain = np.empty((len(indices), 18), dtype=np.float32)
    for begin in range(0, len(indices), args.batch_size):
        batch_ids = indices[begin:begin + args.batch_size]
        token_rows = tokenizer([texts[int(i)] for i in batch_ids], add_special_tokens=False,
                               truncation=False)["input_ids"]
        token_rows = [ids + [248044] for ids in token_rows]
        assert all(len(ids) <= model.cfg.max_position_embeddings for ids in token_rows), "Full text exceeds model context"
        with torch.inference_mode():
            value = model(token_rows)
            score = model.plain(value)
        stop = begin + len(batch_ids)
        features[begin:stop] = value.float().cpu().numpy()
        plain[begin:stop] = score.float().cpu().numpy()
        del value, score
    args.output.parent.mkdir(parents=True, exist_ok=True)
    np.savez(args.output, row_index=indices, features=features, plain_logits=plain)
    print(json.dumps(dict(worker=args.worker_id, rows=len(indices), labels=metadata["labels"],
                          load_report=model.load_report)), flush=True)


def group_codes(args, frame):
    assert (args.groups is None) != (args.prompt_column is None), "Provide exactly one group source"
    if args.groups is not None:
        codes = np.load(args.groups, allow_pickle=False)
        assert codes.ndim == 1 and len(codes) == len(frame) and np.issubdtype(codes.dtype, np.integer)
        assert np.all(codes >= 0), "Explicit group codes must be nonnegative"
        return codes
    assert args.prompt_column in frame, "Requested prompt column is missing"
    assert frame[args.prompt_column].notna().all(), "Missing prompt group is ambiguous"
    return pd.factorize(frame[args.prompt_column], sort=False)[0]


def combine(args, outputs):
    from safetensors import safe_open

    frame, _ = read_rows(args.input, args.text_column)
    n = len(frame)
    features = np.empty((n, 40960), dtype=np.float32)
    plain = np.empty((n, 18), dtype=np.float32)
    seen = np.zeros(n, dtype=bool)
    for path in outputs:
        with np.load(path, allow_pickle=False) as item:
            ids = item["row_index"]
            assert ids.ndim == 1 and np.issubdtype(ids.dtype, np.integer)
            assert len(np.unique(ids)) == len(ids)
            assert np.all((0 <= ids) & (ids < n)) and not np.any(seen[ids])
            assert item["features"].shape == (len(ids), 40960)
            assert item["plain_logits"].shape == (len(ids), 18)
            features[ids] = item["features"]
            plain[ids] = item["plain_logits"]
            seen[ids] = True
    assert seen.all() and np.isfinite(features).all() and np.isfinite(plain).all()
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
    with safe_open(str(args.final), framework="pt", device="cpu") as weights:
        kernel = weights.get_tensor("centered.weight").numpy().astype(np.float32)
        bias = weights.get_tensor("centered.bias").numpy().astype(np.float32)
    assert kernel.shape == (18, 40960) and bias.shape == (18,)
    groups = group_codes(args, frame)
    centered = plain.copy()
    valid_centered = np.zeros(n, dtype=bool)
    for group in np.unique(groups):
        ids = np.flatnonzero(groups == group)
        if len(ids) == 1:
            continue
        centered[ids] = (features[ids] - features[ids].mean(0, keepdims=True)) @ kernel.T + bias
        valid_centered[ids] = True
    assert np.isfinite(centered).all() and len(groups) == n
    args.output.parent.mkdir(parents=True, exist_ok=True)
    np.savez(args.output, row_index=np.arange(n, dtype=np.int64), features=features,
             plain_logits=plain, centered_logits=centered, valid_centered=valid_centered,
             group_code=groups, labels=np.asarray(metadata["labels"]))


def parent(args):
    _, texts = read_rows(args.input, args.text_column)
    worker_count = min(2, len(texts))
    outputs = [args.work_dir / f"gsq-worker-{i}.npz" for i in range(worker_count)]
    args.work_dir.mkdir(parents=True, exist_ok=True)
    children = []
    for device in range(worker_count):
        command = [sys.executable, str(Path(__file__).resolve()), "--worker-id", str(device),
                   "--base", str(args.base), "--final", str(args.final), "--metadata", str(args.metadata),
                   "--complete", str(args.complete), "--input", str(args.input), "--output", str(outputs[device]),
                   "--text-column", args.text_column,
                   "--batch-size", str(args.batch_size)]
        env = os.environ.copy()
        env.update(CUDA_VISIBLE_DEVICES=str(device), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                   TOKENIZERS_PARALLELISM="false")
        children.append(subprocess.Popen(command, env=env))
    codes = [child.wait() for child in children]
    if any(code != 0 for code in codes):
        raise RuntimeError(f"GSQ workers failed: exit codes {codes}; outputs were not combined")
    combine(args, outputs)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "final", "metadata", "complete", "input", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--work-dir", type=Path)
    p.add_argument("--text-column", default="text")
    p.add_argument("--prompt-column")
    p.add_argument("--groups", type=Path)
    p.add_argument("--batch-size", type=int, default=1)
    p.add_argument("--worker-id", type=int, choices=(0, 1))
    args = p.parse_args()
    assert args.batch_size >= 1
    if args.worker_id is None:
        assert args.work_dir is not None and os.environ.get("CUDA_VISIBLE_DEVICES") in (None, "", "0,1")
        assert (args.groups is None) != (args.prompt_column is None), "Provide --groups or --prompt-column"
        parent(args)
    else:
        worker(args)


if __name__ == "__main__":
    main()


# ===== CELL 20 (code) =====
%%writefile gsq_stage.py
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd

BASE_FILES = {'config.json': 5038, 'merges.txt': 3353259, 'model.safetensors.index.json': 198539, 'tokenizer.json': 12809320,
              'tokenizer_config.json': 17928, 'vocab.json': 6722759, 'model-00001-of-00003.safetensors': 2272369784,
              'model-00002-of-00003.safetensors': 4777704120, 'model-00003-of-00003.safetensors': 4777704376}


@contextmanager
def staged_tree(source, files, label, temp_root='/tmp'):
    source, temp_root = Path(source), Path(temp_root)
    assert source.is_dir()
    for name, size in files.items():
        item = source / name
        assert item.is_file() and item.stat().st_size == size, (label, name, size)
    total = sum(files.values())
    free = shutil.disk_usage(temp_root).free
    assert free > total + 2 * 2 ** 30, ('not enough local disk to stage', label, total, free)
    destination = Path(tempfile.mkdtemp(prefix='ntl-stage-' + label + '-', dir=temp_root))
    start = time.monotonic()
    try:
        for name, size in files.items():
            with (source / name).open('rb') as reader, (destination / name).open('wb') as writer:
                while block := reader.read(16 * 1024 * 1024):
                    writer.write(block)
            assert (destination / name).stat().st_size == size
        print(json.dumps({'stage': label, 'staged_bytes': total, 'seconds': round(time.monotonic() - start)}), flush=True)
        yield destination
    finally:
        shutil.rmtree(destination, ignore_errors=True)


def run(assets, ids, texts, groups, work, labels, log=print, timeout=None):
    assets, work = Path(assets), Path(work)
    inference = assets / 'gsq120k-trained' / 'gsq120k-inference' / 'gsq'
    final, metadata, complete = inference / 'final.safetensors', inference / 'final.json', inference / 'COMPLETE.json'
    for path in (final, metadata, complete):
        assert path.is_file(), path
    wheels = sorted((assets / 'name-that-llm-artifacts' / 'qwen38-offline-linux').glob('*.whl'))
    assert len(wheels) >= 6, wheels
    work.mkdir(parents=True, exist_ok=True)
    target = work / 'python'
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-index', '--no-deps', '--disable-pip-version-check', '--target', str(target)] + [str(w) for w in wheels],
                   check=True, capture_output=True)
    query = work / 'query.parquet'
    pd.DataFrame({'id': list(ids), 'text': list(texts)}).to_parquet(query, index=False)
    group_file = work / 'groups.npy'
    np.save(group_file, np.asarray(groups, dtype=np.int64), allow_pickle=False)
    output = work / 'gsq.npz'
    if output.exists():
        output.unlink()
    started = time.monotonic()
    with staged_tree(assets / 'gsq3-base' / 'qwen38-27b-gsq3', BASE_FILES, 'gsq3-base') as base:
        env = dict(os.environ, PYTHONPATH=str(target), CUDA_VISIBLE_DEVICES='', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
        command = [sys.executable, '-u', str(Path(__file__).resolve().parent / 'gsq_infer.py'), '--base', str(base), '--final', str(final), '--metadata', str(metadata),
                   '--complete', str(complete), '--input', str(query), '--groups', str(group_file), '--output', str(output), '--work-dir', str(work / 'workers'), '--batch-size', '1']
        process = subprocess.Popen(command, env=env, start_new_session=True)
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            raise TimeoutError(f'GSQ stage exceeded {timeout:.0f} s')
        if code != 0:
            raise RuntimeError(f'GSQ stage exited with code {code}')
    with np.load(output, allow_pickle=False) as z:
        saved = [str(x) for x in z['labels'].tolist()]
        assert sorted(saved) == sorted(labels) and len(saved) == 18
        logits = z['plain_logits'][:, [saved.index(l) for l in labels]].astype(np.float64)
        assert len(logits) == len(ids) and np.isfinite(logits).all()
    logits -= logits.max(1, keepdims=True)
    probs = np.exp(logits)
    probs /= probs.sum(1, keepdims=True)
    log(f'GSQ 27B scored {len(ids)} rows in {time.monotonic() - started:.0f} s')
    return probs


# ===== CELL 21 (code) =====
%%writefile qwen_groups.py
import argparse
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import AutoModel, AutoTokenizer


def stage(base, assets, work):
    base, assets, staged = Path(base), Path(assets), Path(work) / 'qgroup-base'
    staged.mkdir(parents=True, exist_ok=True)
    index = json.loads((assets / 'base' / 'model.safetensors.index.json').read_text())
    for name in ('config.json', 'model.safetensors.index.json', 'tokenizer.json', 'tokenizer_config.json', 'merges.txt', 'vocab.json'):
        target = staged / name
        if not target.exists():
            shutil.copyfile(assets / 'base' / name, target)
    for name in sorted(set(index['weight_map'].values())):
        source, target = base / name, staged / name
        assert source.is_file(), str(source)
        if not target.exists():
            try:
                os.symlink(source, target)
            except OSError:
                shutil.copyfile(source, target)
    return staged


def main():
    p = argparse.ArgumentParser()
    for key in ('base', 'assets', 'query', 'out', 'work'):
        p.add_argument('--' + key, required=True)
    p.add_argument('--max_len', type=int, default=512)
    p.add_argument('--tok_budget', type=int, default=8192)
    p.add_argument('--mem_frac', type=float, default=0.88)
    a = p.parse_args()
    started = time.time()
    frame = pd.read_csv(a.query, dtype={'id': str})
    texts = frame.text.fillna('').astype(str).tolist()
    staged = stage(a.base, a.assets, a.work)
    tok = AutoTokenizer.from_pretrained(staged, local_files_only=True)
    auto, plain = tok('hello')['input_ids'], tok('hello', add_special_tokens=False)['input_ids']
    eos = auto[-1] if (len(auto) > len(plain) and auto[-1] != plain[-1]) else (tok.eos_token_id if tok.eos_token_id is not None else 151643)
    pad = tok.pad_token_id if tok.pad_token_id is not None else eos
    gpus = torch.cuda.device_count()
    assert gpus >= 1
    max_memory = {i: f'{int(torch.cuda.get_device_properties(i).total_memory * a.mem_frac / 2 ** 30)}GiB' for i in range(gpus)}
    model = AutoModel.from_pretrained(staged, local_files_only=True, dtype=torch.float16, device_map='auto', max_memory=max_memory).eval()
    first = next(model.parameters()).device
    ids = []
    for t in texts:
        x = tok(t, truncation=True, max_length=a.max_len - 1)['input_ids']
        ids.append(x if x[-1] == eos else x + [eos])
    order = np.argsort([len(x) for x in ids], kind='stable')
    emb = np.zeros((len(texts), model.config.get_text_config().hidden_size), np.float16)
    budget, done, ooms = a.tok_budget, 0, 0
    with torch.inference_mode():
        while done < len(order):
            end = done + 1
            while end < len(order) and (end - done + 1) * len(ids[order[end]]) <= budget:
                end += 1
            idx = order[done:end]
            try:
                width = max(len(ids[i]) for i in idx)
                inp = torch.full((len(idx), width), pad)
                att = torch.zeros((len(idx), width), dtype=torch.long)
                for r, i in enumerate(idx):
                    inp[r, :len(ids[i])] = torch.tensor(ids[i])
                    att[r, :len(ids[i])] = 1
                hidden = model(input_ids=inp.to(first), attention_mask=att.to(first), use_cache=False).last_hidden_state
                vec = hidden[torch.arange(len(idx), device=hidden.device), (att.sum(1) - 1).to(hidden.device)].float()
                emb[idx] = torch.nn.functional.normalize(vec, dim=-1).cpu().numpy().astype(np.float16)
                done = end
            except torch.cuda.OutOfMemoryError:
                torch.cuda.empty_cache()
                ooms += 1
                budget = max(len(ids[order[done]]), budget // 2)
                print(f'qwen_groups: OOM, token budget -> {budget}', flush=True)
    assert np.isfinite(emb).all()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    np.save(a.out, emb)
    print(f'qwen_groups: {len(texts)} rows, dim {emb.shape[1]}, {ooms} OOM retries, {time.time() - started:.0f} s', flush=True)


if __name__ == '__main__':
    main()


# ===== CELL 22 (code) =====
%%writefile infer.py
import os, sys, time, gc, argparse, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, scipy.sparse as sp, torch
from pipe import pipelined, spans_devices

LABELS = ['claude-fable-5','claude-opus-4-6','claude-opus-4-8','claude-opus-5','claude-sonnet-5',
 'gemini-3.1-pro-preview','gemini-3.6-flash','gemini-3.7-flash','gemini-3.8-flash','glm-5.3','glm-5.3-flash',
 'gpt-5.5','gpt-5.6-luna','gpt-5.6-sol','gpt-5.6-terra','gpt-6-astra','kimi-k3','qwen3.8-max']
L2I = {l: i for i, l in enumerate(LABELS)}

p = argparse.ArgumentParser()
p.add_argument('--data', required=True)
p.add_argument('--models', required=True)
p.add_argument('--out', default='submission.parquet')
p.add_argument('--save_final_logits', default='')
p.add_argument('--comp_path', default='')
p.add_argument('--comp_w', type=float, default=0.0)
p.add_argument('--tfidf_w', type=float, default=1.0)
p.add_argument('--distort_w', type=float, default=0.0)
p.add_argument('--adapt_thr', type=float, default=0.15)
p.add_argument('--adapt_w', type=float, default=0.0)
p.add_argument('--extra', default='')
p.add_argument('--extra_w', type=float, default=0.5)
p.add_argument('--svc_w', type=float, default=0.0)
p.add_argument('--pool', default='')
p.add_argument('--sk_div', type=int, default=1)
p.add_argument('--sinkhorn', type=float, default=0.0)
p.add_argument('--sinkhorn_target_mix', type=float, default=0.35)
p.add_argument('--atlas_dir', default='')
p.add_argument('--atlas_base', default='')
p.add_argument('--atlas_mode', default='off', choices=['off', 'head', 'lite', 'mix'])
p.add_argument('--atlas_member_w', type=float, default=0.0)
p.add_argument('--atlas_k', type=int, default=6)
p.add_argument('--atlas_w', type=float, default=0.0)
p.add_argument('--atlas_margin', type=float, default=0.0)
p.add_argument('--atlas_bs', type=int, default=4)
p.add_argument('--atlas_chunk', type=int, default=3)
p.add_argument('--atlas_workers', type=int, default=2)
p.add_argument('--atlas_deadline', type=float, default=0.0)
p.add_argument('--save_lp', default='')
p.add_argument('--native_dir', default='')
p.add_argument('--native_base', default='')
p.add_argument('--native_share', type=float, default=0.0)
p.add_argument('--native_cent', type=int, default=1)
p.add_argument('--native_deadline', type=float, default=0.0)
p.add_argument('--optional_deadline', type=float, default=0.0)
p.add_argument('--native_work', default='/kaggle/temp/native')
p.add_argument('--native_min_agree', type=float, default=0.35)
p.add_argument('--prefit_core', default='')
p.add_argument('--gsq_dir', default='')
p.add_argument('--gsq_share', type=float, default=0.0)
p.add_argument('--gsq_deadline', type=float, default=0.0)
p.add_argument('--gsq_timeout', type=float, default=0.0)
p.add_argument('--gsq_work', default='/kaggle/temp/gsq')
p.add_argument('--gsq_min_agree', type=float, default=0.30)
p.add_argument('--group_embed_base', default='')
p.add_argument('--group_embed_assets', default='')
p.add_argument('--group_work', default='/kaggle/temp/qgroups')
p.add_argument('--group_sim', type=float, default=0.70)
a = p.parse_args()
torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = False
T0 = time.time()
def log(*x): print(f'[{time.time()-T0:7.0f}s]', *x, flush=True)

train = pd.read_csv(os.path.join(a.data, 'train.csv'))
test = pd.read_csv(os.path.join(a.data, 'test.csv'))
train['text'] = train.text.fillna(''); test['text'] = test.text.fillna('')
y = train.model.map(L2I).values; Gtr = train.prompt_id.values
log('train', len(train), 'test', len(test))

def capped_agglo(S, cap=18, thr=0.02):
    n = len(S); A = S.astype(np.float32).copy(); np.fill_diagonal(A, -np.inf)
    size = np.ones(n, np.int32); alive = np.ones(n, bool); lab = np.arange(n)
    while True:
        ok = (size[:, None] + size[None, :] <= cap) & alive[:, None] & alive[None, :]
        M = np.where(ok, A, -np.inf); k = int(np.argmax(M)); i, j = divmod(k, n)
        if not np.isfinite(M[i, j]) or M[i, j] < thr: break
        new = (size[i] * A[i] + size[j] * A[j]) / (size[i] + size[j])
        A[i] = new; A[:, i] = new; A[i, i] = -np.inf; A[j] = -np.inf; A[:, j] = -np.inf
        size[i] += size[j]; alive[j] = False; lab[lab == j] = i
    return lab

from sklearn.feature_extraction.text import TfidfVectorizer
try:
    v = TfidfVectorizer(sublinear_tf=True, stop_words='english', min_df=2, max_df=0.05)
    Xc = v.fit_transform(test.text.values)
    Gte = capped_agglo((Xc @ Xc.T).toarray(), 18, a.adapt_thr)
except ValueError as e:
    log('clustering fallback:', e)
    Gte = np.arange(len(test))
log('test clusters', len(np.unique(Gte)), 'sizes', np.bincount(np.bincount(Gte)[np.bincount(Gte) > 0]).tolist())

if a.group_embed_base:
    try:
        import subprocess
        os.makedirs(a.group_work, exist_ok=True)
        emb_path = os.path.join(a.group_work, 'group_emb.npy')
        if os.path.exists(emb_path):
            os.remove(emb_path)
        gcmd = [sys.executable, '-u', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qwen_groups.py'), '--base', a.group_embed_base, '--assets', a.group_embed_assets,
                '--query', os.path.join(a.data, 'test.csv'), '--out', emb_path, '--work', a.group_work]
        gcode = subprocess.run(gcmd, env=dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')).returncode
        E_q = np.load(emb_path).astype(np.float32)
        assert gcode == 0 and E_q.shape[0] == len(test) and np.isfinite(E_q).all()
        G_q = capped_agglo(E_q @ E_q.T, 18, a.group_sim)
        _sz_old, _sz_new = np.bincount(Gte)[Gte], np.bincount(G_q)[G_q]
        log('qwen groups', len(np.unique(G_q)), 'clusters (tf-idf', len(np.unique(Gte)), ') rows in groups of 2..18: qwen', round(float(((_sz_new >= 2) & (_sz_new <= 18)).mean()), 3),
            'tf-idf', round(float(((_sz_old >= 2) & (_sz_old <= 18)).mean()), 3))
        assert (np.bincount(G_q).max()) <= 18
        Gte = G_q
        del E_q
    except Exception as _e:
        log('QWEN GROUPS SKIPPED, keeping the TF-IDF groups:', repr(_e))
LP = {}
EXT_T, EXT_Y = np.array([], dtype=object), np.array([], dtype=int)
EXTRA_DF = pd.DataFrame(columns=['text', 'model'])
def _norm_text_key(value):
    import unicodedata
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', str(value or ''))).strip()
if a.extra:
    _E = pd.read_parquet(a.extra) if a.extra.endswith('.parquet') else pd.read_csv(a.extra)
    if not {'text', 'model'}.issubset(_E.columns):
        raise ValueError(f'External file must contain text/model columns: {a.extra}')
    _E = _E[_E.model.isin(LABELS)].copy()
    _E['text'] = _E.text.fillna('').astype(str)
    _official_keys = {_norm_text_key(t) for t in train.text.values}
    _seen = set(_official_keys)
    _keep = []
    for _t in _E.text.values:
        _k = _norm_text_key(_t)
        _ok = bool(_k) and _k not in _seen
        _keep.append(_ok)
        if _ok: _seen.add(_k)
    EXTRA_DF = _E.loc[_keep, ['text', 'model']].reset_index(drop=True)
    EXT_T = EXTRA_DF.text.astype(str).values
    EXT_Y = EXTRA_DF.model.map(L2I).values.astype(int)
    log('matched-clean extra rows after exact de-dup', len(EXT_T))
FIT_T = np.concatenate([train.text.values, EXT_T])
FIT_Y = np.concatenate([y, EXT_Y])
FIT_W = np.concatenate([np.ones(len(train), dtype=np.float32), np.full(len(EXT_T), a.extra_w, dtype=np.float32)])
if a.tfidf_w > 0:
    from sklearn.linear_model import LogisticRegression
    mats_tr, mats_te = [], []
    for kw in [dict(analyzer='char_wb', ngram_range=(2, 5), min_df=3, max_features=60000),
               dict(token_pattern=r"\w+|[^\w\s]", ngram_range=(1, 2), min_df=3, max_features=30000)]:
        vec = TfidfVectorizer(sublinear_tf=True, lowercase=False, **kw).fit(FIT_T)
        mats_tr.append(vec.transform(FIT_T)); mats_te.append(vec.transform(test.text.values))
    LP['tfidf'] = LogisticRegression(C=20, max_iter=3000).fit(sp.hstack(mats_tr).tocsr(), FIT_Y, sample_weight=FIT_W).predict_log_proba(sp.hstack(mats_te).tocsr()) * a.tfidf_w
    gc.collect(); log('tfidf done')
else:
    LP['tfidf'] = np.zeros((len(test), 18), dtype=np.float32)
    log('tfidf skipped (zero ensemble weight)')
if a.svc_w > 0:
    import re as _re
    from scipy.sparse import hstack as _hs
    from sklearn.svm import LinearSVC
    _FW = set("a an the and or but if while although because as so than that which who whom whose this these those it its they them their theirs he him his she her hers we us our ours you your yours i me my mine in on at to from with without for of by over under between through into about is are was were be been being have has had do does did can could will would shall should may might must not no nor all any some each every both either neither other another such only also just very too more most less least here there when where why how what whether then now still yet even much many few little".split())
    _shape = lambda t: _re.sub(r"[^\W\d_]+", lambda m_: "X" if m_[0].isupper() else "x", t)
    _func = lambda t: " ".join(w.lower() if w.lower() in _FW or not w.isalnum() else "CONTENT" for w in _re.findall(r"\w+|[^\w\s]", t))
    _parts = []
    _official = train[['text', 'model']].copy(); _official['text'] = _official.text.fillna('').astype(str)
    _official['_srcw'] = 1.0
    _parts.append(_official)
    _seen = {_norm_text_key(t) for t in _official.text.values}
    if len(EXTRA_DF):
        _e = EXTRA_DF[['text', 'model']].copy(); _e['_srcw'] = float(a.extra_w)
        _keep = []
        for _t in _e.text.values:
            _k = _norm_text_key(_t); _ok = bool(_k) and _k not in _seen
            _keep.append(_ok)
            if _ok: _seen.add(_k)
        _e = _e.loc[_keep].copy(); _parts.append(_e)
    if a.pool and os.path.exists(a.pool):
        _P = pd.read_parquet(a.pool)
        if not {'text', 'model'}.issubset(_P.columns):
            raise ValueError(f'Pool must contain text/model columns: {a.pool}')
        _P = _P[_P.model.isin(LABELS)][['text', 'model']].copy()
        _P['text'] = _P.text.fillna('').astype(str); _P['_srcw'] = 0.35
        _keep = []
        for _t in _P.text.values:
            _k = _norm_text_key(_t); _ok = bool(_k) and _k not in _seen
            _keep.append(_ok)
            if _ok: _seen.add(_k)
        _P = _P.loc[_keep].copy(); _parts.append(_P)
    _fitdf = pd.concat(_parts, ignore_index=True)
    _fit = _fitdf.text.astype(str).tolist(); _fy = _fitdf.model.map(L2I).to_numpy(dtype=int); _sw = _fitdf['_srcw'].to_numpy(dtype=np.float32)
    log(f'svc4 fit rows={len(_fit)} source_weighted; external clean={len(EXTRA_DF)}')
    _A, _B = [], []
    for view, lo, hi, mf, wv in [("char", 3, 5, 250000, 1.0), ("word", 1, 3, 180000, 0.7), ("shape", 2, 6, 60000, 0.5), ("function", 1, 3, 50000, 0.5)]:
        prep = _shape if view == "shape" else _func if view == "function" else (lambda s_: s_)
        an = "char" if view == "shape" else "word" if view == "function" else view
        o = dict(analyzer=an, ngram_range=(lo, hi), lowercase=False, sublinear_tf=True, min_df=2, max_features=mf, dtype=np.float32)
        if an == "word": o["token_pattern"] = r"(?u)\b\w+\b|[^\w\s]"
        _v = TfidfVectorizer(**o); _A.append(_v.fit_transform([prep(t) for t in _fit]) * wv); _B.append(_v.transform([prep(t) for t in test.text.values]) * wv)
    _svc = LinearSVC(C=0.5, random_state=42, max_iter=5000, class_weight='balanced')
    _svc.fit(_hs(_A, format='csr'), _fy, sample_weight=_sw)
    _d = _svc.decision_function(_hs(_B, format='csr'))
    LP['svc4'] = (_d - _d.max(1, keepdims=True) - np.log(np.exp(_d - _d.max(1, keepdims=True)).sum(1, keepdims=True))) * a.svc_w
    del _A, _B, _parts, _fitdf, _svc; gc.collect(); log('svc4 done')
if a.distort_w > 0:
    import re, collections
    wre = re.compile(r"[A-Za-z’']+")
    cnt = collections.Counter(w.lower() for t in FIT_T for w in wre.findall(t))
    keep = {w for w, _ in cnt.most_common(100)}
    dist = lambda arr: [wre.sub(lambda m_: m_.group(0) if m_.group(0).lower() in keep else '*', t) for t in arr]
    Dtr, Dte = dist(FIT_T), dist(test.text.values)
    vs = [TfidfVectorizer(sublinear_tf=True, lowercase=False, analyzer='char', ngram_range=(2, 6), min_df=2),
          TfidfVectorizer(sublinear_tf=True, lowercase=True, token_pattern=r"[^\s]+", ngram_range=(1, 3), min_df=2)]
    Xa = sp.hstack([v_.fit_transform(Dtr) for v_ in vs]).tocsr(); Xb = sp.hstack([v_.transform(Dte) for v_ in vs]).tocsr()
    LP['distort'] = LogisticRegression(C=10, max_iter=3000).fit(Xa, FIT_Y, sample_weight=FIT_W).predict_log_proba(Xb) * a.distort_w
    log('distort done')
if a.prefit_core:
    from ntl660_readout import core_votes
    _pv = core_votes(a.prefit_core, test.text.tolist())
    assert set(_pv) == {'svc4', 'tfidf', 'distort'} and all(v.shape == (len(test), 18) and np.isfinite(v).all() for v in _pv.values())
    LP.update(_pv)
    log('prefit core votes loaded', {k: round(float(abs(v).max()), 2) for k, v in _pv.items()})
from transformers import AutoTokenizer, AutoModel
@torch.no_grad()
def l24_predict(spec, texts, groups=None, train_texts=None):
    from transformers import AutoConfig
    from safetensors.torch import load_file
    from concurrent.futures import ThreadPoolExecutor
    adapters = spec.get('adapters') or [spec['adapter']]
    aw = spec.get('adapter_weights')
    if aw is None or len(aw) != len(adapters): aw = [1.0 / len(adapters)] * len(adapters)
    tok = AutoTokenizer.from_pretrained(spec['path'])
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    cfg = AutoConfig.from_pretrained(spec['path']); tc = cfg.text_config if hasattr(cfg, 'text_config') else cfg
    tc.num_hidden_layers = spec['keep']; tc.use_cache = False
    if getattr(tc, 'layer_types', None) is not None: tc.layer_types = tc.layer_types[:spec['keep']]
    _ms = []
    if spec.get('dp') and torch.cuda.device_count() >= 2:
        try:
            for _d in range(2):
                _ms.append(AutoModel.from_pretrained(spec['path'], config=cfg, dtype=torch.float16, device_map={'': _d}).eval())
                for _n in ('vision_tower', 'multi_modal_projector'):
                    if getattr(_ms[-1], _n, None) is not None: setattr(_ms[-1], _n, None)
                gc.collect(); torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats(_d)
                _ms[-1](input_ids=torch.full((spec.get('bs', 16), spec.get('max_len', 384)), tok.pad_token_id, device=f'cuda:{_d}'), output_hidden_states=True, use_cache=False)
                assert torch.cuda.max_memory_allocated(_d) < torch.cuda.get_device_properties(_d).total_memory - (1 << 30), 'under 1 GiB to spare'
        except Exception as _e:
            log(f'  l24 {spec["name"]}: one split copy instead of one per GPU ({_e!r:.80})'); _ms = []
        gc.collect(); torch.cuda.empty_cache()
    if not _ms: _ms = [AutoModel.from_pretrained(spec['path'], config=cfg, dtype=torch.float16, device_map='auto').eval()]
    m = _ms[0]
    if spec.get('no_final_norm'):
        for _m in _ms: _m.norm = torch.nn.Identity()
    mods = dict(m.named_modules()); first = next(m.parameters()).device; L = spec['layers']
    _mods = [dict(_m.named_modules()) for _m in _ms]
    _eos = spec.get('eos_id')
    _tk = lambda tx: [x + ([_eos] if _eos is not None else []) for x in tok(list(tx), truncation=True, max_length=spec.get('max_len', 384) - (1 if _eos is not None else 0))['input_ids']]
    enc = _tk(texts)
    order = np.argsort([len(x) for x in enc]); bs = spec.get('bs', 16)
    def lsm(z): return z - z.max(1, keepdims=True) - np.log(np.exp(z - z.max(1, keepdims=True)).sum(1, keepdims=True))
    P_acc, C_acc = 0.0, 0.0; FEATS = None; OVF = [0, 0]
    if train_texts is not None:
        enc_tr = _tk(train_texts)
    def featurize(enc_, norms, hid):
        order_ = np.argsort([len(x) for x in enc_])
        Z_ = np.zeros((len(enc_), hid * len(L)), np.float32)
        batches = [order_[i:i + bs] for i in range(0, len(order_), bs)]

        def feats(mm, b, check=True):
            dev = next(mm.parameters()).device
            width = max(len(enc_[j]) for j in b)
            ids = torch.full((len(b), width), tok.pad_token_id)
            att = torch.zeros((len(b), width), dtype=torch.long)
            for r, j in enumerate(b):
                ids[r, :len(enc_[j])] = torch.tensor(enc_[j])
                att[r, :len(enc_[j])] = 1
            with torch.no_grad():
                hs = mm(input_ids=ids.to(dev), attention_mask=att.to(dev), output_hidden_states=True, use_cache=False).hidden_states
                if check and not all(torch.isfinite(hs[l]).all() for l in L):
                    return None
                mask = att.unsqueeze(-1).float()
                mask[:, 0] = 0
                mg = {d_: mask.to(d_) for d_ in {hs[l].device for l in L}}
                return torch.cat([nm(((hs[l].float() * mg[hs[l].device]).sum(1) / mg[hs[l].device].sum(1)).cpu()) for l, nm in zip(L, norms)], -1).numpy()

        def put(b, r):
            Z_[b] = r

        def checked(k, b):
            mm = _ms[k]
            r = feats(mm, b)
            if r is None:
                mm.to(torch.bfloat16)
                r = feats(mm, b, check=False)
                mm.to(torch.float16)
                OVF[k] += 1
            put(b, r)

        def run_copy(k, n):
            for b in batches[k::n]:
                checked(k, b)

        if len(_ms) == 1:
            if spans_devices(_ms[0]):
                pipelined(batches, lambda b: feats(_ms[0], b), put, lambda b: checked(0, b), workers=2, tag='l24 ' + spec['name'], log=log)
            else:
                for b in batches:
                    checked(0, b)
        else:
            try:
                with ThreadPoolExecutor(len(_ms)) as _ex:
                    for _f in [_ex.submit(run_copy, k, len(_ms)) for k in range(len(_ms))]:
                        _f.result()
            except Exception as _e:
                log(f'  l24 {spec["name"]}: two-copy pass failed ({_e!r:.80}), one copy from here on')
                del _ms[1:], _mods[1:]
                gc.collect()
                torch.cuda.empty_cache()
                for b in batches:
                    checked(0, b)
        return Z_
    for ai, ad in enumerate(adapters):
        adp = os.path.join(ad, 'adapter') if os.path.exists(os.path.join(ad, 'adapter', 'adapter_config.json')) else ad
        acfg = json.load(open(os.path.join(adp, 'adapter_config.json'))); scale = acfg['lora_alpha'] / acfg['r']
        sd = load_file(os.path.join(adp, 'adapter_model.safetensors')); deltas = []
        for k, v in sd.items():
            if '.lora_A.' not in k: continue
            name = k.replace('base_model.model.', '', 1).split('.lora_A.')[0]
            if name not in mods and ('model.' + name) in mods: name = 'model.' + name
            B = sd[k.replace('.lora_A.', '.lora_B.')]
            for _md in _mods:
                W = _md[name].weight
                W += ((B.to(W.device, torch.float32) @ v.to(W.device, torch.float32)) * scale).to(W.dtype)
                deltas.append((W, B, v))
        if os.path.exists(os.path.join(ad, 'heads.pt')): H = torch.load(os.path.join(ad, 'heads.pt'), map_location='cpu')
        else: H = dict(load_file(os.path.join(ad, 'heads.safetensors')))
        if os.path.exists(os.path.join(ad, 'meta.json')):
            _lab = json.load(open(os.path.join(ad, 'meta.json')))['labels']; _perm = [_lab.index(l) for l in LABELS]
            for _p in ('plain', 'centered'): H[f'{_p}.weight'] = H[f'{_p}.weight'][_perm]; H[f'{_p}.bias'] = H[f'{_p}.bias'][_perm]
        hid = H['norms.0.weight'].shape[0]
        norms = [torch.nn.LayerNorm(hid) for _ in L]
        for i, nm in enumerate(norms): nm.load_state_dict({'weight': H[f'norms.{i}.weight'], 'bias': H[f'norms.{i}.bias']})
        Z = featurize(enc, norms, hid)
        if train_texts is not None and ai == len(adapters) - 1:
            FEATS = (Z.copy(), featurize(enc_tr, norms, hid))
        for W, B, A_ in deltas:
            W -= ((B.to(W.device, torch.float32) @ A_.to(W.device, torch.float32)) * scale).to(W.dtype)
        torch.cuda.empty_cache()
        del deltas, sd; gc.collect()
        hd = lambda p, X: lsm(X @ H[f'{p}.weight'].float().numpy().T + H[f'{p}.bias'].float().numpy())
        P_acc = P_acc + hd('plain', Z) * aw[ai]
        if groups is not None:
            Zc = Z.copy()
            for g in np.unique(groups):
                ii = groups == g; Zc[ii] -= Zc[ii].mean(0)
            C_acc = C_acc + hd('centered', Zc) * aw[ai]
        log(f'  l24 {spec["name"]}: adapter {os.path.basename(ad)} done (bf16 redo batches {sum(OVF)})')
    del m, mods, _ms, _mods; gc.collect(); torch.cuda.empty_cache()
    if train_texts is not None: return P_acc, (C_acc if groups is not None else None), FEATS
    return P_acc, (C_acc if groups is not None else None)

def gpu_mem():
    return ' '.join(f'gpu{i}:{torch.cuda.memory_allocated(i)/1e9:.1f}GB' for i in range(torch.cuda.device_count()))

specs = json.loads(a.models)
failed = []


def run_l24(spec):
    log('l24', spec['name'])
    out = {}
    if spec.get('gauss', 0) > 0:
        plain, cent, (Zte_g, Ztr_g) = l24_predict(spec, test.text.values, Gte if a.adapt_w > 0 else None, train_texts=train.text.values)
        import gauss as _ga
        prm = _ga.fit(Ztr_g, y, Gtr, dict(red='wpca', d=128, se_shrink='lw', sp_shrink='lw', lam_floor=1e-4, n_exact=3, inj=True, iters=5, repel=True, sp_scale=1.0))
        prm['T1'] = prm['Tg'] = 3.0
        _sz = np.bincount(Gte)[Gte]
        _rows = (_sz >= 2) & (_sz <= 18)
        _q = _ga.scores(Ztr_g[[0, 1]], np.zeros(2, dtype=int), prm)
        assert np.allclose(np.exp(_q).sum(1), 1)
        _G = np.zeros((len(test), 18))
        if _rows.any():
            _G[_rows] = _ga.scores(Zte_g[_rows], np.unique(Gte[_rows], return_inverse=True)[1], prm)
        out[spec['name'] + '_gauss'] = _G * spec['gauss']
        log(f"  gaussian head {spec['name']}: {int(_rows.sum())} grouped test rows, weight {spec['gauss']}")
    else:
        plain, cent = l24_predict(spec, test.text.values, Gte if a.adapt_w > 0 else None)
    out[spec['name']] = plain * spec.get('w', 1.0)
    if cent is not None:
        rows = np.bincount(Gte)[Gte] >= 2
        out[spec['name'] + '_twin'] = np.where(rows[:, None], cent, 0.0) * a.adapt_w * spec.get('w', 1.0) * spec.get('twin', 1.0)
    LP.update(out)


def run_enc(spec):
    log('enc', spec['name'])
    from safetensors.torch import load_file as _lf
    _ck = spec['ckpt']
    _meta = json.load(open(os.path.join(_ck, 'meta.json')))
    _perm = [_meta['labels'].index(l) for l in LABELS]
    _hd = _lf(os.path.join(_ck, 'head.safetensors'))
    _W = _hd['weight'].float().numpy()[_perm]
    _b = _hd['bias'].float().numpy()[_perm]
    _etok = AutoTokenizer.from_pretrained(os.path.join(_ck, 'encoder'))
    _enc = AutoModel.from_pretrained(os.path.join(_ck, 'encoder'), dtype=torch.float32).to('cuda:0').eval()
    _ids = _etok(list(test.text.values), truncation=True, max_length=_meta['max_len'])['input_ids']
    _ord = np.argsort([len(x) for x in _ids], kind='stable')
    Z_ = np.zeros((len(_ids), _enc.config.hidden_size), np.float32)
    with torch.inference_mode():
        for _s in range(0, len(_ord), 32):
            _idx = _ord[_s:_s + 32]
            _bt = _etok.pad({'input_ids': [_ids[i] for i in _idx]}, return_tensors='pt').to('cuda:0')
            _m = _bt['attention_mask'].unsqueeze(-1).float()
            Z_[_idx] = ((_enc(**_bt).last_hidden_state * _m).sum(1) / _m.sum(1).clamp(min=1)).cpu().numpy()
    del _enc
    _zz = Z_ @ _W.T + _b
    LP[spec['name']] = (_zz - _zz.max(1, keepdims=True) - np.log(np.exp(_zz - _zz.max(1, keepdims=True)).sum(1, keepdims=True))) * spec.get('w', 1.0)


RUNNERS = {'l24': run_l24, 'enc': run_enc}
for spec in specs:
    if spec.get('optional') and a.optional_deadline and time.time() > a.optional_deadline:
        log('MEMBER SKIPPED (time):', spec['name'])
        failed.append(spec['name'])
        continue
    try:
        RUNNERS[spec['type']](spec)
    except Exception as _e:
        failed.append(spec['name'])
        log(f"MEMBER FAILED {spec['name']}: {_e!r}")
    gc.collect()
    torch.cuda.empty_cache()
    log(spec['name'], 'done', gpu_mem())
log('members failed:', failed if failed else 'none')

tot = sum(LP.values())
if a.save_lp:
    np.save(a.save_lp, tot)
COMP_P = None
if a.comp_w > 0 and a.comp_path and os.path.exists(a.comp_path):
    try:
        _cm = json.load(open(a.comp_path.replace('comp_logit.npy', 'comp_meta.json')))
        assert _cm['ids'] == test['id'].astype(str).tolist(), 'comp stack row order differs'
        _cl = np.load(a.comp_path)[:, [_cm['labels'].index(l) for l in LABELS]]
        COMP_P = np.exp(_cl - _cl.max(1, keepdims=True))
        COMP_P /= COMP_P.sum(1, keepdims=True)
        assert np.isfinite(COMP_P).all()
        log(f"comp stack loaded ({_cm['seconds']:.0f}s)")
    except Exception as _e:
        log('COMP SKIPPED:', repr(_e))
        COMP_P = None
elif a.comp_w > 0:
    log('COMP SKIPPED: no stack output')


def blend(terms):
    total = sum(terms.values())
    active = sum(abs(v).max() > 0 for v in terms.values())
    lpn = total / max(1, active) if a.sk_div else total
    P = np.exp(lpn - lpn.max(1, keepdims=True))
    P /= P.sum(1, keepdims=True)
    if COMP_P is not None:
        P = (1 - a.comp_w) * P + a.comp_w * COMP_P
        P /= P.sum(1, keepdims=True)
    return P


def decide_scores(P):
    Q = P.copy()
    rho = float(np.clip(a.sinkhorn_target_mix, 0.0, 1.0))
    marg = np.clip(P.mean(0), 1e-6, None)
    marg /= marg.sum()
    prior = np.bincount(y, minlength=18).astype(np.float64) + 1.0
    prior /= prior.sum()
    target = np.clip((1.0 - rho) * marg + rho * prior, 1e-6, None)
    target /= target.sum()
    for _ in range(100):
        Q *= (len(Q) * target[None, :]) / np.clip(Q.sum(0, keepdims=True), 1e-12, None)
        Q /= np.clip(Q.sum(1, keepdims=True), 1e-12, None)
    return (1 - a.sinkhorn) * np.log(P + 1e-12) + a.sinkhorn * np.log(Q + 1e-12)


def decide(P):
    return decide_scores(P).argmax(1)


def save_final_logits(z):
    if a.save_final_logits:
        np.savez(a.save_final_logits, ids=test.id.astype(str).values.astype('U'),
                 labels=np.array(LABELS), logits=np.asarray(z, dtype=np.float64))


def write_pred(pred, tag):
    sub = pd.DataFrame({'id': test.id.values, 'model': [LABELS[i] for i in pred]})
    assert sub.model.isin(LABELS).all() and sub.id.is_unique and len(sub) == len(test)
    sub.to_parquet(a.out, index=False)
    log(f'wrote {tag}', sub.model.value_counts().to_dict())


def write(P, tag):
    save_final_logits(decide_scores(P))
    write_pred(decide(P), tag)


P = blend(LP)
write(P, 'blend without ATLAS')


def atlas_lite(k):
    import atlas_infer
    scorer = atlas_infer.Scorer(a.atlas_base, a.atlas_dir, log=log)
    try:
        enc = scorer.encode(test.text.values)
        to_b = np.array([scorer.labels.index(l) for l in LABELS])
        cand = np.argsort(-P, 1)[:, :k]
        mean_lp, done = scorer.run_candidates(enc, to_b[cand], a.atlas_deadline or None, workers=a.atlas_workers)
        lp = scorer.candidate_logprobs(mean_lp[done], to_b[cand][done])
    finally:
        scorer.close()
    rows = np.repeat(lp.min(1, keepdims=True), 18, 1)
    np.put_along_axis(rows, cand[done], lp, 1)
    term = np.zeros((len(test), 18))
    term[done] = rows
    return term, done


def atlas_scores(rows, calibrate):
    import atlas_infer
    scorer = atlas_infer.Scorer(a.atlas_base, a.atlas_dir, log=log)
    try:
        enc = scorer.encode(test.text.values)
        out, done = scorer.run(enc, rows, deadline=a.atlas_deadline or None, batch=a.atlas_bs, chunk=a.atlas_chunk, workers=a.atlas_workers)
        order = [scorer.labels.index(l) for l in LABELS]
        if calibrate:
            res = np.zeros((len(test), 18))
            res[done] = scorer.calibrated(out[done])
        else:
            raw = out[..., 1:].mean(-1)
            res = np.divide(raw, raw.sum(1, keepdims=True), out=np.zeros_like(raw), where=raw.sum(1, keepdims=True) > 0)
    finally:
        scorer.close()
    return res[:, order], done


if a.atlas_mode != 'off' and a.atlas_dir:
    if a.atlas_deadline and time.time() > a.atlas_deadline - 600:
        log('ATLAS SKIPPED: not enough time left')
    else:
        try:
            if a.atlas_mode == 'lite':
                term, done = atlas_lite(a.atlas_k)
                P = blend({**LP, 'atlas': a.atlas_member_w * term})
                log(f'atlas lite top-{a.atlas_k} on {int(done.sum())}/{len(test)} rows at weight {a.atlas_member_w}', gpu_mem())
            elif a.atlas_mode == 'head':
                lp, done = atlas_scores(np.arange(len(test)), True)
                P = blend({**LP, 'atlas': a.atlas_member_w * lp})
                log(f'atlas head on {int(done.sum())}/{len(test)} rows at weight {a.atlas_member_w}', gpu_mem())
            else:
                top2 = np.sort(P, 1)
                margin = top2[:, -1] - top2[:, -2]
                rows = np.where(margin < a.atlas_margin)[0] if a.atlas_margin > 0 else np.arange(len(test))
                A_, done = atlas_scores(rows, False)
                use = rows[done[rows]]
                mixed = P.copy()
                mixed[use] += a.atlas_w * (A_[use] - P[use])
                P = mixed / mixed.sum(1, keepdims=True)
                log(f'atlas mixed on {len(use)}/{len(rows)} rows at weight {a.atlas_w}', gpu_mem())
        except Exception as _e:
            log('ATLAS SKIPPED:', repr(_e))
        write(P, 'final blend')


if a.gsq_share > 0 and a.gsq_dir:
    if a.gsq_deadline and time.time() > a.gsq_deadline:
        log('GSQ SKIPPED: not enough time left')
    else:
        try:
            import gsq_stage as _gs
            import shutil as _sh
            _sh.rmtree('/tmp/llama-3.1', ignore_errors=True)
            gc.collect()
            torch.cuda.empty_cache()
            Q27 = _gs.run(a.gsq_dir, test['id'].astype(str).tolist(), test.text.tolist(), Gte, a.gsq_work, LABELS, log, a.gsq_timeout or None)
            _agree = float((Q27.argmax(1) == P.argmax(1)).mean())
            log(f'GSQ 27B agreement with the blend {_agree:.3f}')
            if _agree < a.gsq_min_agree:
                raise RuntimeError(f'GSQ agreement {_agree:.3f} below {a.gsq_min_agree}: refusing to use it')
            P = (1 - a.gsq_share) * P + a.gsq_share * Q27
            P /= P.sum(1, keepdims=True)
            write(P, 'blend with GSQ 27B')
        except Exception as _e:
            log('GSQ SKIPPED:', repr(_e))


def rowsoftmax(z):
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def native_stage(P):
    import subprocess
    import native_q8
    os.makedirs(a.native_work, exist_ok=True)
    out = os.path.join(a.native_work, 'native.npz')
    if os.path.exists(out):
        os.remove(out)
    gc.collect()
    torch.cuda.empty_cache()
    cmd = [sys.executable, '-u', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'native_q8.py'), '--base', a.native_base, '--assets', a.native_dir,
           '--query', os.path.join(a.data, 'test.csv'), '--out', out, '--work', a.native_work, '--deadline', str(a.native_deadline)]
    env = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
    code = subprocess.run(cmd, env=env).returncode
    if not os.path.exists(out):
        raise RuntimeError(f'native worker produced nothing (exit code {code})')
    z = np.load(out, allow_pickle=False)
    folds = z['folds'].tolist()
    assert z['ids'].astype(str).tolist() == test['id'].astype(str).tolist(), 'native row order differs'
    labels = z['labels'].astype(str).tolist()
    order = [labels.index(l) for l in LABELS]
    states = [json.load(open(os.path.join(a.native_dir, 'calibration', f'fold{k}.json')))['models']['qwen8'] for k in folds]
    lp = native_q8.calibrate(z['plain'][:, :, order], z['centered'][:, :, order], z['centered_bias'][:, order], Gte, states, bool(a.native_cent))
    share = (a.native_share * z['finite'])[:, None]
    logP = np.log(np.maximum(P, 1e-15))
    agree = [float((lp[i].argmax(1) == P.argmax(1)).mean()) for i in range(len(folds))]
    log(f'native folds {folds} (worker exit {code}); agreement with the blend per fold', [round(v, 3) for v in agree],
        'rows without native', int((~z['finite']).sum()))
    if min(agree) < a.native_min_agree:
        raise RuntimeError(f'native agreement {min(agree):.3f} below {a.native_min_agree}: refusing to use it')
    probs = np.zeros_like(P)
    for i in range(len(folds)):
        probs += rowsoftmax(decide_scores(rowsoftmax((1 - share) * logP + share * lp[i]))) / len(folds)
    assert np.isfinite(probs).all() and np.allclose(probs.sum(1), 1)
    return probs


if a.native_share > 0 and a.native_dir and a.native_base:
    if a.native_deadline and time.time() > a.native_deadline - 1500:
        log('NATIVE SKIPPED: not enough time left')
    else:
        try:
            probs = native_stage(P)
            changed = int((probs.argmax(1) != decide(P)).sum())
            write_pred(probs.argmax(1), 'final blend with native q8')
            save_final_logits(np.log(np.maximum(probs, 1e-15)))
            log(f'native q8 at share {a.native_share}: {changed}/{len(test)} decisions differ from the blend-only decision', gpu_mem())
        except Exception as _e:
            log('NATIVE SKIPPED:', repr(_e))


# ===== CELL 23 (code) =====
%%writefile comp_stack.py
import gc, glob, json, os, pathlib, re, time
import numpy as np, pandas as pd
try:
    import torch
except ImportError:
    torch = None
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import csr_matrix, diags, hstack, vstack
from scipy.spatial.distance import squareform
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from pipe import pipelined, spans_devices

SMOKE = os.environ.get('NTL_SMOKE') == '1'
T0 = time.time()
if torch is not None:
    torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = False
LABELS = sorted(['gpt-5.5', 'gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-6-astra',
                 'gemini-3.1-pro-preview', 'gemini-3.6-flash', 'gemini-3.7-flash', 'gemini-3.8-flash',
                 'claude-fable-5', 'claude-opus-4-6', 'claude-opus-4-8', 'claude-opus-5', 'claude-sonnet-5',
                 'qwen3.8-max', 'glm-5.3', 'glm-5.3-flash', 'kimi-k3'])
K = len(LABELS)
LAB2I = {l: i for i, l in enumerate(LABELS)}
FAMILY_IDX = {f: np.array([i for i, l in enumerate(LABELS) if l.startswith(f)]) for f in ('claude', 'gpt', 'gemini', 'glm')}

GROUP_THRESH, GROUP_LAYER, GROUP_MIN, GROUP_MAX = 0.60, 24, 2, 18
STYLE_GROUP_THRESH = 0.90

W = {'stylegram': 1.516, 'stylometry_lgb': 0.063, 'ultrabert': 0.095,
     'q3_8b': 0.0, 'q25_7b': 0.0, 'q3_4b': 0.0, 'glm9b': 0.0, 'debv3l': 0.05, 'electl': 0.032, 'desk': 0.132,
     'lora24_public': 0.177, 'lora24_seed7': 0.113, 'lora24_claude': 0.177, 'lora20_q25_instyle': 0.17,
     'tokattn_q35': 0.153, 'tokattn_deb': 0.185}
TWIN_W = {'q3_8b': 1.5 * 0.219, 'q25_7b': 1.5 * 0.141, 'q3_4b': 1.5 * 0.083, 'glm9b': 1.5 * 0.110, 'debv3l': 0.25}
LORA_TWIN_W = {'lora24_public': 0.15, 'lora24_claude': 0.15}
GATE_LAM = {'claude_style': 1.5, 'claude_lora': 1.0, 'family': 0.25}
EXTRA_MIN_LABELS, EXTRA_SHARE = 12, 0.5

GAUSS_HEADS = {'gauss_q3_8b_L22': dict(src='q3_8b', part='L22_mean', d=384, T1=2.351, Tg=2.306, w=TWIN_W['q3_8b']),
               'gauss_glm9b_L8': dict(src='glm9b', part='L8_mean', d=384, T1=2.722, Tg=2.596, w=TWIN_W['glm9b']),
               'gauss_q3_4b_L4': dict(src='q3_4b', part='L4_mean', d=384, T1=2.725, Tg=2.578, w=TWIN_W['q3_4b']),
               'gauss_debv3l_L24': dict(src='debv3l', part='L24_mean', d=384, T1=3.112, Tg=3.069, w=TWIN_W['debv3l'])}
GAUSS_SETTING = dict(red='wpca', se_shrink='lw', sp_shrink='lw', lam_floor=1e-4, n_exact=3, inj=True, iters=5, repel=True, sp_scale=1.0)

LM_HEADS = [
    ('glm9b', 'glm4', 4096, [(8, 'mean'), (3, 'mean')], [(GROUP_LAYER, 'mean')], 0.0025),
    ('q3_8b', 'qwen3', 4096, [(7, 'mean'), (22, 'mean')], [], 0.0025),
    ('q25_7b', 'qwen2', 3584, [(6, 'mean'), (20, 'mean')], [], 0.0025),
    ('q3_4b', 'qwen3', 2560, [(4, 'style'), (7, 'style')], [(4, 'mean')], 0.0025)]
ENC_HEADS = [
    ('debv3l', 'deberta-v3-large', [(24, 'mean'), (6, 'mean')], 0.005),
    ('electl', 'electra-large-discriminator', [(21, 'mean'), (24, 'style')], 0.005),
    ('desk', 'desklib-detector', [(23, 'mean'), (23, 'style')], 0.005)]
LORA_RUNS = [
    (('qwen3', 4096, 24), [2, 4, 6, 8, 12, 16, 20, 24], [
        ('lora24_public', '**/lora24/final/COMPLETE.json', 'heads.safetensors', 'anchor_features.npz'),
        ('lora24_seed7', '**/name-that-llm-train-lora24-s7/lora_out/job_final/COMPLETE.json', 'norms.safetensors', 'valid_features.npz'),
        ('lora24_claude', '**/ntl-qwen3-8b-lora-claude-head/**/final/COMPLETE.json', 'heads.safetensors', 'anchor_features.npz')]),
    (('qwen2', 3584, 20), [2, 4, 6, 8, 10, 12, 16, 20], [
        ('lora20_q25_instyle', '**/ntl-train-lora-qwen25-instyle/lora_out/job_final/COMPLETE.json', 'norms.safetensors', 'valid_features.npz')])]
LORA_MAX_LEN, LORA_BS = 447, 8
TOKATTN_HEADS = [('tokattn_q35', 'tokattn_final.pt', 'qwen3_5'), ('tokattn_deb', 'tokattn_debl23_final.pt', 'deberta')]
if os.environ.get('NTL_DROP_Q35') == '1':
    TOKATTN_HEADS = [t for t in TOKATTN_HEADS if t[0] != 'tokattn_q35']

if SMOKE:
    _all = pd.read_csv(os.environ['NTL_DATA'] + '/train.csv')
    _p = _all['prompt_id'].drop_duplicates().sample(frac=1, random_state=0).tolist()
    train = _all[_all['prompt_id'].isin(_p[:30])].reset_index(drop=True)
    test = _all[_all['prompt_id'].isin(_p[30:42])].sample(frac=1, random_state=1).reset_index(drop=True)
    test = pd.concat([test[test['prompt_id'] == p].head(k) for p, k in zip(_p[30:42], [1, 1, 2, 2, 2, 3, 3, 4, 6, 9, 18, 18])]).reset_index(drop=True)
    if os.environ.get('NTL_TINY') == '1':
        test = test.head(3).reset_index(drop=True)
    SMOKE_Y = test['model'].map(LAB2I).to_numpy(dtype=int)
else:
    DATA_DIR = next(p for p in [pathlib.Path(__import__('os').environ.get('NTL_REHEARSAL_DATA', '/kaggle/input/competitions/name-that-llm')), pathlib.Path('/kaggle/input/name-that-llm')]
                    if (p / 'train.csv').exists())
    train, test = pd.read_csv(DATA_DIR / 'train.csv'), pd.read_csv(DATA_DIR / 'test.csv')
    if os.environ.get('NTL_FAKE_TEST'):
        test = pd.read_parquet(os.environ['NTL_POOL']).sample(int(os.environ['NTL_FAKE_TEST']), random_state=0)[['text']].reset_index(drop=True)
        test['id'] = [f'fake{i}' for i in range(len(test))]
test['text'] = test['text'].fillna('').astype(str)
TR, TE = train['text'].tolist(), test['text'].tolist()
y = train['model'].map(LAB2I).to_numpy(dtype=int)
PROMPT = train['prompt_id'].to_numpy(dtype=object)
TINY = len(TE) < 50
DEV = 'cuda' if torch is not None and torch.cuda.is_available() else 'cpu'
print(f'train {train.shape}  test {test.shape}  gpus {torch.cuda.device_count() if torch is not None else 0}  smoke {SMOKE}', flush=True)

LOGIT = np.zeros((len(TE), K))


def add_member(key, prob, rows=None, weight=None):
    w = W[key] if weight is None else weight
    lp = np.log(np.clip(prob, 1e-9, 1.0))
    if rows is None:
        LOGIT[:] += w * lp
    else:
        LOGIT[rows] += w * lp
    print(f'  + {key:20s} weight {w:.3f} on {len(TE) if rows is None else int(np.sum(rows))} rows  ({time.time() - T0:.0f}s)', flush=True)


def softmax_rows(S):
    S = S - S.max(1, keepdims=True)
    P = np.exp(S)
    return P / P.sum(1, keepdims=True)


def full_prob(P_part, classes):
    P = np.zeros((len(P_part), K))
    P[:, classes] = P_part
    return P


def group_centre_dense(X, groups):
    X = np.asarray(X, dtype=np.float32).copy()
    for g in np.unique(groups):
        i = groups == g
        X[i] -= X[i].mean(0)
    return X


def self_test_rows():
    idx = np.where(np.isin(PROMPT, pd.unique(PROMPT)[:3]))[0]
    return idx, np.unique(PROMPT[idx], return_inverse=True)[1]

def average_linkage_groups(D, thresh):
    if len(D) < 2:
        return np.ones(len(D), dtype=int)
    D = np.asarray(D, dtype=np.float64).copy()
    np.fill_diagonal(D, 0.0)
    return fcluster(linkage(squareform(D, checks=False), method='average'), thresh, criterion='distance')


def content_cosine_distance(texts, max_features=None):
    X = TfidfVectorizer(stop_words='english', sublinear_tf=True, max_features=max_features, dtype=np.float32).fit_transform(texts)
    return np.clip(1.0 - (X @ X.T).toarray(), 0.0, 1.0)


def mixed_groups(texts, E, thresh=GROUP_THRESH):
    if len(texts) < 2:
        return np.ones(len(texts), dtype=int)
    Z = np.asarray(E, dtype=np.float64)
    Z = Z - Z.mean(0)
    Z /= np.linalg.norm(Z, axis=1, keepdims=True) + 1e-12
    D = 0.5 * (content_cosine_distance(texts) + np.clip(1.0 - Z @ Z.T, 0.0, 2.0))
    return average_linkage_groups(D, thresh)


def normalised_content_groups(texts, thresh=STYLE_GROUP_THRESH):
    if len(texts) < 2:
        return np.ones(len(texts), dtype=int)
    D = content_cosine_distance(texts, max_features=100_000)
    med = max(float(np.median(D[np.triu_indices(len(texts), 1)])), 1e-6)
    return average_linkage_groups(D / med, thresh)


def eligible(groups, lo=GROUP_MIN, hi=GROUP_MAX):
    size = np.bincount(groups)[groups]
    return (size >= lo) & (size <= hi)


def describe_groups(name, groups):
    size = np.bincount(groups)[groups]
    print(f'{name}: {len(groups)} rows | singletons {int((size == 1).sum())}  2-3: {int(((size >= 2) & (size <= 3)).sum())}'
          f'  4-18: {int(((size >= 4) & (size <= 18)).sum())}  >18: {int((size > 18).sum())}', flush=True)


G_TE, GROUP_ROWS = None, None

FUNCTION_WORDS = frozenset("a an the and or but if while although because as so than that which who whom whose this these those it its "
                           "they them their theirs he him his she her hers we us our ours you your yours i me my mine in on at to from with "
                           "without for of by over under between through into about is are was were be been being have has had do does did "
                           "can could will would shall should may might must not no nor all any some each every both either neither other "
                           "another such only also just very too more most less least here there when where why how what whether then now "
                           "still yet even much many few little".split())
TOKEN_RE = re.compile(r"\w+|[^\w\s]")


def shape_view(text):
    return re.sub(r"[^\W\d_]+", lambda m: 'X' if m[0].isupper() else 'x', text)


def function_view(text):
    return ' '.join(t.lower() if (t.lower() in FUNCTION_WORDS or not t.isalnum()) else 'CONTENT' for t in TOKEN_RE.findall(text))


class StyleGrams:
    VIEWS = [('char', str, (3, 5), 250_000, 1.0), ('word', str, (1, 3), 180_000, 0.7),
             ('char', shape_view, (2, 6), 60_000, 0.5), ('word', function_view, (1, 3), 50_000, 0.5)]

    def fit(self, texts):
        self.vecs = []
        for analyzer, view, ngr, maxf, w in self.VIEWS:
            opts = dict(analyzer=analyzer, ngram_range=ngr, lowercase=False, sublinear_tf=True, min_df=2, max_features=maxf, dtype=np.float64)
            if analyzer == 'word':
                opts['token_pattern'] = r"(?u)\b\w+\b|[^\w\s]"
            self.vecs.append((TfidfVectorizer(**opts).fit([view(t) for t in texts]), view, w))
        return self

    def transform(self, texts):
        return hstack([v.transform([view(t) for t in texts]) * w for v, view, w in self.vecs], format='csr')


def sparse_group_centre(X, groups, lo=GROUP_MIN, hi=GROUP_MAX):
    X = csr_matrix(X)
    _, inv, cnt = np.unique(np.asarray(groups), return_inverse=True, return_counts=True)
    keep = np.flatnonzero((cnt >= lo) & (cnt <= hi))
    if not len(keep):
        return X.copy()
    col = np.full(len(cnt), -1); col[keep] = np.arange(len(keep))
    rows = np.flatnonzero(col[inv] >= 0)
    M = csr_matrix((np.ones(len(rows)), (rows, col[inv][rows])), shape=(X.shape[0], len(keep)))
    means = diags(1.0 / cnt[keep]) @ (M.T @ X)
    return (X - M @ means).tocsr()


def svc_probs(svc, X):
    return full_prob(softmax_rows(svc.decision_function(X)), svc.classes_)


def load_extra_passages():
    sources = [('**/ntl_extra_passages_claude.csv', 'model', None), ('**/gen_passages.csv', 'model', None),
               ('**/ntl_generations.csv', 'label', 'finish_reason'), ('**/ntl_proxy_generations.csv', 'label', None),
               ('**/ntl_generated*.csv', 'model', 'finish'), ('**/passages_clean.csv', 'model', None)]
    parts = []
    for pattern, label_col, finish_col in sources:
        for f in sorted(glob.glob('/kaggle/input/' + pattern, recursive=True)):
            d = pd.read_csv(f)
            _pin = {'ntl_generations.csv': lambda d: d['batch'].astype(str).isin(
                        {'b001', 'b001g', 'b003', 'b003a', 'd1028', 'd1029', 'd1030', 'pilot', 'pilot2', 'pilot3', 'pilotpro'}),
                    'gen_passages.csv': lambda d: d['batch'].astype(str).isin(
                        {f'b{i}' for i in (1, 2, *range(5, 16))} | {f'v2b{i:02d}' for i in range(1, 21)}),
                    'passages_clean.csv': lambda d: pd.to_numeric(d['dataset_version_added'], errors='coerce').isin([1, 2, 4, 5])
                    }.get(os.path.basename(f))
            if _pin is not None:
                try:
                    d = d[_pin(d)]
                except KeyError as _e:
                    print('extra-passage pin skipped for', f, repr(_e), flush=True)
            if finish_col and finish_col in d:
                d = d[d[finish_col].eq('stop')]
            d = d.rename(columns={label_col: 'model'})[['prompt_id', 'model', 'text']].copy()
            d['prompt_id'] = ('pv_' if f.endswith('passages_clean.csv') else '') + d['prompt_id'].astype(str)
            parts.append(d)
    for f in sorted(glob.glob('/kaggle/input/**/ntl_open_pool.parquet', recursive=True), key=lambda _p, _m={"glm53-iq3xxs-segs-a-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror": "/kaggle/input/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror", "ntl-olmo2-native24-final-inference-assets": "/kaggle/input/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets", "ntl-spectral-style-heads-paired-4404": "/kaggle/input/datasets/kirilltym/ntl-spectral-style-heads-paired-4404", "nlm-enc-v5": "/kaggle/input/datasets/dhruvtibarewal/nlm-enc-v5", "qwen35-9b-safetensors": "/kaggle/input/datasets/bbucxi/qwen35-9b-safetensors", "ntl-glm-likelihood-train": "/kaggle/input/notebooks/estopadilla/ntl-glm-likelihood-train"}: next((_m[_s] + _p[len(_s) + 14:] for _s in _m if _p.startswith("/kaggle/input/" + _s + "/")), _p))[:1]:
        d = pd.read_parquet(f, columns=['prompt_group', 'model', 'text']).rename(columns={'prompt_group': 'prompt_id'})
        d['prompt_id'] = 'op_' + d['prompt_id'].astype(str)
        parts.append(d)
    if not parts:
        return pd.DataFrame(columns=['prompt_id', 'model', 'text'])
    x = pd.concat(parts, ignore_index=True)
    x = x[x['model'].isin(LABELS)].copy()
    x['text'] = x['text'].astype(str).map(lambda t: re.sub(r'\s+', ' ', re.sub(r'^\*\*(.*)\*\*$', r'\1', t.strip())).strip())
    x = x[x['text'].str.split().str.len().between(30, 300)].drop_duplicates(subset=['model', 'text'])
    x = x.drop_duplicates(subset=['prompt_id', 'model'])
    x = x[x.groupby('prompt_id')['model'].transform('nunique') >= EXTRA_MIN_LABELS].reset_index(drop=True)
    return x


EXTRA = load_extra_passages()
EX_T, EX_Y, EX_G = EXTRA['text'].tolist(), EXTRA['model'].map(LAB2I).to_numpy(dtype=int), EXTRA['prompt_id'].to_numpy(dtype=object)
print(f'extra passages: {len(EXTRA)} rows, {EXTRA["prompt_id"].nunique()} prompts', flush=True)


def extra_sample_weights():
    n_tr, n_ex = np.bincount(y, minlength=K).astype(float), np.bincount(EX_Y, minlength=K).astype(float)
    w_tr = np.where(n_ex[y] > 0, 1.0 - EXTRA_SHARE, 1.0)
    w_ex = EXTRA_SHARE * n_tr[EX_Y] / np.maximum(n_ex[EX_Y], 1.0)
    return np.concatenate([w_tr, w_ex])


grams = StyleGrams().fit(TR + EX_T)
X_tr, X_ex, X_te = grams.transform(TR), grams.transform(EX_T) if len(EX_T) else None, grams.transform(TE)


def fit_svc(X, labels, C=0.5, **kw):
    return LinearSVC(C=C, random_state=42, max_iter=4000).fit(X, labels, **kw)


if X_ex is not None:
    svc_plain = fit_svc(vstack([X_tr, X_ex]).tocsr(), np.concatenate([y, EX_Y]), sample_weight=extra_sample_weights())
else:
    svc_plain = fit_svc(X_tr, y)
P_style = svc_probs(svc_plain, X_te)

X_tr_c = sparse_group_centre(X_tr, PROMPT)
if X_ex is not None:
    svc_centred = fit_svc(vstack([X_tr_c, sparse_group_centre(X_ex, EX_G, GROUP_MIN, 10 ** 6)]).tocsr(), np.concatenate([y, EX_Y]),
                          sample_weight=extra_sample_weights())
else:
    svc_centred = fit_svc(X_tr_c, y)
G_style = normalised_content_groups(TE)
rows_style = eligible(G_style)
describe_groups('stylegram groups', G_style)
if rows_style.any():
    P_style[rows_style] = svc_probs(svc_centred, sparse_group_centre(X_te[rows_style], G_style[rows_style]))
if TINY:
    st_idx, st_g = self_test_rows()
    acc = np.mean(svc_centred.classes_[svc_centred.decision_function(sparse_group_centre(X_tr[st_idx], st_g)).argmax(1)] == y[st_idx])
    print(f'  centred stylegram self-test on {len(st_idx)} training rows (seen in training): acc {acc:.2f}', flush=True)
add_member('stylegram', P_style)
del X_tr_c, svc_plain, svc_centred, P_style


def family_gate(texts, labels, classes, C, sample_weight=None, balanced=False):
    g = StyleGrams().fit(texts)
    svc = LinearSVC(C=C, class_weight='balanced' if balanced else None, random_state=42, max_iter=4000).fit(
        g.transform(texts), labels, sample_weight=sample_weight)
    assert list(svc.classes_) == list(classes)
    d = svc.decision_function(g.transform(TE))
    return np.column_stack([-d, d]) if len(classes) == 2 else d


GATES = {}
api_claude = sorted(glob.glob('/kaggle/input/**/ntl_extra_passages_claude.csv', recursive=True), key=lambda _p, _m={"glm53-iq3xxs-segs-a-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror": "/kaggle/input/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror", "ntl-olmo2-native24-final-inference-assets": "/kaggle/input/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets", "ntl-spectral-style-heads-paired-4404": "/kaggle/input/datasets/kirilltym/ntl-spectral-style-heads-paired-4404", "nlm-enc-v5": "/kaggle/input/datasets/dhruvtibarewal/nlm-enc-v5", "qwen35-9b-safetensors": "/kaggle/input/datasets/bbucxi/qwen35-9b-safetensors", "ntl-glm-likelihood-train": "/kaggle/input/notebooks/estopadilla/ntl-glm-likelihood-train"}: next((_m[_s] + _p[len(_s) + 14:] for _s in _m if _p.startswith("/kaggle/input/" + _s + "/")), _p))
if api_claude:
    api = pd.read_csv(api_claude[0])
    m = np.isin(y, FAMILY_IDX['claude'])
    GATES['claude'] = family_gate([t for t, k in zip(TR, m) if k] + api['text'].astype(str).tolist(),
                                  np.concatenate([y[m], api['model'].map(LAB2I).to_numpy(dtype=int)]), FAMILY_IDX['claude'], 0.5)
    print(f'claude gate: {int(m.sum())} official + {len(api)} API rows', flush=True)
    del api
else:
    print('Claude API passages not attached: Claude gate off', flush=True)
for fam, C in [('gpt', 1.0), ('gemini', 1.0), ('glm', 0.5)]:
    m, me = np.isin(y, FAMILY_IDX[fam]), np.isin(EX_Y, FAMILY_IDX[fam])
    GATES[fam] = family_gate([t for t, k in zip(TR, m) if k] + [t for t, k in zip(EX_T, me) if k], np.concatenate([y[m], EX_Y[me]]),
                             FAMILY_IDX[fam], C, sample_weight=np.concatenate([np.ones(int(m.sum())), np.full(int(me.sum()), 0.25)]), balanced=True)
    print(f'{fam} gate: {int(m.sum())} official + {int(me.sum())} extra rows', flush=True)
del grams, X_tr, X_ex, X_te

PUNCT = list(',.;:!?()[]"\'-') + ['—', '–', '‘', '’', '“', '”', '…', '*', '/', '%']
STOPS = sorted(ENGLISH_STOP_WORDS)
SENT_RE, WORD_RE = re.compile(r'(?<=[.!?])\s+'), re.compile(r"[A-Za-z’']+")


def stylometry(t):
    words = WORD_RE.findall(t)
    low = [w.lower() for w in words]
    nw, nc = max(len(words), 1), max(len(t), 1)
    sents = [s for s in SENT_RE.split(t.strip()) if s]
    sl = np.array([len(WORD_RE.findall(s)) for s in sents] or [0], dtype=float)
    wl = np.array([len(w) for w in words] or [0], dtype=float)
    f = [np.log1p(nw), len(sents), sl.mean(), sl.std(), sl.max(), sl.min(), wl.mean(), wl.std(), (wl >= 9).mean(), len(set(low)) / nw,
         sum(c.isupper() for c in t) / nc, sum(c.isdigit() for c in t) / nc, sum(ord(c) > 127 for c in t) / nc,
         t.count(', ') / nw, t.count(' and ') / nw, t.count(' but ') / nw,
         sum(1 for s in sents if s[:1].isupper() and s.split()[0].lower() in ('this', 'these', 'it', 'they')) / max(len(sents), 1),
         sum(w.endswith('ly') for w in words) / nw, sum(w.endswith('ing') for w in words) / nw, sum(w.endswith('tion') for w in words) / nw]
    f += [t.count(q) / nw for q in PUNCT]
    counts = pd.Series(low).value_counts() if low else pd.Series(dtype=float)
    f += [counts.get(s, 0) / nw for s in STOPS]
    return f


F_tr, F_te = (np.array([stylometry(t) for t in txt], dtype=np.float32) for txt in (TR, TE))
try:
    import lightgbm as lgb
    booster = lgb.LGBMClassifier(n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=10, subsample=0.8, subsample_freq=1,
                                 colsample_bytree=0.5, reg_lambda=1.0, random_state=0, verbose=-1, n_jobs=4).fit(F_tr, y)
    add_member('stylometry_lgb', full_prob(booster.predict_proba(F_te), booster.classes_))
    del booster
except ImportError:
    assert SMOKE, 'lightgbm missing'
    print('smoke: lightgbm unavailable, stylometry member skipped', flush=True)
del F_tr, F_te

import itertools
K = 18
DEFAULT = {"red": "wpca", "d": 256, "se_shrink": "lw", "sp_shrink": "lw", "lam_floor": 1e-4, "n_exact": 3, "inj": True,
           "iters": 5, "repel": True, "sp_scale": 1.0}

def _lse(A, axis=None, keepdims=False):
    m = np.max(A, axis=axis, keepdims=True); m = np.where(np.isfinite(m), m, 0.0)
    out = np.log(np.sum(np.exp(A - m), axis=axis, keepdims=True)) + m
    if keepdims: return out
    return np.squeeze(out, axis=axis) if axis is not None else float(out.item())

def log_softmax(L): return L - _lse(L, axis=1, keepdims=True)

def _lw_shrinkage(X):
    from sklearn.covariance import ledoit_wolf_shrinkage
    return float(ledoit_wolf_shrinkage(X, assume_centered=True))

def _shrunk(S, a):
    d = S.shape[0]; return (1 - a) * S + a * (np.trace(S) / d) * np.eye(d)

def _two_way(Z, y, pinv, G, iters=4):
    P = np.zeros((G, Z.shape[1])); cnt_p = np.bincount(pinv, minlength=G).astype(float)
    cls = np.unique(y); mu = np.zeros((K, Z.shape[1]))
    for _ in range(iters):
        R = Z - P[pinv]
        for c in cls: mu[c] = R[y == c].mean(0)
        R = Z - mu[y]; P = np.zeros_like(P); np.add.at(P, pinv, R); P /= cnt_p[:, None]
    return mu, P, cnt_p

def fit(X, y, prompts, cfg=None):
    c = dict(DEFAULT); c.update(cfg or {})
    X = np.asarray(X, dtype=np.float64); y = np.asarray(y); N, D = X.shape
    pu, pinv = np.unique(np.asarray(prompts), return_inverse=True); G = len(pu)
    mx = X.mean(0); sx = X.std(0); sx = np.where(sx > 1e-8, sx, 1.0); Xs = (X - mx) / sx
    if c["red"] == "none":
        V = np.eye(D)
    else:
        if c["red"] == "wpca":
            Pm = np.zeros((G, D)); np.add.at(Pm, pinv, Xs); Pm /= np.bincount(pinv)[:, None]; R = Xs - Pm[pinv]
        elif c["red"] == "pca": R = Xs
        else: raise ValueError(c["red"])
        d = int(min(c["d"], N - G - 1, D))
        if N < D:
            w, U = np.linalg.eigh(R @ R.T); o = np.argsort(w)[::-1][:d]; w, U = np.clip(w[o], 1e-12, None), U[:, o]
            V = (R.T @ U) / np.sqrt(w)
        else:
            _, _, Vt = np.linalg.svd(R, full_matrices=False); V = Vt[:d].T
    Z = Xs @ V; d = Z.shape[1]
    mu, P, ng = _two_way(Z, y, pinv, G)
    E = Z - mu[y] - P[pinv]; dof = max(N - G - len(np.unique(y)) + 1, 1)
    Se_raw = E.T @ E / dof
    ae = _lw_shrinkage(E) if c["se_shrink"] == "lw" else float(c["se_shrink"]); Se = _shrunk(Se_raw, ae)
    Pc = P - P.mean(0); Sp_raw = Pc.T @ Pc / max(G - 1, 1) - np.mean(1.0 / ng) * Se_raw
    ap = _lw_shrinkage(Pc) if c["sp_shrink"] == "lw" else float(c["sp_shrink"])
    tr = max(np.trace(Sp_raw), 1e-8 * np.trace(Se)); Sp = (1 - ap) * Sp_raw + ap * (tr / d) * np.eye(d); Sp *= c["sp_scale"]
    L = np.linalg.cholesky(Se); Li = np.linalg.inv(L); M = Li @ Sp @ Li.T; M = 0.5 * (M + M.T)
    lam, Q = np.linalg.eigh(M); lam = np.clip(lam, c["lam_floor"], None); A = Q.T @ Li
    W = V @ A.T
    return {"mx": mx, "sx": sx, "W": W, "m": mu @ A.T, "lam": lam, "T1": 1.0, "Tg": 1.0,
            "info": {"d": int(d), "a_e": round(ae, 4), "a_p": round(ap, 4), "lam_pct": np.round(np.percentile(lam, [5, 50, 95, 100]), 3).tolist()}, "cfg": c}

def transform(X, prm): return ((np.asarray(X, dtype=np.float64) - prm["mx"]) / prm["sx"]) @ prm["W"]

_MASK = {}
def _inj_mask(n, C):
    if (n, C) not in _MASK:
        grids = np.meshgrid(*[np.arange(C)] * n, indexing="ij"); bad = np.zeros([C] * n, bool)
        for i, j in itertools.combinations(range(n), 2): bad |= grids[i] == grids[j]
        _MASK[(n, C)] = bad
    return _MASK[(n, C)]

def singleton_ll(U, m, lam):
    R = U[:, None, :] - m[None]; return -0.5 * (R ** 2 / (1 + lam)).sum(-1)

def joint_terms(U, m, lam):
    n = len(U); gam = lam / (1 + n * lam); R = U[:, None, :] - m[None]
    a = -0.5 * (R ** 2 * (1 - gam)).sum(-1); G = R * np.sqrt(gam); B = np.einsum("icd,jed->ijce", G, G)
    return a, B

def joint_table(a, B):
    n, C = a.shape; Q = np.zeros([C] * n)
    for i in range(n):
        sh = [1] * n; sh[i] = C; Q = Q + a[i].reshape(sh)
    for i, j in itertools.combinations(range(n), 2):
        sh = [1] * n; sh[i] = C; sh[j] = C; Q = Q + B[i, j].reshape(sh)
    return Q

def exact_marginals(Q, T=1.0, inj=True):
    n = Q.ndim; C = Q.shape[0]; Qt = Q / T
    if inj and n >= 2: Qt = np.where(_inj_mask(n, C), -np.inf, Qt)
    lz = _lse(Qt); out = np.empty((n, C))
    for i in range(n):
        ax = tuple(k for k in range(n) if k != i); out[i] = (_lse(Qt, axis=ax) if ax else Qt) - lz
    return out

def em_marginals(U, m, lam, T=1.0, iters=5, repel=False, q0=None):
    n = len(U); v = lam / (1 + (n - 1) * lam)
    L = singleton_ll(U, m, lam) / T if q0 is None else np.log(np.clip(q0, 1e-300, None))
    q = np.exp(log_softmax(L))
    for _ in range(iters):
        s = U - q @ m; S = s.sum(0); Pm = (S[None] - s) * v
        R = U[:, None, :] - Pm[:, None, :] - m[None]; L = -0.5 * (R ** 2 / (1 + v)).sum(-1) / T
        if repel:
            lo = np.log(np.clip(1 - q, 1e-6, None)); L = L + (lo.sum(0)[None] - lo)
        q = np.exp(log_softmax(L))
    return log_softmax(L)

LAM_DIFF = 1e6
def lam_g(prm, cfg=None):
    c = dict(prm.get("cfg", DEFAULT)); c.update(cfg or {})
    return np.full_like(prm["lam"], LAM_DIFF) if c.get("diff") else prm["lam"]

def group_logpost(U, prm, T1=None, Tg=None, cfg=None):
    c = dict(prm.get("cfg", DEFAULT)); c.update(cfg or {}); n = len(U); lg = lam_g(prm, cfg)
    T1 = prm["T1"] if T1 is None else T1; Tg = prm["Tg"] if Tg is None else Tg
    if n == 1: return log_softmax(singleton_ll(U, prm["m"], prm["lam"]) / T1)
    if n <= c["n_exact"]:
        a, B = joint_terms(U, prm["m"], lg); return exact_marginals(joint_table(a, B), Tg, c["inj"])
    return em_marginals(U, prm["m"], lg, Tg, c["iters"], c["repel"])

def scores(X_pool, lab, prm, T1=None, Tg=None, cfg=None, U=None):
    U = transform(X_pool, prm) if U is None else U; lab = np.asarray(lab); n = len(U); out = np.empty((n, prm["m"].shape[0]))
    sizes = np.bincount(lab); s1 = sizes[lab] == 1
    T1 = prm["T1"] if T1 is None else T1
    if s1.any(): out[s1] = log_softmax(singleton_ll(U[s1], prm["m"], prm["lam"]) / T1)
    for g in np.where(sizes >= 2)[0]:
        ii = np.where(lab == g)[0]; out[ii] = group_logpost(U[ii], prm, T1, Tg, cfg)
    return out

if not SMOKE:
    from transformers import AutoConfig, AutoModel, AutoTokenizer
CACHED_PARTS = {}


def find_checkpoint(model_type, hidden=None, dir_name=None):
    pattern = f'/kaggle/input/**/{dir_name}/config.json' if dir_name else '/kaggle/input/**/config.json'
    for cfg in sorted(glob.glob(pattern, recursive=True), key=lambda _p, _m={"glm53-iq3xxs-segs-a-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror": "/kaggle/input/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror", "ntl-olmo2-native24-final-inference-assets": "/kaggle/input/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets", "ntl-spectral-style-heads-paired-4404": "/kaggle/input/datasets/kirilltym/ntl-spectral-style-heads-paired-4404", "nlm-enc-v5": "/kaggle/input/datasets/dhruvtibarewal/nlm-enc-v5", "qwen35-9b-safetensors": "/kaggle/input/datasets/bbucxi/qwen35-9b-safetensors", "ntl-glm-likelihood-train": "/kaggle/input/notebooks/estopadilla/ntl-glm-likelihood-train"}: next((_m[_s] + _p[len(_s) + 14:] for _s in _m if _p.startswith("/kaggle/input/" + _s + "/")), _p)):
        try:
            c = json.load(open(cfg))
        except Exception:
            continue
        if dir_name or (c.get('model_type') == model_type and (hidden is None or c.get('hidden_size') == hidden)):
            return os.path.dirname(cfg)
    return None


def load_truncated_decoder(path, keep, dtype):
    cfg = AutoConfig.from_pretrained(path)
    cfg.num_hidden_layers = keep
    if getattr(cfg, 'layer_types', None):
        cfg.layer_types = cfg.layer_types[:keep]
    kw = dict(config=cfg, dtype=dtype)
    if DEV == 'cuda':
        kw['device_map'] = 'auto'
    return AutoModel.from_pretrained(path, **kw).eval()


def style_token_mask(tok):
    pieces = [tok.decode([i]) for i in range(len(tok))]
    return torch.tensor([(p.strip().lower() in ENGLISH_STOP_WORDS) or bool(re.fullmatch(r'\s*[^\w\s]+\s*', p)) for p in pieces])


@torch.no_grad()
def pooled_states(model, tok, texts, parts, decoder, bs, max_len=512):
    H = model.config.hidden_size
    out = {f'L{L}_{pool}': np.zeros((len(texts), H), dtype=np.float32) for L, pool in parts}
    smask = style_token_mask(tok) if any(pool == 'style' for _, pool in parts) else None
    dev = next(model.parameters()).device
    order = np.argsort([len(t) for t in texts])
    retried = [0]
    batches = [order[b0:b0 + bs] for b0 in range(0, len(texts), bs)]

    def compute(idx, check):
        if decoder:
            batch = [(tok.bos_token or '') + texts[i] for i in idx]
            enc = tok(batch, return_tensors='pt', padding=True, truncation=True, max_length=max_len, add_special_tokens=False).to(dev)
        else:
            enc = tok([texts[i] for i in idx], return_tensors='pt', padding=True, truncation=True, max_length=max_len).to(dev)
        with torch.no_grad():
            hs = model(**enc, output_hidden_states=True).hidden_states
            if check and decoder and not all(torch.isfinite(hs[L]).all() for L, _ in parts):
                return None
            m_all = enc['attention_mask'].float()
            res = {}
            for L, pool in parts:
                m = m_all * smask.to(m_all.device)[enc['input_ids']].float() if pool == 'style' else m_all
                m = m.unsqueeze(-1).to(hs[L].device)
                res[f'L{L}_{pool}'] = ((hs[L].float() * m).sum(1) / m.sum(1).clamp(min=1)).cpu().numpy()
        return res

    def put(idx, res):
        for k, v in res.items():
            out[k][idx] = v

    def checked(idx):
        res = compute(idx, True)
        if res is None:
            retried[0] += 1
            model.to(torch.bfloat16)
            res = compute(idx, False)
        put(idx, res)

    if decoder and spans_devices(model):
        pipelined(batches, lambda idx: compute(idx, True), put, checked, workers=2, tag='pooled states', log=print)
    else:
        for idx in batches:
            checked(idx)
    if retried[0]:
        print(f'  {retried[0]} batches redone in bf16', flush=True)
    return {k: np.nan_to_num(v) for k, v in out.items()}


def pseudo_parts(parts, dim=48):
    from sklearn.decomposition import TruncatedSVD
    tf = TfidfVectorizer(analyzer='char', ngram_range=(2, 4), sublinear_tf=True, min_df=2).fit(TR + TE)
    out = {}
    for j, (L, pool) in enumerate(parts):
        svd = TruncatedSVD(dim, random_state=L + 7 * j).fit(tf.transform(TR))
        out[f'L{L}_{pool}'] = (svd.transform(tf.transform(TR)).astype(np.float32), svd.transform(tf.transform(TE)).astype(np.float32))
    return out


def extract_parts(key, parts, loader):
    if SMOKE:
        return pseudo_parts(parts)
    model, tok, decoder, bs = loader()
    tr, te = pooled_states(model, tok, TR, parts, decoder, bs), pooled_states(model, tok, TE, parts, decoder, bs)
    del model, tok
    gc.collect()
    if DEV == 'cuda':
        torch.cuda.empty_cache()
    return {k: (tr[k], te[k]) for k in tr}


def decoder_loader(model_type, hidden, keep):
    def load():
        path = find_checkpoint(model_type, hidden)
        assert path, f'no {model_type} checkpoint with hidden size {hidden} under /kaggle/input'
        tok = AutoTokenizer.from_pretrained(path)
        tok.padding_side = 'right'
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        return load_truncated_decoder(path, keep, torch.float16 if DEV == 'cuda' else torch.float32), tok, True, 8
    return load


def encoder_loader(dir_name):
    def load():
        path = find_checkpoint(None, dir_name=dir_name)
        assert path, f'encoder directory {dir_name} not found under /kaggle/input'
        return AutoModel.from_pretrained(path, dtype=torch.float32).to(DEV).eval(), AutoTokenizer.from_pretrained(path), False, 16
    return load


def concat_parts(cache, parts):
    return (np.concatenate([cache[f'L{L}_{p}'][0] for L, p in parts], 1), np.concatenate([cache[f'L{L}_{p}'][1] for L, p in parts], 1))


def plain_and_twin(key, Etr, Ete, C):
    if W[key] > 0:
        sc = StandardScaler().fit(Etr)
        clf = LogisticRegression(C=C, max_iter=5000).fit(sc.transform(Etr), y)
        Xte = (Ete - Ete.mean(0)) / (Ete.std(0) + 1e-6) if len(Ete) >= 2 else sc.transform(Ete)
        add_member(key, full_prob(clf.predict_proba(Xte), clf.classes_))
    else:
        print(f'  {key}: plain head has weight 0 in the 0.563 blend, not fitted', flush=True)
    if key in TWIN_W:
        csc = StandardScaler().fit(group_centre_dense(Etr, PROMPT))
        twin = LogisticRegression(C=C, max_iter=5000).fit(csc.transform(group_centre_dense(Etr, PROMPT)), y)
        if GROUP_ROWS.any():
            pc = twin.predict_proba(csc.transform(group_centre_dense(Ete[GROUP_ROWS], G_TE[GROUP_ROWS])))
            add_member(key + '_twin', full_prob(pc, twin.classes_), rows=GROUP_ROWS, weight=TWIN_W[key])
        if TINY:
            st_idx, st_g = self_test_rows()
            ps = twin.predict_proba(csc.transform(group_centre_dense(Etr[st_idx], st_g)))
            print(f'  {key} twin self-test on {len(st_idx)} training rows (seen in training): acc {np.mean(twin.classes_[ps.argmax(1)] == y[st_idx]):.2f}', flush=True)


def gaussian_group_head(name, spec, Xtr, Xte):
    prm = fit(Xtr, y, PROMPT, dict(GAUSS_SETTING, d=spec['d']))
    prm['T1'], prm['Tg'] = spec['T1'], spec['Tg']
    print(f'  {name}: d {prm["info"]["d"]}, shrinkage e/p {prm["info"]["a_e"]}/{prm["info"]["a_p"]}, lam pct {prm["info"]["lam_pct"]}', flush=True)
    if GROUP_ROWS.any():
        LP = scores(Xte[GROUP_ROWS], np.unique(G_TE[GROUP_ROWS], return_inverse=True)[1], prm)
        add_member(name, np.exp(LP), rows=GROUP_ROWS, weight=spec['w'])
    if TINY:
        st_idx, st_g = self_test_rows()
        LP = scores(Xtr[st_idx], st_g, prm)
        print(f'  {name} self-test on {len(st_idx)} training rows (seen in training): acc {np.mean(LP.argmax(1) == y[st_idx]):.2f}', flush=True)


for key, model_type, hidden, parts, extra_parts, C in LM_HEADS:
    print(f'[{key}] {model_type} hidden {hidden} parts {parts + extra_parts}', flush=True)
    cache = extract_parts(key, parts + extra_parts, decoder_loader(model_type, hidden, max(L for L, _ in parts + extra_parts) + 1))
    if G_TE is None:
        G_TE = mixed_groups(TE, cache[f'L{GROUP_LAYER}_mean'][1])
        GROUP_ROWS = eligible(G_TE)
        describe_groups('test groups (content + GLM L24)', G_TE)
        if SMOKE:
            same_g, same_p = G_TE[:, None] == G_TE[None, :], test['prompt_id'].to_numpy(dtype=object)[:, None] == test['prompt_id'].to_numpy(dtype=object)[None, :]
            off = ~np.eye(len(TE), dtype=bool)
            print(f'  smoke grouping: pair precision {(same_g & same_p & off).sum() / max((same_g & off).sum(), 1):.2f} '
                  f'recall {(same_g & same_p & off).sum() / max((same_p & off).sum(), 1):.2f}', flush=True)
    CACHED_PARTS[key] = cache
    plain_and_twin(key, *concat_parts(cache, parts), C)
    for name, spec in GAUSS_HEADS.items():
        if spec['src'] == key:
            gaussian_group_head(name, spec, *cache[spec['part']])
    del cache
    CACHED_PARTS.pop(key)
    gc.collect()

for key, dir_name, parts, C in ENC_HEADS:
    print(f'[{key}] {dir_name} parts {parts}', flush=True)
    cache = extract_parts(key, parts, encoder_loader(dir_name))
    plain_and_twin(key, *concat_parts(cache, parts), C)
    for name, spec in GAUSS_HEADS.items():
        if spec['src'] == key:
            gaussian_group_head(name, spec, *cache[spec['part']])
    del cache
    gc.collect()

@torch.no_grad()
def score_lora_checkpoints(trunk_spec, pool_layers, checkpoints):
    import importlib.util as iu
    _find = iu.find_spec
    iu.find_spec = lambda name, *a, **k: None if name.split('.')[0] == 'torchao' else _find(name, *a, **k)
    from peft import PeftModel
    import peft.import_utils as pi
    pi.is_torchao_available = lambda *a, **k: False
    from safetensors.torch import load_file
    model_type, H, keep = trunk_spec
    base = find_checkpoint(model_type, H)
    assert base, f'no {model_type} base checkpoint under /kaggle/input'
    cfg = AutoConfig.from_pretrained(base)
    cfg.num_hidden_layers, cfg.use_cache = keep, False
    if getattr(cfg, 'layer_types', None) is not None:
        cfg.layer_types = cfg.layer_types[:keep]
    trunk = AutoModel.from_pretrained(base, config=cfg, dtype=torch.float16, device_map='auto').eval()
    for key, marker, norms_file, anchor_file in checkpoints:
        hits = sorted(glob.glob('/kaggle/input/' + marker, recursive=True))
        if not hits:
            print(f'  SKIP {key}: checkpoint not attached ({marker})', flush=True); continue
        ck = pathlib.Path(os.path.dirname(hits[0]))
        print(f'[{key}] {ck}', flush=True)
        tok = AutoTokenizer.from_pretrained(ck / 'tokenizer')
        tok.padding_side = 'right'
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        lm = PeftModel.from_pretrained(trunk, ck / 'adapter').eval()
        state = load_file(str(ck / norms_file))
        norms = torch.nn.ModuleList([torch.nn.LayerNorm(H) for _ in pool_layers])
        norms.load_state_dict({k[len('norms.'):]: v for k, v in state.items() if k.startswith('norms.')})
        ro = np.load(ck / 'readouts.npz')
        assert list(ro['classes']) == LABELS and list(ro['pool_layers']) == pool_layers
        dev = lm.get_input_embeddings().weight.device
        norms = norms.to(dev).float()

        def token_ids(texts):
            return [ids + [tok.eos_token_id] for ids in tok(list(texts), add_special_tokens=False, truncation=True, max_length=LORA_MAX_LEN)['input_ids']]

        def features(texts, bs):
            ids = token_ids(texts)
            Z = np.zeros((len(ids), H * len(pool_layers)), dtype=np.float32)
            order = np.argsort([len(t) for t in ids], kind='stable')
            batches = [order[b0:b0 + bs] for b0 in range(0, len(order), bs)]

            def work(idx):
                batch = tok.pad({'input_ids': [ids[i] for i in idx]}, return_tensors='pt').to(dev)
                with torch.no_grad():
                    with torch.autocast('cuda', dtype=torch.float16):
                        hs = lm(**batch, output_hidden_states=True, use_cache=False).hidden_states
                    m = batch['attention_mask'].unsqueeze(-1).float()
                    m[:, 0] = 0
                    return torch.cat([nm((hs[L].float() * m.to(hs[L].device)).sum(1).to(dev) / m.sum(1).to(dev))
                                      for L, nm in zip(pool_layers, norms)], -1).cpu().numpy()

            def put(idx, res):
                Z[idx] = res

            pipelined(batches, work, put, lambda idx: put(idx, work(idx)), workers=2 if spans_devices(lm) else 1, tag='lora ' + key, log=print)
            return Z

        if (ck / anchor_file).exists():
            saved = np.load(ck / anchor_file)['features'].astype(np.float32)
            ours = features(TR[:3], 3)
            rel = float(np.abs(ours - saved).mean() / (np.abs(saved).mean() + 1e-9))
            print(f'  parity with the checkpoint anchors: max abs {float(np.abs(ours - saved).max()):.4f}, mean rel {rel:.5f}', flush=True)
            assert rel < 0.02, f'{key}: our features do not match the checkpoint'
        Z = features(TE, LORA_BS)
        add_member(key, softmax_rows(Z @ ro['plain_coef'].T + ro['plain_intercept']))
        if 'claude_coef' in ro.files:
            lc = Z @ ro['claude_coef'].T + ro['claude_intercept']
            GATES['claude_lora'] = lc - np.log(np.exp(lc - lc.max(1, keepdims=True)).sum(1, keepdims=True)) - lc.max(1, keepdims=True)
        if key in LORA_TWIN_W and GROUP_ROWS.any():
            Zc = group_centre_dense(Z[GROUP_ROWS], G_TE[GROUP_ROWS])
            add_member(key + '_twin', softmax_rows(Zc @ ro['center_coef'].T + ro['center_intercept']), rows=GROUP_ROWS, weight=LORA_TWIN_W[key])
        trunk = lm.unload()
        del lm, Z
        gc.collect()
        torch.cuda.empty_cache()
    del trunk
    gc.collect()
    torch.cuda.empty_cache()


if not SMOKE:
    for trunk_spec, pool_layers, checkpoints in LORA_RUNS:
        score_lora_checkpoints(trunk_spec, pool_layers, checkpoints)

class TokenAttention(torch.nn.Module if torch is not None else object):
    def __init__(self, k, h=4096):
        super().__init__()
        self.drop, self.proj, self.score, self.out = torch.nn.Dropout(0.2), torch.nn.Linear(h, 64), torch.nn.Linear(64, 1), torch.nn.Linear(128, k)

    def forward(self, x, m):
        h = torch.tanh(self.proj(self.drop(x)))
        a = torch.softmax(self.score(h).squeeze(-1).masked_fill(~m, -1e4), -1).unsqueeze(-1)
        mf = m.unsqueeze(-1).float()
        return self.out(self.drop(torch.cat([(h * mf).sum(1) / mf.sum(1).clamp(min=1), (a * h).sum(1)], -1)))


@torch.no_grad()
def token_attention_probs(texts, head_file, backbone, bs=8):
    hits = sorted(glob.glob('/kaggle/input/**/' + head_file, recursive=True), key=lambda _p, _m={"glm53-iq3xxs-segs-a-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror": "/kaggle/input/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror", "ntl-olmo2-native24-final-inference-assets": "/kaggle/input/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets", "ntl-spectral-style-heads-paired-4404": "/kaggle/input/datasets/kirilltym/ntl-spectral-style-heads-paired-4404", "nlm-enc-v5": "/kaggle/input/datasets/dhruvtibarewal/nlm-enc-v5", "qwen35-9b-safetensors": "/kaggle/input/datasets/bbucxi/qwen35-9b-safetensors", "ntl-glm-likelihood-train": "/kaggle/input/notebooks/estopadilla/ntl-glm-likelihood-train"}: next((_m[_s] + _p[len(_s) + 14:] for _s in _m if _p.startswith("/kaggle/input/" + _s + "/")), _p))
    assert hits, f'training-kernel output holding {head_file} not attached'
    d = torch.load(hits[0], map_location='cpu')
    assert list(d['classes']) == LABELS
    decoder = d.get('decoder', True)
    path = find_checkpoint('qwen3_5') if backbone == 'qwen3_5' else find_checkpoint(None, dir_name='deberta-v3-large')
    assert path, f'backbone {backbone} not attached'
    cfg = AutoConfig.from_pretrained(path)
    if decoder:
        tc = getattr(cfg, 'text_config', None) or cfg
        tc.num_hidden_layers = d['keep']
        if getattr(tc, 'layer_types', None):
            tc.layer_types = tc.layer_types[:d['keep']]
        lm = AutoModel.from_pretrained(path, config=cfg, dtype=torch.float16, device_map='auto').eval()
    else:
        lm = AutoModel.from_pretrained(path, dtype=torch.float32).to(DEV).eval()
    tok = AutoTokenizer.from_pretrained(path)
    tok.padding_side = 'right'
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    H = d.get('hidden', 4096)
    net = TokenAttention(K, H)
    net.load_state_dict(d['state_dict'])
    dev = lm.get_input_embeddings().weight.device
    net, mu, sd = net.to(dev).eval(), d['mu'].float().to(dev), d['sd'].float().to(dev)
    ids = tok(list(texts), add_special_tokens=not decoder, truncation=True, max_length=d['max_len'])['input_ids']
    P = np.zeros((len(texts), K))
    order = np.argsort([len(t) for t in ids])
    for b0 in range(0, len(order), bs):
        idx = order[b0:b0 + bs]
        batch = tok.pad({'input_ids': [ids[i] for i in idx]}, return_tensors='pt').to(dev)
        out = lm(input_ids=batch['input_ids'], attention_mask=batch['attention_mask'], output_hidden_states=True)
        hs = (out.hidden_states if getattr(out, 'hidden_states', None) is not None else out.language_model_outputs.hidden_states)[d['layer']]
        n = batch['attention_mask'].sum(1)
        T = max(int(n.max()) - 1, 1)
        x = torch.zeros(len(idx), T, H, device=dev)
        m = torch.zeros(len(idx), T, dtype=torch.bool, device=dev)
        for r in range(len(idx)):
            k = int(n[r]) - 1
            if k > 0:
                x[r, :k] = ((torch.nan_to_num(hs[r, 1:k + 1].to(dev).float()).half().float() - mu) / sd).clamp(-8, 8)
                m[r, :k] = True
        P[idx] = torch.softmax(net(x, m), -1).cpu().numpy()
        del hs, out, batch
    del lm
    gc.collect()
    torch.cuda.empty_cache()
    return P


@torch.no_grad()
def ultrabert_probs(texts):
    from transformers import AutoModelForSequenceClassification
    folds = None
    for root in glob.glob('/kaggle/input/**/ultrabert-380m-ntl', recursive=True):
        fs = [f for f in sorted(glob.glob(os.path.join(root, 'fold*'))) if os.path.exists(os.path.join(f, 'config.json'))
              and json.load(open(os.path.join(f, 'config.json'))).get('model_type') == 'ultrabert']
        if len(fs) == 5:
            folds = fs
            break
    assert folds, 'ultrabert-380m-ntl (5 folds) not attached'
    tok = AutoTokenizer.from_pretrained(folds[0], trust_remote_code=True)
    ids = tok(texts, truncation=True, max_length=512)['input_ids']
    order = np.argsort([len(e) for e in ids])
    P = np.zeros((len(texts), K))
    for fp in folds:
        em = AutoModelForSequenceClassification.from_pretrained(fp, trust_remote_code=True, dtype=torch.float16, attn_implementation='sdpa').to(DEV).eval()
        cols = [LAB2I[em.config.id2label[i]] for i in range(len(em.config.id2label))]
        for b0 in range(0, len(order), 32):
            idx = order[b0:b0 + 32]
            b = tok.pad({'input_ids': [ids[j] for j in idx]}, return_tensors='pt').to(DEV)
            P[np.ix_(idx, cols)] += em(**b).logits.float().softmax(-1).cpu().numpy() / len(folds)
        del em
        gc.collect()
        torch.cuda.empty_cache()
    return P


if not SMOKE:
    _available_tokattn = []
    for _key, _head_file, _backbone in TOKATTN_HEADS:
        _head_hits = glob.glob('/kaggle/input/**/' + _head_file, recursive=True)
        _base_hit = find_checkpoint('qwen3_5') if _backbone == 'qwen3_5' else find_checkpoint(None, dir_name='deberta-v3-large')
        if _head_hits and _base_hit:
            _available_tokattn.append((_key, _head_file, _backbone))
        else:
            print(f'  OPTIONAL HEAD SKIPPED {_key}: head={bool(_head_hits)} backbone={bool(_base_hit)}', flush=True)
    TOKATTN_HEADS = _available_tokattn
    for key, head_file, backbone in TOKATTN_HEADS:
        if TINY:
            acc = float(np.mean(token_attention_probs(TR[:40], head_file, backbone).argmax(1) == y[:40]))
            print(f'  {key} in-sample check on 40 training rows: acc {acc:.2f}', flush=True)
            assert acc > 0.5, f'{key} does not reproduce its training fit'
        add_member(key, token_attention_probs(TE, head_file, backbone))
    add_member('ultrabert', ultrabert_probs(TE))


def _np_logsoftmax(z):
    from scipy.special import logsumexp as _lse_np
    z = np.asarray(z, dtype=np.float64)
    return z - _lse_np(z, axis=1, keepdims=True)

def _apply_conditional_family_gate(gate_key, family, lam, scores_are_logprob=False):
    score = GATES.get(gate_key)
    if score is None:
        print(f'  family gate skipped {gate_key}: no fitted scores', flush=True)
        return
    idx = FAMILY_IDX[family]
    score = np.asarray(score, dtype=np.float64)
    if score.shape != (len(TE), len(idx)):
        print(f'  family gate skipped {gate_key}: shape {score.shape} expected {(len(TE), len(idx))}', flush=True)
        return
    if scores_are_logprob:
        gate_lp = _np_logsoftmax(score)
    else:
        score = score - score.mean(axis=1, keepdims=True)
        scale = np.sqrt(np.mean(score * score, axis=1, keepdims=True))
        score = score / np.maximum(scale, 0.25)
        gate_lp = _np_logsoftmax(score)
    base = LOGIT[:, idx].copy()
    base_lp = _np_logsoftmax(base)
    base_p = np.exp(base_lp)
    sp = np.sort(base_p, axis=1)
    margin = sp[:, -1] - sp[:, -2]
    confidence_gate = np.clip((0.45 - margin) / 0.45, 0.0, 1.0)
    strength = min(0.45, float(lam) / (1.0 + float(lam))) * confidence_gate
    mixed_lp = _np_logsoftmax((1.0 - strength[:, None]) * base_lp + strength[:, None] * gate_lp)
    from scipy.special import logsumexp as _lse_np
    family_mass = _lse_np(base, axis=1)
    LOGIT[:, idx] = family_mass[:, None] + mixed_lp
    print(f'  family gate applied {gate_key}: mean strength={strength.mean():.4f}, active rows={int((strength > 0).sum())}', flush=True)

if not SMOKE:
    _apply_conditional_family_gate('claude', 'claude', GATE_LAM['claude_style'])
    _apply_conditional_family_gate('claude_lora', 'claude', GATE_LAM['claude_lora'], scores_are_logprob=True)
    for _fam in ('gpt', 'gemini', 'glm'):
        _apply_conditional_family_gate(_fam, _fam, GATE_LAM['family'])

np.save('/kaggle/working/comp_logit.npy', LOGIT.astype(np.float32))
json.dump({'labels': LABELS, 'ids': test['id'].astype(str).tolist(), 'seconds': time.time() - T0,
           'family_gates_applied': bool(not SMOKE)}, open('/kaggle/working/comp_meta.json', 'w'))
print(f'COMP STACK DONE {time.time() - T0:.0f}s', flush=True)


# ===== CELL 24 (code) =====
if not FAST_COMMIT:
    def run(cmd, env=None):
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env, bufsize=1)
        for line in proc.stdout:
            if not re.search(r'Warning|warn', line):
                print(line, end='')
        return proc.wait()
    
    
    COMP_SEC = 0.0
    print('comp stack disabled (COMP_SEC=0.0): +30m GPU headroom reserved for V1')


# ===== CELL 25 (code) =====
if not FAST_COMMIT:
    LAYERS = [2, 4, 6, 8, 12, 16, 20, 24]
    MODELS = [
        {"name": "q14v5", "type": "l24", "path": B14, "adapters": AQ14V5, "keep": 27, "layers": LAYERS, "w": 3.0, "bs": 8, "max_len": 384, "twin": 0.35, "gauss": 0.70},
        {"name": "q8v5", "type": "l24", "path": B8, "adapters": AQ8V5, "keep": 24, "layers": LAYERS, "w": 2.0, "bs": 16, "max_len": 384, "twin": 0.35, "gauss": 0.44, "dp": True},
        {"name": "ll8v5", "type": "l24", "path": BL, "adapters": ALL8V5, "keep": 24, "layers": LAYERS, "w": 1.0, "bs": 16, "max_len": 384, "twin": 0.35, "dp": True},
        {"name": "n14b_clean", "type": "l24", "path": B14, "adapters": [OQ4, N14B], "adapter_weights": [0.72, 0.28], "keep": N14BC['keep'], "layers": N14BC['layers'],
         "w": 2.5, "bs": 8, "max_len": N14BC['max_len'], "twin": 0.35, "no_final_norm": True, "eos_id": N14BC['eos_id']},
        {"name": "q25_14", "type": "l24", "path": B25_14, "adapters": [Q25_14], "keep": Q25_14C['keep'], "layers": Q25_14C['layers'], "w": 1.0, "bs": 8,
         "max_len": Q25_14C['max_len'], "twin": 0.35, "no_final_norm": True, "eos_id": Q25_14C['eos_id']},
        {"name": "deb", "type": "enc", "ckpt": DEB, "w": 1.0},
    ]
    OUT = '/kaggle/working/submission.parquet'
    cmd = [sys.executable, 'infer.py', '--data', DATA, '--models', json.dumps(MODELS),
           '--prefit_core', PREFIT, '--tfidf_w', '0', '--distort_w', '0', '--svc_w', '0',
           '--adapt_w', '1.0', '--adapt_thr', '0.15', '--sinkhorn', '0.30', '--sinkhorn_target_mix', '0.35',
           '--native_dir', NATIVE, '--native_base', NATIVE_BASE, '--native_share', '0.40', '--native_cent', '1',
           '--native_deadline', str(NB_T0 + RUN_LIMIT_S),
           '--group_embed_base', NATIVE_BASE, '--group_embed_assets', NATIVE, '--group_sim', '0.70',
           '--gsq_dir', GSQ_ASSETS, '--gsq_share', '0.0325', '--gsq_deadline', str(NB_T0 + RUN_LIMIT_S - 9000), '--gsq_timeout', '5400',
           '--comp_path', '/kaggle/working/comp_logit.npy', '--comp_w', '0.0', '--out', OUT, '--save_final_logits', FINAL_LOGITS]
    if FAST_COMMIT:
        ids = pd.read_csv(os.path.join(DATA, 'test.csv')).id
        pd.DataFrame({'id': ids, 'model': 'gpt-5.5'}).to_parquet(OUT, index=False)
        sys.path.insert(0, os.getcwd())
        from ntl660_readout import core_votes
        smoke = core_votes(PREFIT, pd.read_csv(os.path.join(DATA, 'test.csv')).text.fillna('').tolist())
        assert set(smoke) == {'svc4', 'tfidf', 'distort'} and all(len(v) == len(ids) and np.isfinite(v).all() for v in smoke.values())
        print('prefit core votes smoke ok', {k: v.shape for k, v in smoke.items()})
    else:
        print('infer exit code', run(cmd, env=dict(os.environ, NTL_PIPE_WORKERS='1')))


# ===== CELL 26 (code) =====
if not FAST_COMMIT:
    submission = pd.read_parquet(OUT)
    test_ids = pd.read_csv(os.path.join(DATA, 'test.csv')).id
    assert len(submission) == len(test_ids) and set(submission.id) == set(test_ids)
    assert list(submission.columns) == ['id', 'model'] and submission.id.is_unique and submission.model.notna().all()
    print(submission.model.value_counts().to_string())
    for path in ['/kaggle/working/open_pool.parquet', '/kaggle/working/extra_matched.parquet']:
        if os.path.exists(path):
            os.remove(path)
    shutil.rmtree('/kaggle/working/deberta_v3_large', ignore_errors=True)
    print('total', round(time.time() - NB_T0), 's')


# ===== CELL 27 (code) =====
if not FAST_COMMIT:
    # ---- ours, V1: likelihood under GLM-5.3-Flash and GLM-5.3, after the 0.684 S10 (glm689's stage) ----
    from pathlib import Path
    V1_ENABLED    = True
    V1_DEADLINE_H = 8.8    # all V1 work ends this many hours after the notebook started (the limit is 9 h)
    V1_ROBUST     = True   # ours (S14): --priority-order --shrink, a slow model keeps the top texts instead of losing V1
    V1_PACK, V1_UBATCH_DIV, V1_SEQ_BATCH, V1_PREFETCH = False, 1, 8, False
    # glm689's constants: measured on this hardware (flash 160097 rows, glm53 160097 rows)
    V1_COST = dict(fixed_s_flash=638.4, row_s_flash=0.01172, fixed_s_glm53=1325.7, row_s_glm53=0.019489)
    V1_RERUN = os.getenv('KAGGLE_IS_COMPETITION_RERUN') is not None
    V1_TEST_CSV = os.path.join(DATA, 'test.csv')


# ===== CELL 28 (code) =====
%%writefile /kaggle/working/prefix_variant_stage.py
"""V1 GLM-5.3 / GLM-5.3-Flash likelihood stage with PB-115 token-aligned LR+LGB and hybrid calibration."""
import argparse
import glob
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import log_softmax

PREFIX = '[gMASK]<sop><|system|>Reasoning Effort: Max<|user|><|assistant|><think></think>'


def entropy(z):
    return float(-(np.exp(z) * z).sum(1).mean())


def match_temperature(z, h_ref):
    """T' with mean entropy of log_softmax(T' z) equal to h_ref (entropy decreases with T')."""
    lo, hi = 1e-3, 1e3
    if entropy(log_softmax(z * hi, 1)) > h_ref or entropy(log_softmax(z * lo, 1)) < h_ref:
        raise ValueError('entropy_ref out of reach')
    for _ in range(100):
        mid = np.sqrt(lo * hi)
        if entropy(log_softmax(z * mid, 1)) > h_ref:
            lo = mid
        else:
            hi = mid
    return float(np.sqrt(lo * hi))


def build_54_matrix(feats, ids, features_54, diff_features):
    blocks = [feats[t].add_prefix(f'{t}:') for t in ('flash', 'glm53')]
    F = pd.concat(blocks, axis=1).reindex(ids)
    for c in diff_features:
        F[f'd:{c}'] = F[f'flash:{c}'] - F[f'glm53:{c}']
    X = F[features_54].to_numpy(np.float64)
    assert np.isfinite(X).all(), 'non-finite 54-dim likelihood features'
    return X


def member_logp(model, feats, ids):
    """feats: {'flash': DataFrame, 'glm53': DataFrame} indexed by id -> (n, 18) log-probs, model['classes'] order."""
    X = build_54_matrix(feats, ids, model['features'], model['diff_features'])
    z = ((X - np.asarray(model['mean'])) / np.asarray(model['scale'])) @ np.asarray(model['coef']).T + np.asarray(model['intercept'])
    return log_softmax(z, 1)


def marginal_logodds(ll_18, labels):
    """Compute 3-way GLM vs non-GLM log-odds update (zero perturbation among the 16 non-GLM classes)."""
    g53 = labels.index('glm-5.3')
    gf = labels.index('glm-5.3-flash')
    non_glm = np.ones(len(labels), dtype=bool)
    non_glm[[g53, gf]] = False
    p18 = np.clip(np.exp(ll_18), 1e-8, 1.0)
    p_other = np.clip(p18[:, non_glm].sum(1), 1e-8, 1.0)
    non_prior = np.log(1.0 / float(non_glm.sum()))
    out = np.zeros_like(ll_18)
    out[:, g53] = np.log(p18[:, g53]) - (np.log(p_other) + non_prior)
    out[:, gf] = np.log(p18[:, gf]) - (np.log(p_other) + non_prior)
    return out


def marginal_logodds_from_p3(p3, labels):
    """Convert direct 3-class [other, glm-5.3, glm-5.3-flash] probabilities into 18-class marginal log-odds."""
    g53 = labels.index('glm-5.3')
    gf = labels.index('glm-5.3-flash')
    p3 = np.clip(np.asarray(p3, dtype=np.float64), 1e-8, 1.0)
    non_prior = np.log(1.0 / float(len(labels) - 2))
    out = np.zeros((len(p3), len(labels)), dtype=np.float64)
    out[:, g53] = np.log(p3[:, 1]) - (np.log(p3[:, 0]) + non_prior)
    out[:, gf] = np.log(p3[:, 2]) - (np.log(p3[:, 0]) + non_prior)
    return out


def fit_and_predict_pb115(pb115_dir, train_csv, feats_te, sel_ids, flash_npz, glm53_npz, labels):
    """Fit PB-115 (54 + 61 token-aligned) 55% LR + 45% 3-seed LGB18 and 50% LR3 + 50% 3-seed LGB3."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    import lightgbm as lgb
    import v1_token_features as vtf

    pb_dir = Path(pb115_dir)
    spec = json.loads((pb_dir / 'spec.json').read_text())
    assert spec['format'] == 'ntl-prefixb-115-v1'
    tr = pd.read_csv(train_csv, dtype={'id': str})
    tr_ids = tr['id'].tolist()
    l2i = {l: i for i, l in enumerate(labels)}
    y = tr['model'].map(l2i).to_numpy(dtype=np.int64)
    g53, gf = l2i['glm-5.3'], l2i['glm-5.3-flash']
    y3 = np.where(y == g53, 1, np.where(y == gf, 2, 0))

    tr_feats = {
        t: pd.read_csv(pb_dir / f'{t}_features.csv', dtype={'id': str}).set_index('id').loc[tr_ids]
        for t in ('flash', 'glm53')
    }
    X_tr_54 = build_54_matrix(tr_feats, tr_ids, spec['features_54'], spec['diff_features'])
    p_tr_61 = pd.read_parquet(pb_dir / 'paired_token_features.parquet').loc[tr_ids][spec['features_61']].to_numpy(np.float64)
    X_tr = np.hstack([X_tr_54, p_tr_61])
    assert np.isfinite(X_tr).all() and X_tr.shape == (len(tr_ids), 115)

    X_te_54 = build_54_matrix(feats_te, sel_ids, spec['features_54'], spec['diff_features'])
    p_te_df = vtf.extract_paired_score_features(flash_npz, glm53_npz)
    p_te_61 = p_te_df.loc[sel_ids][spec['features_61']].to_numpy(np.float64)
    X_te = np.hstack([X_te_54, p_te_61])
    assert np.isfinite(X_te).all() and X_te.shape == (len(sel_ids), 115)

    sc = StandardScaler().fit(X_tr)
    X_tr_s = sc.transform(X_tr)
    X_te_s = sc.transform(X_te)

    lr18 = LogisticRegression(C=0.025, max_iter=1000).fit(X_tr_s, y)
    p18_lr = lr18.predict_proba(X_te_s)
    p18_lgb_list = []
    for sd in (42, 1042, 2042):
        clf = lgb.LGBMClassifier(
            objective='multiclass', num_class=len(labels), n_estimators=220, learning_rate=0.03,
            num_leaves=15, min_child_samples=25, subsample=0.8, colsample_bytree=0.7,
            reg_alpha=1.0, reg_lambda=5.0, random_state=sd, verbose=-1, n_jobs=4,
        ).fit(X_tr_s, y)
        p18_lgb_list.append(clf.predict_proba(X_te_s))
    p18 = np.clip(0.55 * p18_lr + 0.45 * np.mean(p18_lgb_list, axis=0), 1e-8, 1.0)
    ll_18 = np.log(p18)

    # Derive 3-way marginal log-odds directly from calibrated 18-class model (avoids 16:1 class imbalance of 3-class head)
    ll_m3 = marginal_logodds(ll_18, labels)
    assert np.isfinite(ll_18).all() and np.isfinite(ll_m3).all()
    return ll_18, ll_m3


def compute_hybrid_delta(zl, ll_18, labels, W, h_ref, hybrid_alpha=0.20, marg_w=1.2, marg_href=0.90, ll_m3_override=None):
    """Combine calibrated 18-class GLM logp with zero-non-GLM-noise marginal GLM log-odds."""
    tp18 = match_temperature(zl, h_ref)
    w18 = W / tp18
    if hybrid_alpha <= 0.0:
        return w18 * ll_18, {'tp18': tp18, 'w18': w18, 'tp3': None, 'w3': 0.0, 'hybrid_alpha': 0.0}
    tp3 = match_temperature(zl, marg_href)
    w3 = marg_w / tp3
    ll_m3 = ll_m3_override if ll_m3_override is not None else marginal_logodds(ll_18, labels)
    delta = (1.0 - hybrid_alpha) * w18 * ll_18 + hybrid_alpha * w3 * ll_m3
    return delta, {'tp18': tp18, 'w18': w18, 'tp3': tp3, 'w3': w3, 'hybrid_alpha': hybrid_alpha}


def main():
    ap = argparse.ArgumentParser()
    for k in ('--test-csv', '--final-logits', '--out', '--report', '--bin', '--pipeline', '--flash-segs', '--glm53-segs',
              '--model', '--work', '--outdir'):
        ap.add_argument(k, required=True)
    ap.add_argument('--deadline-mono', type=float, required=True, help='time.monotonic() by which all must be done')
    ap.add_argument('--post-logits', default='', help='optional path to save post-GLM log-probabilities')
    ap.add_argument('--pb115-dir', default='', help='optional dir with full 2699 Prefix-B 115-dim train features')
    ap.add_argument('--train-csv', default='', help='path to competition train.csv (required with --pb115-dir)')
    ap.add_argument('--hybrid-alpha', type=float, default=0.20, help='share of 3-way marginal GLM log-odds in blend')
    ap.add_argument('--w-override', type=float, default=0.0, help='if >0, overrides model["W"] for 18-class term')
    ap.add_argument('--marg-w', type=float, default=1.2, help='weight for 3-way marginal GLM log-odds term')
    ap.add_argument('--marg-href', type=float, default=0.90, help='reference entropy for 3-way marginal term')
    ap.add_argument('--pack', action='store_true')
    ap.add_argument('--ubatch-div', type=int, default=1)
    ap.add_argument('--seq-batch', type=int, default=8)
    ap.add_argument('--max-text-tokens', type=int, default=0)
    ap.add_argument('--fixed-s-flash', type=float, default=870.0)
    ap.add_argument('--row-s-flash', type=float, default=0.0141)
    ap.add_argument('--fixed-s-glm53', type=float, default=1140.0)
    ap.add_argument('--row-s-glm53', type=float, default=0.0231)
    ap.add_argument('--select-classes', default='glm-5.3,glm-5.3-flash')
    ap.add_argument('--max-cover', type=float, default=0.30)
    ap.add_argument('--min-texts', type=int, default=50)
    ap.add_argument('--reserve-s', type=float, default=180.0)
    ap.add_argument('--prefetch', action='store_true')
    ap.add_argument('--priority-order', action='store_true')
    ap.add_argument('--shrink', action='store_true')
    ap.add_argument('--max-changed', type=float, default=0.25)
    a = ap.parse_args()
    assert a.priority_order or not a.shrink, '--shrink keeps a prefix of the input: it needs --priority-order'

    t0 = time.monotonic()
    rep = {'status': 'started', 'deadline_left_s': a.deadline_mono - t0}
    out_report = Path(a.report)

    def save(**kw):
        rep.update(kw)
        out_report.write_text(json.dumps(rep, indent=1))
        print('V1', json.dumps({k: v for k, v in kw.items() if not isinstance(v, dict)}), flush=True)

    def left():
        return a.deadline_mono - time.monotonic() - a.reserve_s

    model = json.loads(Path(a.model).read_text())
    assert model['format'] == 'ntl-v1-ll-model-1'
    a.max_text_tokens = a.max_text_tokens or model['max_text_tokens']
    assert a.max_text_tokens == model['max_text_tokens'], 'the test must be cut like the train features'
    frame = pd.read_csv(a.test_csv, dtype={'id': str})
    frame['text'] = frame.text.fillna('').astype(str)
    ids = frame.id.tolist()
    with np.load(a.final_logits, allow_pickle=False) as f:
        assert f['ids'].astype(str).tolist() == ids, 'final-logits ids differ from the test order'
        labels = f['labels'].astype(str).tolist()
        z = f['logits'].astype(np.float64)
    assert sorted(labels) == sorted(model['classes']) and z.shape == (len(ids), 18) and np.isfinite(z).all()

    zl = log_softmax(z, 1)
    sel_cls = a.select_classes.split(',')
    assert all(c in labels for c in sel_cls), sel_cls
    mass = np.exp(zl[:, [labels.index(c) for c in sel_cls]]).sum(1)
    order = np.argsort(-mass, kind='stable')

    tpc = model.get('tok_per_char', 0.235)
    prefix = model.get('prefix', PREFIX)
    user_template = model.get('user_template', '')
    assert ('{user}' in prefix) == bool(user_template), 'prefix and user_template go together'
    rows_i = np.minimum(frame.text.str.len().to_numpy() * tpc * 1.05, a.max_text_tokens) + model.get('prefix_rows', 13)
    cum = np.cumsum(rows_i[order])
    est = lambda r: (a.fixed_s_flash + a.row_s_flash * r, a.fixed_s_glm53 + a.row_s_glm53 * r)
    fits = 1.1 * (a.fixed_s_flash + a.fixed_s_glm53 + (a.row_s_flash + a.row_s_glm53) * cum) <= left()
    n_sel = int(min(fits.sum(), int(a.max_cover * len(ids))))
    rows = int(cum[n_sel - 1]) if n_sel else 0
    est_f, est_g = est(rows)
    save(status='estimated', n_texts=len(ids), n_selected=n_sel, cover=n_sel / len(ids),
         mass_threshold=float(mass[order[n_sel - 1]]) if n_sel else None, est_rows=rows,
         est_rows_all=int(cum[-1]), est_flash_s=est_f, est_glm53_s=est_g, left_s=left())
    if n_sel < a.min_texts:
        save(status='fallback_s10', reason=f'only {n_sel} texts fit in the time left')
        return
    pick = (lambda n: order[:n]) if a.priority_order else (lambda n: np.sort(order[:n]))
    sel = pick(n_sel)
    sel_ids = [ids[i] for i in sel]

    Path(a.work).mkdir(parents=True, exist_ok=True)
    Path(a.outdir).mkdir(parents=True, exist_ok=True)
    times = {}
    reserve_flash = 1.05 * (a.fixed_s_glm53 + a.row_s_glm53 * cum[min(a.min_texts, n_sel) - 1])
    for tag, segs, reserve in (('flash', a.flash_segs, reserve_flash), ('glm53', a.glm53_segs, 0.0)):
        if tag == 'glm53':
            m = int(min(n_sel, (1.1 * (a.fixed_s_glm53 + a.row_s_glm53 * cum[:n_sel]) <= left()).sum()))
            if m < a.min_texts:
                save(status='fallback_s10', reason=f'after Flash only {m} texts fit for GLM-5.3', times=times)
                return
            if m < n_sel:
                save(status='glm53_shrunk', n_selected_flash=n_sel, n_selected=m, cover=m / len(ids),
                     mass_threshold=float(mass[order[m - 1]]), left_s=left())
                n_sel = m
                sel = pick(n_sel)
                sel_ids = [ids[i] for i in sel]
        budget = left() - reserve
        if budget <= 0:
            save(status='fallback_s10', reason=f'no time left for {tag}')
            return
        query = Path(a.work) / f'v1_query_{tag}.csv'
        frame.iloc[sel][['id', 'text']].to_csv(query, index=False)
        cmd = [sys.executable, a.pipeline, '--bin', a.bin, '--segs', segs, '--csv', str(query), '--out', a.outdir,
               '--tag', tag, '--work', str(Path(a.work) / 'state'), '--seq-batch', str(a.seq_batch),
               '--state-dtype', 'auto', '--max-text-tokens', str(a.max_text_tokens), '--prefix', prefix,
               '--budget-s', f'{budget:.0f}']
        if user_template:
            cmd += ['--user-template', user_template]
        if a.shrink:
            cmd += ['--shrink-min', str(a.min_texts)]
        if a.pack:
            cmd.append('--pack')
        if a.ubatch_div > 1:
            cmd += ['--ubatch-div', str(a.ubatch_div)]
        if a.prefetch:
            cmd.append('--prefetch')
            if tag == 'flash':
                cmd += ['--prefetch-after', sorted(glob.glob(a.glm53_segs))[0]]
        t = time.monotonic()
        with open(Path(a.outdir) / f'{tag}_pipeline.txt', 'w') as log:
            code = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
        times[tag] = time.monotonic() - t
        if code == 3:
            save(status='fallback_s10', reason=f'{tag} time budget exceeded', times=times)
            return
        if code != 0:
            raise RuntimeError(f'V1 {tag} pipeline failed with exit code {code}; see {tag}_pipeline.txt')
        if a.shrink:
            done = set(pd.read_csv(Path(a.outdir) / f'{tag}_features.csv', dtype={'id': str}).id)
            n_done = len(done)
            assert n_done >= a.min_texts and set(sel_ids[:n_done]) == done, f'{tag}: kept texts are not the top'
            if n_done < n_sel:
                shrinks = json.loads((Path(a.outdir) / f'{tag}_timing.json').read_text()).get('shrinks', [])
                save(**{f'{tag}_shrunk': {'from': n_sel, 'to': n_done, 'shrinks': shrinks}},
                     n_selected=n_done, cover=n_done / len(ids), mass_threshold=float(mass[order[n_done - 1]]))
                n_sel = n_done
                sel = pick(n_sel)
                sel_ids = [ids[i] for i in sel]
        save(status=f'{tag}_done', times=times, left_s=left())

    feats = {t: pd.read_csv(Path(a.outdir) / f'{t}_features.csv', dtype={'id': str}).set_index('id')
             for t in ('flash', 'glm53')}
    for t, f in feats.items():
        assert set(sel_ids) <= set(f.index), f'{t}: features missing for some texts'
        feats[t] = f.loc[sel_ids]

    ll_m3_override = None
    member_mode = 'll_model_54'
    if a.pb115_dir and a.train_csv:
        try:
            t_pb = time.monotonic()
            ll, ll_m3_override = fit_and_predict_pb115(
                a.pb115_dir, a.train_csv, feats, sel_ids,
                Path(a.outdir) / 'flash_scores.npz', Path(a.outdir) / 'glm53_scores.npz', labels,
            )
            member_mode = f'pb115_lr_lgb_direct3 ({time.monotonic() - t_pb:.1f}s)'
        except Exception as _e_pb:
            print(f'PB115 head failed, falling back to 54-dim ll_model.json: {_e_pb!r}', flush=True)
            ll = member_logp(model, feats, sel_ids)[:, [model['classes'].index(c) for c in labels]]
    else:
        ll = member_logp(model, feats, sel_ids)[:, [model['classes'].index(c) for c in labels]]

    eff_w = a.w_override if a.w_override > 0 else model['W']
    delta, cal_info = compute_hybrid_delta(
        zl, ll, labels, eff_w, model['entropy_ref'],
        hybrid_alpha=a.hybrid_alpha, marg_w=a.marg_w, marg_href=a.marg_href,
        ll_m3_override=ll_m3_override,
    )
    # Vary marginal odds only near the end of the existing likelihood queue.
    positions = np.empty(len(ids), dtype=int)
    positions[order] = np.arange(len(ids))
    fraction = positions[sel] / len(ids)
    ramp = np.clip((fraction - .30) / .10, 0., 1.)
    if np.any(ramp):
        marginal = ll_m3_override if ll_m3_override is not None else marginal_logodds(ll, labels)
        evidence_delta = cal_info['w3']*marginal - cal_info['w18']*ll
        delta += .10*ramp[:, None]*evidence_delta
    zl_post = zl.copy()
    zl_post[sel] = zl[sel] + delta
    assert np.isfinite(zl_post).all()

    before = zl.argmax(1)
    after = zl_post.argmax(1)
    changed = float((before != after).mean())
    changed_sel = float((before[sel] != after[sel]).mean())
    agrees = float((ll.argmax(1) == before[sel]).mean())
    if changed > a.max_changed:
        save(status='error_sanity', changed=changed, changed_selected=changed_sel,
             temperature=cal_info['tp18'], weight=cal_info['w18'], member_argmax_agrees_s10=agrees)
        raise RuntimeError(f'V1 blend changes {changed:.1%} of the predictions (> {a.max_changed:.0%}): not submitted')

    if a.post_logits:
        _sel_mask = np.zeros(len(ids), dtype=bool)
        _sel_mask[sel] = True
        np.savez_compressed(a.post_logits, ids=np.asarray(ids, dtype=str),
                            labels=np.asarray(labels, dtype=str), logits=zl_post.astype(np.float64),
                            sel_mask=_sel_mask)

    sub = pd.DataFrame({'id': ids, 'model': np.asarray(labels)[after]})
    assert len(sub) == len(frame) and sub.id.is_unique and sub.model.isin(labels).all()
    sub.to_parquet(a.out, index=False)
    assert pd.read_parquet(a.out).equals(sub)
    count = lambda p: {labels[i]: int(n) for i, n in zip(*np.unique(p, return_counts=True))}
    save(status='applied', member_mode=member_mode, n_blended=len(sel_ids), entropy_s10=entropy(zl),
         temperature=cal_info['tp18'], weight=cal_info['w18'], hybrid_alpha=a.hybrid_alpha,
         changed=changed, changed_selected=changed_sel, member_argmax_agrees_s10=agrees,
         counts_s10=count(before), counts_v1=count(after), times=times, total_s=time.monotonic() - t0)


if __name__ == '__main__':
    main()


# ===== CELL 29 (code) =====
if not FAST_COMMIT:
    # ---- ours, V1 setup and checks (docs/12_v1_verosimilitud_glm.md, fase 2) ----
    import base64, glob, hashlib, io, json, os, shutil, subprocess, sys, tarfile, time
    V1_PAYLOAD = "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"
    _raw = base64.b64decode(V1_PAYLOAD)
    assert hashlib.sha256(_raw).hexdigest() == "8e955eb2ef8056a6994ea6ed9ae184f33646f8f50dee037117122c62f0d52b27"
    V1_DIR = Path('/kaggle/temp/v1'); V1_DIR.mkdir(parents=True, exist_ok=True)
    tarfile.open(fileobj=io.BytesIO(_raw), mode='r:gz').extractall(V1_DIR)
    _stage_path=V1_DIR/'v1_stage.py'
    assert hashlib.sha256(_stage_path.read_bytes()).hexdigest()=='d88b0834a751770a2c250151b683701309cc66316a1b8af396e5c33e8eed5fff'
    _stage_path.write_bytes(Path('/kaggle/working/prefix_variant_stage.py').read_bytes())
    (V1_DIR / 'v1_token_features.py').write_bytes(base64.b64decode('IiIiVG9rZW4tYWxpZ25lZCBkaWZmZXJlbnRpYWwgYW5kIGhpZ2gtZW50cm9weSBsaWtlbGlob29kIGZlYXR1cmVzIGZyb20gcGFpcmVkIEdMTS01LjMtRmxhc2ggLyBHTE0tNS4zIHNjb3Jlcy4iIiIKaW1wb3J0IG51bXB5IGFzIG5wCmltcG9ydCBwYW5kYXMgYXMgcGQKCgpkZWYgX3NpbmdsZV9leHRyYShzOiBucC5uZGFycmF5LCBwcmVmaXg6IHN0cikgLT4gZGljdFtzdHIsIGZsb2F0XToKICAgIGxwID0gc1s6LCAwXS5hc3R5cGUobnAuZmxvYXQ2NCkKICAgIGggPSBzWzosIDFdLmFzdHlwZShucC5mbG9hdDY0KQogICAgbTIgPSBzWzosIDJdLmFzdHlwZShucC5mbG9hdDY0KQogICAgcmsgPSBzWzosIDNdLmFzdHlwZShucC5mbG9hdDY0KQogICAgbiA9IGxlbihscCkKICAgIGlmIG4gPT0gMDoKICAgICAgICBrZXlzID0gKAogICAgICAgICAgICAnbHBfaGVhZDMyJywgJ2xwX3RhaWwzMicsICdmZGdfaGVhZDMyJywgJ2ZkZ190YWlsMzInLAogICAgICAgICAgICAnbHBfaGlfZW50JywgJ3pfaGlfZW50JywgJ3RvcDFfaGlfZW50JywgJ2xvZ3JrX2hpX2VudCcsCiAgICAgICAgICAgICdscF9sb19lbnQnLCAnel9sb19lbnQnLCAnel9xMTAnLCAnel9xNTAnLCAnel9xOTAnLAogICAgICAgICkKICAgICAgICByZXR1cm4ge2Yne3ByZWZpeH06e2t9JzogMC4wIGZvciBrIGluIGtleXN9CgogICAgdmFyID0gbnAubWF4aW11bShtMiAtIGggKiBoLCAxZS05KQogICAgc2QgPSBucC5zcXJ0KHZhcikKICAgIHogPSAobHAgKyBoKSAvIHNkCiAgICBrMzIgPSBtaW4oMzIsIG4pCiAgICBoaSA9IGggPiAxLjUKICAgIGxvID0gfmhpCiAgICB6cSA9IG5wLnF1YW50aWxlKHosIFswLjEwLCAwLjUwLCAwLjkwXSkKCiAgICBkZWYgX20oYXJyLCBtYXNrLCBmYWxsYmFjayk6CiAgICAgICAgcmV0dXJuIGZsb2F0KGFyclttYXNrXS5tZWFuKCkpIGlmIG1hc2suYW55KCkgZWxzZSBmbG9hdChmYWxsYmFjaykKCiAgICByZXR1cm4gewogICAgICAgIGYne3ByZWZpeH06bHBfaGVhZDMyJzogZmxvYXQobHBbOmszMl0ubWVhbigpKSwKICAgICAgICBmJ3twcmVmaXh9OmxwX3RhaWwzMic6IGZsb2F0KGxwWy1rMzI6XS5tZWFuKCkpLAogICAgICAgIGYne3ByZWZpeH06ZmRnX2hlYWQzMic6IGZsb2F0KChscFs6azMyXSArIGhbOmszMl0pLnN1bSgpIC8gbnAuc3FydCh2YXJbOmszMl0uc3VtKCkpKSwKICAgICAgICBmJ3twcmVmaXh9OmZkZ190YWlsMzInOiBmbG9hdCgobHBbLWszMjpdICsgaFstazMyOl0pLnN1bSgpIC8gbnAuc3FydCh2YXJbLWszMjpdLnN1bSgpKSksCiAgICAgICAgZid7cHJlZml4fTpscF9oaV9lbnQnOiBfbShscCwgaGksIGxwLm1lYW4oKSksCiAgICAgICAgZid7cHJlZml4fTp6X2hpX2VudCc6IF9tKHosIGhpLCB6Lm1lYW4oKSksCiAgICAgICAgZid7cHJlZml4fTp0b3AxX2hpX2VudCc6IF9tKChyayA9PSAwKS5hc3R5cGUobnAuZmxvYXQ2NCksIGhpLCAocmsgPT0gMCkubWVhbigpKSwKICAgICAgICBmJ3twcmVmaXh9OmxvZ3JrX2hpX2VudCc6IF9tKG5wLmxvZzFwKHJrKSwgaGksIG5wLmxvZzFwKHJrKS5tZWFuKCkpLAogICAgICAgIGYne3ByZWZpeH06bHBfbG9fZW50JzogX20obHAsIGxvLCBscC5tZWFuKCkpLAogICAgICAgIGYne3ByZWZpeH06el9sb19lbnQnOiBfbSh6LCBsbywgei5tZWFuKCkpLAogICAgICAgIGYne3ByZWZpeH06el9xMTAnOiBmbG9hdCh6cVswXSksCiAgICAgICAgZid7cHJlZml4fTp6X3E1MCc6IGZsb2F0KHpxWzFdKSwKICAgICAgICBmJ3twcmVmaXh9OnpfcTkwJzogZmxvYXQoenFbMl0pLAogICAgfQoKCmRlZiBfcGFpcmVkX3Rva2VuX2ZlYXR1cmVzKHNmOiBucC5uZGFycmF5LCBzZzogbnAubmRhcnJheSkgLT4gZGljdFtzdHIsIGZsb2F0XToKICAgIG4gPSBtaW4obGVuKHNmKSwgbGVuKHNnKSkKICAgIGlmIG4gPT0gMDoKICAgICAgICBrZXlzID0gKAogICAgICAgICAgICAnZGxwX21lYW4nLCAnZGxwX3N0ZCcsICdkbHBfdHN0YXQnLCAnZGxwX3BvcycsICdkbHBfYmlnX3BvcycsICdkbHBfYmlnX25lZycsCiAgICAgICAgICAgICdkbHBfcTEwJywgJ2RscF9xMjUnLCAnZGxwX3E1MCcsICdkbHBfcTc1JywgJ2RscF9xOTAnLAogICAgICAgICAgICAnZGxwX2ZpcnN0JywgJ2RscF9zZWNvbmQnLCAnZGxwX2hlYWQzMicsICdkbHBfdGFpbDMyJywKICAgICAgICAgICAgJ2V4Y2xfdDFfZicsICdleGNsX3QxX2cnLCAnYm90aF90MScsICdleGNsX3QxX2RpZmYnLAogICAgICAgICAgICAnZXhjbF90NV9mJywgJ2V4Y2xfdDVfZycsICdleGNsX3Q1X2RpZmYnLAogICAgICAgICAgICAnZGxya19tZWFuJywgJ2Rscmtfc3RkJywgJ2RscmtfdHN0YXQnLAogICAgICAgICAgICAnZHpfbWVhbicsICdkel9zdGQnLCAnZHpfdHN0YXQnLCAnZHpfcG9zJywKICAgICAgICAgICAgJ2RlbnRfbWVhbicsICdkZW50X3N0ZCcsICdkZW50X3BvcycsCiAgICAgICAgICAgICdkbHBfaGlfZW50JywgJ2RscF9oaV9lbnRfcG9zJywgJ2R6X2hpX2VudCcsCiAgICAgICAgKQogICAgICAgIHJldHVybiB7ZidwOntrfSc6IDAuMCBmb3IgayBpbiBrZXlzfQoKICAgIHNmLCBzZyA9IHNmWzpuXSwgc2dbOm5dCiAgICBscGYsIGhmLCBtMmYsIHJrZiA9IHNmWzosIDBdLmFzdHlwZShucC5mbG9hdDY0KSwgc2ZbOiwgMV0uYXN0eXBlKG5wLmZsb2F0NjQpLCBzZls6LCAyXS5hc3R5cGUobnAuZmxvYXQ2NCksIHNmWzosIDNdLmFzdHlwZShucC5mbG9hdDY0KQogICAgbHBnLCBoZywgbTJnLCBya2cgPSBzZ1s6LCAwXS5hc3R5cGUobnAuZmxvYXQ2NCksIHNnWzosIDFdLmFzdHlwZShucC5mbG9hdDY0KSwgc2dbOiwgMl0uYXN0eXBlKG5wLmZsb2F0NjQpLCBzZ1s6LCAzXS5hc3R5cGUobnAuZmxvYXQ2NCkKCiAgICB6ZiA9IChscGYgKyBoZikgLyBucC5zcXJ0KG5wLm1heGltdW0obTJmIC0gaGYgKiBoZiwgMWUtOSkpCiAgICB6ZyA9IChscGcgKyBoZykgLyBucC5zcXJ0KG5wLm1heGltdW0obTJnIC0gaGcgKiBoZywgMWUtOSkpCgogICAgZGxwID0gbHBmIC0gbHBnCiAgICBkbHJrID0gbnAubG9nMXAocmtmKSAtIG5wLmxvZzFwKHJrZykKICAgIGR6ID0gemYgLSB6ZwogICAgZGVudCA9IGhmIC0gaGcKCiAgICBzcW4gPSBucC5zcXJ0KGZsb2F0KG4pKQogICAgZHEgPSBucC5xdWFudGlsZShkbHAsIFswLjEwLCAwLjI1LCAwLjUwLCAwLjc1LCAwLjkwXSkKICAgIGhhbGYgPSBtYXgobiAvLyAyLCAxKQogICAgazMyID0gbWluKDMyLCBuKQogICAgaGkgPSAoMC41ICogKGhmICsgaGcpKSA+IDEuNQoKICAgIGV4X3QxX2YgPSBmbG9hdCgoKHJrZiA9PSAwKSAmIChya2cgPiAwKSkubWVhbigpKQogICAgZXhfdDFfZyA9IGZsb2F0KCgocmtnID09IDApICYgKHJrZiA+IDApKS5tZWFuKCkpCiAgICBleF90NV9mID0gZmxvYXQoKChya2YgPCA1KSAmIChya2cgPj0gNSkpLm1lYW4oKSkKICAgIGV4X3Q1X2cgPSBmbG9hdCgoKHJrZyA8IDUpICYgKHJrZiA+PSA1KSkubWVhbigpKQoKICAgIHJldHVybiB7CiAgICAgICAgJ3A6ZGxwX21lYW4nOiBmbG9hdChkbHAubWVhbigpKSwKICAgICAgICAncDpkbHBfc3RkJzogZmxvYXQoZGxwLnN0ZCgpKSwKICAgICAgICAncDpkbHBfdHN0YXQnOiBmbG9hdChkbHAubWVhbigpICogc3FuIC8gKGRscC5zdGQoKSArIDFlLTYpKSwKICAgICAgICAncDpkbHBfcG9zJzogZmxvYXQoKGRscCA+IDAuMCkubWVhbigpKSwKICAgICAgICAncDpkbHBfYmlnX3Bvcyc6IGZsb2F0KChkbHAgPiAxLjApLm1lYW4oKSksCiAgICAgICAgJ3A6ZGxwX2JpZ19uZWcnOiBmbG9hdCgoZGxwIDwgLTEuMCkubWVhbigpKSwKICAgICAgICAncDpkbHBfcTEwJzogZmxvYXQoZHFbMF0pLAogICAgICAgICdwOmRscF9xMjUnOiBmbG9hdChkcVsxXSksCiAgICAgICAgJ3A6ZGxwX3E1MCc6IGZsb2F0KGRxWzJdKSwKICAgICAgICAncDpkbHBfcTc1JzogZmxvYXQoZHFbM10pLAogICAgICAgICdwOmRscF9xOTAnOiBmbG9hdChkcVs0XSksCiAgICAgICAgJ3A6ZGxwX2ZpcnN0JzogZmxvYXQoZGxwWzpoYWxmXS5tZWFuKCkpLAogICAgICAgICdwOmRscF9zZWNvbmQnOiBmbG9hdChkbHBbaGFsZjpdLm1lYW4oKSkgaWYgbiA+IGhhbGYgZWxzZSBmbG9hdChkbHAubWVhbigpKSwKICAgICAgICAncDpkbHBfaGVhZDMyJzogZmxvYXQoZGxwWzprMzJdLm1lYW4oKSksCiAgICAgICAgJ3A6ZGxwX3RhaWwzMic6IGZsb2F0KGRscFstazMyOl0ubWVhbigpKSwKICAgICAgICAncDpleGNsX3QxX2YnOiBleF90MV9mLAogICAgICAgICdwOmV4Y2xfdDFfZyc6IGV4X3QxX2csCiAgICAgICAgJ3A6Ym90aF90MSc6IGZsb2F0KCgocmtmID09IDApICYgKHJrZyA9PSAwKSkubWVhbigpKSwKICAgICAgICAncDpleGNsX3QxX2RpZmYnOiBleF90MV9mIC0gZXhfdDFfZywKICAgICAgICAncDpleGNsX3Q1X2YnOiBleF90NV9mLAogICAgICAgICdwOmV4Y2xfdDVfZyc6IGV4X3Q1X2csCiAgICAgICAgJ3A6ZXhjbF90NV9kaWZmJzogZXhfdDVfZiAtIGV4X3Q1X2csCiAgICAgICAgJ3A6ZGxya19tZWFuJzogZmxvYXQoZGxyay5tZWFuKCkpLAogICAgICAgICdwOmRscmtfc3RkJzogZmxvYXQoZGxyay5zdGQoKSksCiAgICAgICAgJ3A6ZGxya190c3RhdCc6IGZsb2F0KGRscmsubWVhbigpICogc3FuIC8gKGRscmsuc3RkKCkgKyAxZS02KSksCiAgICAgICAgJ3A6ZHpfbWVhbic6IGZsb2F0KGR6Lm1lYW4oKSksCiAgICAgICAgJ3A6ZHpfc3RkJzogZmxvYXQoZHouc3RkKCkpLAogICAgICAgICdwOmR6X3RzdGF0JzogZmxvYXQoZHoubWVhbigpICogc3FuIC8gKGR6LnN0ZCgpICsgMWUtNikpLAogICAgICAgICdwOmR6X3Bvcyc6IGZsb2F0KChkeiA+IDAuMCkubWVhbigpKSwKICAgICAgICAncDpkZW50X21lYW4nOiBmbG9hdChkZW50Lm1lYW4oKSksCiAgICAgICAgJ3A6ZGVudF9zdGQnOiBmbG9hdChkZW50LnN0ZCgpKSwKICAgICAgICAncDpkZW50X3Bvcyc6IGZsb2F0KChkZW50ID4gMC4wKS5tZWFuKCkpLAogICAgICAgICdwOmRscF9oaV9lbnQnOiBmbG9hdChkbHBbaGldLm1lYW4oKSkgaWYgaGkuYW55KCkgZWxzZSBmbG9hdChkbHAubWVhbigpKSwKICAgICAgICAncDpkbHBfaGlfZW50X3Bvcyc6IGZsb2F0KChkbHBbaGldID4gMC4wKS5tZWFuKCkpIGlmIGhpLmFueSgpIGVsc2UgZmxvYXQoKGRscCA+IDAuMCkubWVhbigpKSwKICAgICAgICAncDpkel9oaV9lbnQnOiBmbG9hdChkeltoaV0ubWVhbigpKSBpZiBoaS5hbnkoKSBlbHNlIGZsb2F0KGR6Lm1lYW4oKSksCiAgICB9CgoKZGVmIGV4dHJhY3RfcGFpcmVkX3Njb3JlX2ZlYXR1cmVzKGZsYXNoX25wel9wYXRoLCBnbG01M19ucHpfcGF0aCkgLT4gcGQuRGF0YUZyYW1lOgogICAgIiIiQnVpbGQgRGF0YUZyYW1lIGluZGV4ZWQgYnkgc3RyaW5nIGlkIGNvbnRhaW5pbmcgZXh0cmEgc2luZ2xlLW1vZGVsIGFuZCB0b2tlbi1hbGlnbmVkIHBhaXJlZCBmZWF0dXJlcy4iIiIKICAgIHdpdGggbnAubG9hZChmbGFzaF9ucHpfcGF0aCwgYWxsb3dfcGlja2xlPVRydWUpIGFzIGZ6LCBucC5sb2FkKGdsbTUzX25wel9wYXRoLCBhbGxvd19waWNrbGU9VHJ1ZSkgYXMgZ3o6CiAgICAgICAgZl9pZHMgPSBmelsnaWRzJ10uYXN0eXBlKHN0cikudG9saXN0KCkKICAgICAgICBnX2lkcyA9IGd6WydpZHMnXS5hc3R5cGUoc3RyKS50b2xpc3QoKQogICAgICAgIGZfb2ZmID0gZnpbJ29mZnNldHMnXQogICAgICAgIGdfb2ZmID0gZ3pbJ29mZnNldHMnXQogICAgICAgIGZfc2MgPSBmelsnc2NvcmVzJ10KICAgICAgICBnX3NjID0gZ3pbJ3Njb3JlcyddCgogICAgZ19wb3MgPSB7dGlkOiBpZHggZm9yIGlkeCwgdGlkIGluIGVudW1lcmF0ZShnX2lkcyl9CiAgICBjb21tb25faWRzID0gW3RpZCBmb3IgdGlkIGluIGZfaWRzIGlmIHRpZCBpbiBnX3Bvc10KICAgIGZfcG9zID0ge3RpZDogaWR4IGZvciBpZHgsIHRpZCBpbiBlbnVtZXJhdGUoZl9pZHMpfQoKICAgIHJvd3MgPSBbXQogICAgZm9yIHRpZCBpbiBjb21tb25faWRzOgogICAgICAgIGZpID0gZl9wb3NbdGlkXQogICAgICAgIGdpID0gZ19wb3NbdGlkXQogICAgICAgIHNmID0gZl9zY1tmX29mZltmaV06Zl9vZmZbZmkgKyAxXV0KICAgICAgICBzZyA9IGdfc2NbZ19vZmZbZ2ldOmdfb2ZmW2dpICsgMV1dCiAgICAgICAgcm93ID0geydpZCc6IHRpZH0KICAgICAgICByb3cudXBkYXRlKF9zaW5nbGVfZXh0cmEoc2YsICdmbGFzaCcpKQogICAgICAgIHJvdy51cGRhdGUoX3NpbmdsZV9leHRyYShzZywgJ2dsbTUzJykpCiAgICAgICAgcm93LnVwZGF0ZShfcGFpcmVkX3Rva2VuX2ZlYXR1cmVzKHNmLCBzZykpCiAgICAgICAgcm93cy5hcHBlbmQocm93KQoKICAgIGRmID0gcGQuRGF0YUZyYW1lKHJvd3MpLnNldF9pbmRleCgnaWQnKQogICAgYXNzZXJ0IG5wLmlzZmluaXRlKGRmLnRvX251bXB5KG5wLmZsb2F0NjQpKS5hbGwoKSwgJ05vbi1maW5pdGUgcGFpcmVkIHRva2VuIGZlYXR1cmVzJwogICAgcmV0dXJuIGRmCg=='))
    V1_OUT = Path('/kaggle/working/v1'); V1_OUT.mkdir(parents=True, exist_ok=True)
    
    def _sha(p):
        h = hashlib.sha256()
        with open(p, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
        return h.hexdigest()
    
    # binaries: the ntl-bin/ folder of the attached ntl-glm-prefix-ab output (S14), exactly this build
    # plus its CUDA 13 runtime (ntl-bin/lib): this image (S10's, pinned) only has the CUDA 12.8 toolkit
    _cands = sorted(glob.glob('/kaggle/input/**/ntl-bin/ntl-segrun', recursive=True), key=lambda _p, _m={"glm53-iq3xxs-segs-a-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror": "/kaggle/input/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror", "ntl-olmo2-native24-final-inference-assets": "/kaggle/input/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets", "ntl-spectral-style-heads-paired-4404": "/kaggle/input/datasets/kirilltym/ntl-spectral-style-heads-paired-4404", "nlm-enc-v5": "/kaggle/input/datasets/dhruvtibarewal/nlm-enc-v5", "qwen35-9b-safetensors": "/kaggle/input/datasets/bbucxi/qwen35-9b-safetensors", "ntl-glm-likelihood-train": "/kaggle/input/notebooks/estopadilla/ntl-glm-likelihood-train"}: next((_m[_s] + _p[len(_s) + 14:] for _s in _m if _p.startswith("/kaggle/input/" + _s + "/")), _p))
    _ok = [p for p in _cands if _sha(p) == "a9e071e1529b46f2c79b11a1c0466a83e897bfd01bd0d3fc28f3a859626f25b0" and Path(p).with_name('lib').joinpath('libcublasLt.so.13').exists()]
    assert _ok, f'V1: no ntl-segrun with the expected sha256 and a lib/ folder among {_cands}'
    V1_BIN = Path('/kaggle/temp/v1-bin'); V1_BIN.mkdir(exist_ok=True)
    shutil.copy(_ok[0], V1_BIN / 'ntl-segrun'); os.chmod(V1_BIN / 'ntl-segrun', 0o755)
    V1_LIB = Path(_ok[0]).with_name('lib')
    # only for the V1 processes (S10's torch keeps its own CUDA 12.8 libraries); LD_LIBRARY_PATH wins over the RUNPATH
    V1_ENV = dict(os.environ, LD_LIBRARY_PATH=str(V1_LIB) + ':' + os.environ.get('LD_LIBRARY_PATH', ''))
    
    # segments of the two models (public layer-segment GGUFs), one folder of links per model
    def _segs(pattern, n, name):
        seen = {}
        for p in sorted(glob.glob('/kaggle/input/**/' + pattern, recursive=True), key=lambda _p, _m={"glm53-iq3xxs-segs-a-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror", "glm53-iq3xxs-segs-b-mirror": "/kaggle/input/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror", "glm53-flash-iq3xxs-segs-mirror": "/kaggle/input/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror", "ntl-olmo2-native24-final-inference-assets": "/kaggle/input/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets", "ntl-spectral-style-heads-paired-4404": "/kaggle/input/datasets/kirilltym/ntl-spectral-style-heads-paired-4404", "nlm-enc-v5": "/kaggle/input/datasets/dhruvtibarewal/nlm-enc-v5", "qwen35-9b-safetensors": "/kaggle/input/datasets/bbucxi/qwen35-9b-safetensors", "ntl-glm-likelihood-train": "/kaggle/input/notebooks/estopadilla/ntl-glm-likelihood-train"}: next((_m[_s] + _p[len(_s) + 14:] for _s in _m if _p.startswith("/kaggle/input/" + _s + "/")), _p)):
            seen.setdefault(os.path.basename(p), p)
        assert len(seen) == n, f'V1: {len(seen)} {name} segments, expected {n}'
        d = Path(f'/kaggle/temp/v1-segs-{name}'); d.mkdir(exist_ok=True)
        for b, p in seen.items():
            if not (d / b).exists(): (d / b).symlink_to(p)
        return d
    V1_FLASH = _segs('flash_iq3xxs-seg*-of-06-*.gguf', 6, 'flash')
    V1_GLM53 = _segs('glm53_iq3xxs-seg*-of-19-*.gguf', 19, 'glm53')
    
    # checks before S10 runs, so a broken V1 fails in minutes: tokenize always (loads the CUDA libraries),
    # and in a commit or a rehearsal a GPU smoke test (Flash segment 0 on 3 rows: model load, one decode)
    if V1_ENABLED:
        sys.path.insert(0, str(V1_DIR)); import segio
        _t = pd.read_csv(V1_TEST_CSV, dtype={'id': str}).head(3)
        segio.write_texts('/kaggle/temp/v1_smoke_texts.bin', _t.text.fillna('').astype(str).tolist())
        _seg0 = sorted(V1_FLASH.glob('*.gguf'))[0]
        _r = subprocess.run(f'{V1_BIN}/ntl-segrun tokenize --model {_seg0} --texts /kaggle/temp/v1_smoke_texts.bin --out /kaggle/temp/v1_smoke_tok.bin '
                            f'--max-text-tokens 160 --prefix "[gMASK]<sop><|system|>Reasoning Effort: Max<|user|><|assistant|><think></think>"' +
                            ('' if V1_RERUN else f' && {V1_BIN}/ntl-segrun run --model {_seg0} --tokens /kaggle/temp/v1_smoke_tok.bin --out /kaggle/temp/v1_smoke_state.bin '
                            f'--state-dtype f32 --seq-batch 8 --split-mid'), shell=True, capture_output=True, text=True, env=V1_ENV)
        (V1_OUT / 'smoke.log').write_text(_r.stdout + _r.stderr)
        print('\n'.join(l for l in (_r.stdout + _r.stderr).splitlines() if l.startswith('ntl-segrun')), flush=True)
        assert _r.returncode == 0 and (V1_RERUN or 'state max |x|' in _r.stderr), 'V1 smoke test failed, see /kaggle/working/v1/smoke.log'
        print('V1 checks OK: binary sha256 + CUDA libraries, 6 + 19 segments,', 'tokenizer' if V1_RERUN else 'GPU smoke test', flush=True)

# ===== CELL 30 (code) =====
if not FAST_COMMIT:
    # ---- ours, V1 stage: likelihood of the test, blended into the S10 log-probs ----
    if V1_ENABLED and not FAST_COMMIT:
        _s10_s = time.time() - NB_T0
        _deadline = time.monotonic() + (NB_T0 + V1_DEADLINE_H * 3600 - time.time())
        _cmd = [sys.executable, str(V1_DIR / 'v1_stage.py'), '--test-csv', V1_TEST_CSV,
                '--final-logits', FINAL_LOGITS, '--post-logits', '/kaggle/temp/prefix-votes.npz', '--pb115-dir', PB115_DIR, '--train-csv', os.path.join(DATA, 'train.csv'), '--hybrid-alpha', '0.50', '--max-cover', '0.40',   # ours (this notebook): alpha 0.50 (was 0.35); the ramp adds 0.10 at the tail
                 '--out', OUT,
                '--report', str(V1_OUT / 'report.json'), '--bin', str(V1_BIN), '--pipeline', str(V1_DIR / 'run_pipeline.py'),
                '--flash-segs', str(V1_FLASH / '*.gguf'), '--glm53-segs', str(V1_GLM53 / '*.gguf'),
                '--model', str(V1_DIR / 'll_model.json'), '--work', '/kaggle/temp/v1-work', '--outdir', str(V1_OUT),
                '--deadline-mono', repr(_deadline), '--seq-batch', str(V1_SEQ_BATCH), '--ubatch-div', str(V1_UBATCH_DIV)]
        _cmd += ['--pack'] if V1_PACK else []
        _cmd += ['--priority-order', '--shrink'] if V1_ROBUST else []
        _cmd += ['--prefetch'] if V1_PREFETCH else []
        for _k, _v in V1_COST.items():
            _cmd += ['--' + _k.replace('_', '-'), repr(_v)]
        if V1_REHEARSAL:
            shutil.copy(OUT, V1_OUT / 'stack_submission.parquet'); shutil.copy(FINAL_LOGITS, V1_OUT / 'final-logits.npz')
        _code = subprocess.call(_cmd, env=V1_ENV)
        if V1_REHEARSAL:
            shutil.copy(OUT, V1_OUT / 'v1_submission.parquet')
        _rep = json.loads((V1_OUT / 'report.json').read_text()) if (V1_OUT / 'report.json').exists() else {}
        _rep['s10_s'] = _s10_s
        (V1_OUT / 'report.json').write_text(json.dumps(_rep, indent=1))
        print(json.dumps(_rep, indent=1), flush=True)
        assert _code == 0, f'V1 stage failed (exit code {_code}), see /kaggle/working/v1/'
        _final = pd.read_parquet(OUT)
        assert _final.columns.tolist() == ['id', 'model'], _final.columns.tolist()
        assert _final.id.tolist() == pd.read_csv(V1_TEST_CSV, dtype={'id': str}).id.tolist()
    if V1_ENABLED and FAST_COMMIT:
        sys.path.insert(0, str(V1_DIR))
        import v1_stage as _v1s
        _mdl = json.loads((V1_DIR / 'll_model.json').read_text())
        _rng = np.random.default_rng(7)
        _pb_tmp = Path('/kaggle/temp/v1-pb115-smoke'); _pb_tmp.mkdir(parents=True, exist_ok=True)
        _pf = pd.read_csv(os.path.join(PB115_DIR, 'flash_features.csv'), dtype={'id': str}).head(5)
        _pg = pd.read_csv(os.path.join(PB115_DIR, 'glm53_features.csv'), dtype={'id': str}).head(5)
        _sids = _pf['id'].tolist()
        _sc = np.column_stack([-np.abs(_rng.normal(size=100)), np.abs(_rng.normal(size=100)) + 1.0, np.abs(_rng.normal(size=100)) + 5.0, _rng.integers(0, 20, size=100).astype(np.float32)]).astype(np.float32)
        _off = np.array([0, 20, 40, 60, 80, 100], dtype=np.int64)
        np.savez(_pb_tmp / 'flash_scores.npz', ids=np.asarray(_sids, dtype='U'), offsets=_off, scores=_sc)
        np.savez(_pb_tmp / 'glm53_scores.npz', ids=np.asarray(_sids, dtype='U'), offsets=_off, scores=_sc * 0.95)
        _ll_pb, _m3_pb = _v1s.fit_and_predict_pb115(PB115_DIR, os.path.join(DATA, 'train.csv'), {'flash': _pf.set_index('id'), 'glm53': _pg.set_index('id')}, _sids, _pb_tmp / 'flash_scores.npz', _pb_tmp / 'glm53_scores.npz', _mdl['classes'])
        _z0 = _v1s.log_softmax(_rng.normal(size=(16, 18)), 1)
        _d0, _ci = _v1s.compute_hybrid_delta(_z0, _ll_pb, _mdl['classes'], _mdl['W'], _mdl['entropy_ref'], hybrid_alpha=0.35, ll_m3_override=_m3_pb)
        assert _d0.shape == (5, 18) and np.isfinite(_d0).all()
        print('PB115 0.719-base end-to-end smoke ok', _ll_pb.shape, _ci, flush=True)
    display(pd.read_parquet(OUT).head())


# ===== CELL 31 (code) =====
%%writefile prefix_decisions.py
"""Decision rules for the two variants which use the selected rows' likelihood."""
import numpy as np

def fable_return(base, post, labels):
    glm = [labels.index("glm-5.3"), labels.index("glm-5.3-flash")]
    return np.isin(base.argmax(1), glm) & (~np.isin(post.argmax(1), glm))

def sibling_agreement(base, post, refined, labels, style_winners):
    # The likelihood winner must also be the style head's top sibling.
    original, vote = base.argmax(1), post.argmax(1)
    family = np.asarray([s.split('-')[0] for s in labels])
    top = np.argsort(refined,axis=1)[:,-2:]
    runner, winner = top[:,0], top[:,1]
    row = np.arange(len(base))
    close = refined[row,winner] - refined[row,runner] <= np.log(2.)
    return ((original != vote) & (vote == runner) & (family[vote] == family[winner])
            & np.isin(family[vote], ['claude','gpt','gemini']) & close
            & (style_winners[row,vote] == vote))


# ===== CELL 32 (code) =====
if not FAST_COMMIT:
    # ============================================================
    # 🏆 13. APEX GRANDMASTER V2: SIBLING RESIDUAL & TYPOGRAPHIC INVARIANTS
    # ============================================================
    if not FAST_COMMIT and os.path.exists(OUT):
        try:
            print('Starting Apex Grandmaster V2 Post-Processing Stage...', flush=True)
            from pngy_residual import Residual
            query_df = pd.read_csv(V1_TEST_CSV, dtype={'id': str})
            train_df = pd.read_csv(os.path.join(DATA, 'train.csv'))
            labels = sorted(train_df.model.unique())
    
            if os.path.exists(FINAL_LOGITS):
                z_raw = np.load(FINAL_LOGITS)
                key = 'logits' if 'logits' in z_raw else 'logp' if 'logp' in z_raw else list(z_raw.keys())[0]
                base_lp = np.asarray(z_raw[key], dtype=np.float64)
                if 'labels' in z_raw:
                    z_labels = list(z_raw['labels'])
                    base_lp = base_lp[:, [z_labels.index(l) for l in labels]]
            else:
                base_lp = np.log(1.0 / 18.0 * np.ones((len(query_df), 18)))
    
            # Fit and predict mass-preserving sibling residual
            post_model = Residual(labels).fit(train_df.text.fillna('').astype(str), train_df.model)
            refined_lp = post_model.predict_log_probability(base_lp, query_df.text.fillna('').astype(str))
            refined_preds = np.asarray(labels)[refined_lp.argmax(1)]
    
            current_sub = pd.read_parquet(OUT)
            current_preds = current_sub.model.values.copy()
    
            # Update non-GLM predictions:
            # GLM-5.3 and GLM-5.3-Flash were scored by V1 Causal LM Perplexity (Top accuracy on GLM).
            # For non-GLM predictions, apply refined_preds (sibling disambiguation for Claude, GPT, Gemini)
            _v1_glm_mask = np.isin(current_preds, ['glm-5.3', 'glm-5.3-flash'])
            _protect = np.zeros(len(query_df),dtype=bool)
            _report = json.loads((V1_OUT/'report.json').read_text()) if (V1_OUT/'report.json').is_file() else {}
            if _report.get('status') == 'applied':
                with np.load('/kaggle/temp/prefix-votes.npz',allow_pickle=False) as _v:
                    assert _v['ids'].tolist()==query_df.id.astype(str).tolist()==current_sub.id.astype(str).tolist()
                    assert set(_v['labels'].tolist())==set(labels)
                    _post=_v['logits'][:,[_v['labels'].tolist().index(c) for c in labels]]
                assert np.array_equal(np.asarray(labels)[_post.argmax(1)],current_preds)
                from prefix_decisions import fable_return
                _protect = fable_return(base_lp,_post,labels)
                # ours (this notebook): ranjeet258's sibling odds on this 40 % coverage; any problem keeps the answers as they were
                _before_sib = refined_preds.copy()
                try:
                    delta = _post - base_lp
                    adjusted = refined_lp.copy()
                    for prefix in ('claude-', 'gpt-', 'gemini-'):
                        group = np.flatnonzero([l.startswith(prefix) for l in labels])
                        within = delta[:, group]
                        adjusted[:, group] += .55*np.clip(within-within.mean(axis=1,keepdims=True),-3.,3.)
                    win = refined_lp.argmax(1)
                    other = adjusted.argmax(1)
                    family = np.asarray([l.split('-')[0] for l in labels])
                    top = np.sort(refined_lp,axis=1)
                    keep = (family[win]==family[other]) & ((top[:,-1]-top[:,-2])<.8)
                    refined_preds[keep] = np.asarray(labels)[other[keep]]
                    print('sibling odds: answers changed', int((refined_preds != _before_sib).sum()), flush=True)
                except Exception as _e_sib:
                    refined_preds = _before_sib
                    print('sibling odds left out:', repr(_e_sib), flush=True)
            _v1_glm_mask |= _protect
            print("Additional protected decisions",int(_protect.sum()))
            _sibling_updated = 0
            for _i in range(len(query_df)):
                if not _v1_glm_mask[_i]:
                    if current_preds[_i] != refined_preds[_i]:
                        current_preds[_i] = refined_preds[_i]
                        _sibling_updated += 1
            print(f'Applied mass-preserving sibling updates to {_sibling_updated} non-GLM predictions', flush=True)
    
            # Probabilities for typographic invariant filtering
            P_final = np.exp(refined_lp - refined_lp.max(1, keepdims=True))
            P_final /= P_final.sum(1, keepdims=True)
            if _report.get('status') == 'applied':
                _pp = np.exp(_post - _post.max(1, keepdims=True))
                _pp /= _pp.sum(1, keepdims=True)
                with np.load('/kaggle/temp/prefix-votes.npz', allow_pickle=False) as _v_p:
                    _v1_sel_mask = _v_p['sel_mask'] if 'sel_mask' in _v_p else ~np.isclose(_post, base_lp, atol=1e-5).all(axis=1)
                if _v1_sel_mask.any():
                    P_final[_v1_sel_mask] = _pp[_v1_sel_mask]
                    print(f'Aligned typographic filter probabilities with V1 posterior on {_v1_sel_mask.sum()} texts', flush=True)
    
            _typo_fixed = 0
            _SPACED_ALLOWED = {'claude-opus-4-6', 'claude-opus-5', 'glm-5.3', 'glm-5.3-flash'}
            _SPACED_FORBIDDEN = np.array([l not in _SPACED_ALLOWED for l in labels])
            _NO_CURLY = np.array([l.startswith('claude-') or l.startswith('glm-') for l in labels])
            _NO_GEMINI = np.array([l.startswith('gemini-') for l in labels])
    
            for _i, _t in enumerate(query_df.text.fillna('').astype(str)):
                _has_spaced = ' — ' in _t
                _has_curly = any(c in _t for c in ('’', '‘', '“', '”'))
                _has_em = '—' in _t
                _violates = (
                    (_has_spaced and current_preds[_i] not in _SPACED_ALLOWED)
                    or (_has_curly and (current_preds[_i].startswith('claude-') or current_preds[_i].startswith('glm-')))
                    or (_has_em and current_preds[_i].startswith('gemini-'))
                )
                if not _violates:
                    continue
                # Mask all triggered invariants jointly so fixing one never flips into another violation.
                _masked = P_final[_i].copy()
                if _has_spaced:
                    _masked[_SPACED_FORBIDDEN] = 0.0
                if _has_curly:
                    _masked[_NO_CURLY] = 0.0
                if _has_em:
                    _masked[_NO_GEMINI] = 0.0
                if _masked.sum() > 0:
                    P_final[_i] = _masked / _masked.sum()
                    current_preds[_i] = labels[P_final[_i].argmax()]
                    _typo_fixed += 1
                else:
                    if _has_spaced and current_preds[_i] not in _SPACED_ALLOWED:
                        P_final[_i, _SPACED_FORBIDDEN] = 0.0
                    elif _has_curly and (current_preds[_i].startswith('claude-') or current_preds[_i].startswith('glm-')):
                        P_final[_i, _NO_CURLY] = 0.0
                    elif _has_em and current_preds[_i].startswith('gemini-'):
                        P_final[_i, _NO_GEMINI] = 0.0
                    if P_final[_i].sum() > 0:
                        P_final[_i] /= P_final[_i].sum()
                        current_preds[_i] = labels[P_final[_i].argmax()]
                        _typo_fixed += 1
    
            current_sub['model'] = current_preds
            assert current_sub['model'].isin(labels).all() and len(current_sub) == len(query_df)
            current_sub.to_parquet(OUT, index=False)
            print(f'V2 Post-Processing Complete: corrected {_typo_fixed} invariant violations', flush=True)
            print(current_sub.model.value_counts().to_string(), flush=True)
        except Exception as _e_v2:
            raise
    


# ===== CELL 33 (code) =====
# Verify a real predictions file on Kaggle's visible sample.
if FAST_COMMIT:
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.svm import LinearSVC
    _official = pd.read_csv(Path(DATA) / 'train.csv')
    _sample = pd.read_csv(V1_TEST_CSV, dtype={'id':str})
    _tf = TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2,max_features=24000,sublinear_tf=True)
    _cpu = LinearSVC(C=1,random_state=113).fit(_tf.fit_transform(_official.text.fillna('')),_official.model)
    _labels = _cpu.predict(_tf.transform(_sample.text.fillna('')))
    pd.DataFrame({'id':_sample.id,'model':_labels}).to_parquet(OUT,index=False)


# ===== CELL 34 (code) =====
# Audit the ID order and the artifact that Kaggle scores.
from pathlib import Path
import hashlib,json,pandas as pd
artifact=Path(OUT)
frame=pd.read_parquet(artifact)
assert frame.columns.tolist()==['id','model'] and frame.id.is_unique
assert frame.id.astype(str).tolist()==pd.read_csv(V1_TEST_CSV,dtype={'id':str}).id.tolist()
assert frame.model.isin(pd.read_csv(Path(DATA)/'train.csv').model.unique()).all()
Path('/kaggle/working/variant-proof.json').write_text(json.dumps(dict(variant='calibration',visible_preview=bool(FAST_COMMIT),rows=len(frame),sha256=hashlib.sha256(artifact.read_bytes()).hexdigest())))


# ===== CELL 35 (markdown) =====
## Credits and sources

**mathleteutd** combined LumiBee’s 40% coverage PB115 pipeline with RanJeet Gupta’s Sibling Odds decision. I use the exact version that scored 0.725. [Scored V12](https://www.kaggle.com/code/mathleteutd/name-that-llm-pb115-coverage-sibling-odds?scriptVersionId=373953199)

**goodpjw** measured the GLM timings used by the coverage calculation in that version.

**Lumibee** published the paired 115-feature training data, the logistic regression and LightGBM probability blend, and the three-way GLM calibration used here. [Scored hybrid V1](https://www.kaggle.com/code/lumibee/ntl-kiro-v66-pb115-hybrid-apex?scriptVersionId=373265187) · [Token features](https://www.kaggle.com/datasets/lumibee/ntl-prefixb-full-115)

**Zayd (zayd88903)** published the scored Sibling Odds reference. [Version 1](https://www.kaggle.com/code/zayd88903/0-721-name-that-llm?scriptVersionId=373020342). **RanJeet Gupta** introduced its sibling-odds decision rule. The trained GSQ3 head and adapter are available in [my inference artifacts](https://www.kaggle.com/datasets/lightningv08/ntl-olmo2-native24-final-inference-assets/versions/23).

**RanJeet Gupta** introduced the within-family correction used in the final decisions. [Sibling Odds V1](https://www.kaggle.com/code/ranjeet258/name-that-llm-sibling-odds?scriptVersionId=372780350). His notebook credits **Areeb Ali**’s [guarded-Fable implementation](https://www.kaggle.com/code/areebbb/0-719-preserve-glm-to-fable-corrections).

**dennis6886** introduced the guarded Fable return in the Sibling Odds reference. [Scored V1](https://www.kaggle.com/code/dennis6886/glm-user-prefix-guarded-fable-return?scriptVersionId=372174726) · [Earlier gate](https://www.kaggle.com/code/dennis6886/glm-256-and-a-fable-return-gate)

**prvsiyan** proposed the prompt-shaped user turn. **José Padilla (estopadilla)** evaluated the prefix variants and published the fitted likelihood classifiers. [José’s baseline](https://www.kaggle.com/code/estopadilla/0-716-robust-glm-5-3-likelihood-user-prefix) · [GLM head training](https://www.kaggle.com/code/estopadilla/ntl-glm-prefix-ab)


### Ensemble lineage and inference


- **Alex Chilton** assembled the public attachments and reproduced the [scored 0.701 Apex release](https://www.kaggle.com/code/alexchilton/name-that-llm-0-702-all-public-what-failed?scriptVersionId=370092394). His [Llama 3.1 checkpoint attachment](https://www.kaggle.com/models/alexchilton/llama-3-1-8b-base) provides the original Meta base used by the Llama reader.
- **LumiBee** supplied the [Apex v44 sibling residual and typographic rules](https://www.kaggle.com/code/lumibee/ntl-kiro-v44-apex-grandmaster). The residual adjusts relative scores among models in the same family while preserving their total probability.
- **Ertuğrul Özer (`ozertuu`)** developed the Apex ensemble line. **`lbjyang`** made the [0.684 public mirror](https://www.kaggle.com/code/lbjyang/ntl-684-ozertuu-mirror). **`feiyu26`** combined that stack with the likelihood stage in the [0.696 graft](https://www.kaggle.com/code/feiyu26/ntl-0684-v1-graft?scriptVersionId=369151207), and **Areeb Ali** reproduced that graft with [input and mount-order checks](https://www.kaggle.com/code/areebbb/0-696-this-actually-works?scriptVersionId=369569661).
- **José Padilla (`estopadilla`)** built [the GLM likelihood stage and its runner](https://www.kaggle.com/code/estopadilla/0-689-real-glm-5-3-likelihood-on-2xt4) and [trained the likelihood classifier](https://www.kaggle.com/code/estopadilla/ntl-glm-likelihood-train). **`jamesliebel`** published the [GLM-5.3 segment A](https://www.kaggle.com/datasets/jamesliebel/glm53-iq3xxs-segs-a-mirror), [segment B](https://www.kaggle.com/datasets/jamesliebel/glm53-iq3xxs-segs-b-mirror) and [Flash segments](https://www.kaggle.com/datasets/jamesliebel/glm53-flash-iq3xxs-segs-mirror). The base model is from [Z.ai](https://huggingface.co/zai-org) and the runner uses [llama.cpp / ggml](https://github.com/ggml-org/llama.cpp).

### Trained readers and data

- **CHEN Han (`concyclics`)** developed the [multi-depth Qwen3-Embedding-8B expert](https://www.kaggle.com/code/concyclics/0-679?scriptVersionId=365653660) and supplied its five trained fold states.
- **Dhruv Tibarewal** supplied the [Qwen and Llama L24 adapters](https://www.kaggle.com/datasets/dhruvtibarewal/nlm-l24-adapters-v5), [matched-text pool](https://www.kaggle.com/datasets/dhruvtibarewal/nlm-matched-clean), and [offline wheels](https://www.kaggle.com/datasets/dhruvtibarewal/nlm-offline-wheels).
- **Nuri Dudak** supplied the [Qwen3-14B v4 adapters](https://www.kaggle.com/datasets/nuridudak/ntl-q14-lora-v4). **Nishant Dahal** released [two-stage LoRA weights](https://www.kaggle.com/datasets/nishantdahal/ntl-two-stage-lora). **`vnton37nguyn`** trained the [Qwen2.5 in-style adapter](https://www.kaggle.com/code/vnton37nguyn/ntl-train-lora-qwen25-instyle).
- **Lucas Boesen** supplied the [encoder extraction notebook and encoder outputs](https://www.kaggle.com/code/lucasboesen/name-that-llm-extract-encoders2). **`crtproduction`** published the [Open Pool](https://www.kaggle.com/datasets/crtproduction/name-that-llm-open-pool) and the flags identifying passages regenerated from or close to training prompts.
- [Qwen base models and tokenizers](https://www.kaggle.com/organizations/qwen-lm) are from the Qwen team. Adapter, corpus, checkpoint and library licenses remain with their respective releases. [Competition data and citation](https://www.kaggle.com/competitions/name-that-llm/data).
