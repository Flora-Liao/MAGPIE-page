"""Export the qualitative examples of the paper (appendix figures: the 5 success rows) for the
interactive project-page demo. Nothing is re-run: the MAGPIE masks are the stored Table 1 outputs
(gen_setsel_eval.py, threshold 0.95 after min-max normalisation, exactly as evaluate.py scores them),
the candidates are the stored set-selector inputs (sel_vox.pkl / sel_analysis.json), and the static
panels are the paper figure PDFs.

  python tools/export_demo.py          (fun3du env, CPU)

Writes static/demo/{id}.bin + static/demo/index.json + static/demo/img/{id}_{panel}.jpg
.bin layout (little endian), N points:
  int16[N*3] xyz in mm relative to the crop centre | uint8[N*3] rgb | uint8[N] flags (1 GT, 2 MAGPIE)
  | int8[N] candidate index (-1 none)
"""
import os, json, pickle, subprocess, tempfile
import numpy as np
import open3d as o3d
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'static', 'demo')
W = '/home/lws0111/Warehouse/magpie'
FIG = f'{W}/rebuttal_runs/review_runs/item8_9/figs/appendix_cases'
SEL = f'{W}/rebuttal_runs/review_runs/item8_9/work'
PRED = f'{W}/verify/exps/magpie/pcds_sel_setsel_box_union_verify_pred'   # Table 1 (predicted type) masks
SF = f'{W}/data/scenefun3d/val'; REF = f'{W}/work/scenefun3d/val_refine_concerto'; REND = f'{W}/work/scenefun3d/renders'
CK = 'setsel_union_concerto.pt'; THR = 0.95
MAXPTS = 260_000; PAD = 0.7; HMIN = 1.1; HMAX = 2.6
PANELS = ['view', 'boxes', 'candidates', 'fun3du', 'affordbot', 'ours', 'gt']


def pdf_jpg(src, dst, width=520):
    if src.endswith('.png'):
        im = Image.open(src).convert('RGB')
    else:
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(['pdftoppm', '-png', '-r', '150', '-singlefile', src, f'{td}/p'], check=True)
            im = Image.open(f'{td}/p.png').convert('RGB')
    im.thumbnail((width, width * 2), Image.LANCZOS); im.save(dst, quality=86, optimize=True)


def main():
    os.makedirs(f'{OUT}/img', exist_ok=True)
    R = json.load(open(f'{SEL}/sel_analysis.json')); VOX = pickle.load(open(f'{SEL}/sel_vox.pkl', 'rb'))
    index = []; cache = {}
    for kind in ['success']:
        for m in json.load(open(f'{FIG}/{kind}/meta.json')):
            key = m['key']; vid, did = key.split('_', 1); eid = f"{kind}{m['row']}"; r = R[key]
            if vid not in cache:
                pc = o3d.io.read_point_cloud(f'{SF}/{vid}/{vid}_laser_scan.ply')
                cache = {vid: (np.asarray(pc.points, np.float32), (np.asarray(pc.colors) * 255).astype(np.uint8),
                               np.load(f'{SF}/{vid}/{vid}_crop_mask.npy').astype(bool),
                               np.load(f'{REF}/{vid}.npz')['inv'].astype(np.int64))}
            X, C, cm, inv = cache[vid]
            # ground truth: union of the annotated elements of this description
            desc = next(d for d in json.load(open(f'{SF}/{vid}/{vid}_descriptions.json'))['descriptions'] if d['desc_id'] == did)
            ann = {a['annot_id']: a['indices'] for a in json.load(open(f'{SF}/{vid}/{vid}_annotations.json'))['annotations']}
            gt = np.zeros(len(X), bool)
            for a in desc['annot_id']: gt[np.asarray(ann[a], np.int64)] = True
            # MAGPIE mask, as evaluate.py binarises it
            acc = np.load(f'{PRED}/{key}.npz')['acc_f'].astype(np.float32)
            lo, hi = acc.min(), acc.max(); pr = np.zeros(len(X), bool)   # acc_f indexes the cropped points
            if hi > lo: pr[np.where(cm)[0]] = (acc - lo) / (hi - lo) > THR
            # candidates that reach the set-selector (box-union pool), on the cropped points
            idx = r.get('B_idx') or []; pick = r.get(f'B_pick_{CK}')
            cand = np.full(len(X), -1, np.int16)
            if idx:
                vox_of = np.full(inv.max() + 1, -1, np.int16)
                for n, j in enumerate(idx): vox_of[np.asarray(VOX[key][j])] = n
                cand[np.where(cm)[0]] = vox_of[inv]
            sel_n = idx.index(pick) if (idx and pick in idx) else -1
            # crop: cube around GT, widened to include the MAGPIE mask and the selected candidate
            keep_pts = X[gt | pr | (cand == sel_n) if sel_n >= 0 else gt | pr]
            ctr = X[gt].mean(0) if gt.any() else keep_pts.mean(0)
            h = np.clip(np.abs(keep_pts - ctr).max(0) + PAD, HMIN, HMAX); h[:2] = h[:2].max()
            box = np.all(np.abs(X - ctr) <= h, 1)
            P, Cc, G, Pr, Ca = X[box] - ctr, C[box], gt[box], pr[box], cand[box]
            # voxel downsample; a voxel carries a layer if any of its points does
            vs = 0.008
            while True:
                q = np.floor(P / vs).astype(np.int64); _, first, vinv = np.unique(q, axis=0, return_index=True, return_inverse=True)
                if len(first) <= MAXPTS: break
                vs *= 1.15
            vinv = vinv.reshape(-1); nv = len(first)
            fl = ((np.bincount(vinv, G, nv) > 0) * 1 + (np.bincount(vinv, Pr, nv) > 0) * 2).astype(np.uint8)
            cv = np.full(nv, -1, np.int16); np.maximum.at(cv, vinv, Ca)
            pos = np.round(P[first] * 1000).astype(np.int16)
            with open(f'{OUT}/{eid}.bin', 'wb') as f:
                f.write(pos.tobytes()); f.write(Cc[first].tobytes()); f.write(fl.tobytes()); f.write(cv.astype(np.int8).tobytes())
            # initial camera: the render the VLM selected, pulled towards the crop
            cam = json.load(open(f'{REND}/{vid}/cam.json'))['cams'][m['sel_view']]
            eye = np.asarray(cam['eye'], np.float32) - ctr; d = np.linalg.norm(eye)
            eye = eye / max(d, 1e-6) * min(d, 2.4 * float(h.max()))
            for p in PANELS:
                src = f'{FIG}/{kind}/row{m["row"]}/{p}.' + ('png' if p == 'candidates' else 'pdf')
                pdf_jpg(src, f'{OUT}/img/{eid}_{p}.jpg')
            iou = float((G & Pr).sum() / max((G | Pr).sum(), 1))
            index.append(dict(id=eid, kind=kind, row=m['row'], query=m['query'], affordance=m['aff'], scene=vid,
                              n=int(nv), n_cand=len(idx), selected=sel_n, eye=[round(float(v), 3) for v in eye],
                              iou_crop=round(iou, 3), iou_paper=m.get('iou')))
            print(eid, vid, m['query'][:50], 'pts', nv, 'cand', len(idx), 'gt', int(fl.__and__(1).sum()),
                  'pred', int((fl >> 1 & 1).sum()), 'IoU(crop)', round(iou, 3), flush=True)
    json.dump(index, open(f'{OUT}/index.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
