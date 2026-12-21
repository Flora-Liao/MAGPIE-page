"""Write the Results section of index.html: Tables 1-8 of the ICLR 2027 camera-ready, numbers, bolding and
shading copied from the PDF. Replaces everything between <!-- RESULTS:BEGIN --> and <!-- RESULTS:END -->.
  python3 tools/make_tables.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__)); INDEX = os.path.join(HERE, '..', 'index.html')
CK, XX = '✓', '×'
S = lambda x: f'<sub>{x}</sub>'


def cell(v):
    v = str(v)
    if v.startswith('*'): return f'<td><b>{v[1:]}</b></td>'   # '*' prefix = bold in the paper
    return f'<td>{v}</td>'


def table(tid, caption, head, rows, groups=None, foot=None, wide=False):
    """head: list of header cells; rows: list of (cls, [cells]) or ('section', 'title');
    groups: list of (label, colspan) spanning header row above head."""
    h = []
    if groups:
        h.append('<tr class="grp">' + ''.join(f'<th colspan="{n}">{l}</th>' if l else f'<th colspan="{n}"></th>'
                                              for l, n in groups) + '</tr>')
    h.append('<tr>' + ''.join(f'<th>{c}</th>' for c in head) + '</tr>')
    b = []
    for cls, r in rows:
        if cls == 'section':
            b.append(f'<tr class="section"><td colspan="{len(head)}">{r}</td></tr>')
        elif cls == 'rule':
            b.append(f'<tr class="rule"><td colspan="{len(head)}"></td></tr>')
        else:
            first = r[0]; bold = first.startswith('*'); first = first[1:] if bold else first
            first = re.sub(r'([*‡†§])$', r'<sup>\1</sup>', first); first = f'<b>{first}</b>' if bold else first
            b.append(f'<tr class="{cls}"><td>{first}</td>' + ''.join(cell(c) for c in r[1:]) + '</tr>')
    f = f'<p class="tfoot">{foot}</p>' if foot else ''
    return (f'<figure class="ptable{" wide" if wide else ""}" id="table{tid}">\n'
            f'  <figcaption><span class="tnum">Table {tid}</span> {caption}</figcaption>\n'
            f'  <div class="table-wrap"><table>\n    <thead>{"".join(h)}</thead>\n    <tbody>\n      '
            + '\n      '.join(b) + f'\n    </tbody>\n  </table></div>{f}\n</figure>')


T1 = table(1, '<b>Task-driven affordance grounding on the SceneFun3D validation split.</b> The upper block consumes '
    'captured RGB-D frames and the lower block operates on the point cloud alone. Bold marks the best entry per column '
    'within a block, and shaded rows are concurrent arXiv preprints. * marks results we reproduced, ‡ results we could '
    'not reproduce and therefore quote from the original paper. The last block gives MAGPIE the ground-truth affordance '
    'type and is excluded from the bolding.',
    ['Method', 'VLM sel.', 'RGB', 'AP', 'AP' + S(50), 'AP' + S(25), 'AR', 'AR' + S(50), 'AR' + S(25), 'mIoU'],
    [('', ['Fun3DU-9B', CK, CK, '7.6', '16.9', '33.3', '*27.4', '38.2', '46.7', '15.2']),
     ('', ['Fun3DU-9B*', CK, CK, '5.6', '11.0', '21.6', '27.4', '35.7', '44.0', '10.7']),
     ('', ['TASA-72B‡', CK, CK, '*23.2', '26.9', '28.6', '–', '–', '–', '19.7']),
     ('shade', ['T-FunS3D', XX, CK, '8.1', '17.8', '34.5', '23.8', '35.8', '46.9', '15.7']),
     ('shade', ['AffordMem-32B', CK, CK, '–', '20.1', '41.7', '–', '44.0', '50.6', '17.3']),
     ('shade', ['UniFunc3D-8B', CK, CK, '–', '23.8', '44.0', '–', '46.1', '55.5', '20.9']),
     ('shade', ['UniFunc3D-30B', CK, CK, '–', '*31.2', '*51.0', '–', '*47.0', '*58.9', '*24.3']),
     ('rule', None),
     ('', ['AffordBot-32B*', CK, XX, '8.8', '12.1', '17.3', '9.0', '13.3', '17.3', '8.9']),
     ('', ['AffordBot-72B', CK, XX, '15.5', '20.0', '23.3', '–', '–', '–', '14.0']),
     ('', ['AffordBot-72B*', CK, XX, '15.2', '20.0', '24.5', '13.4', '19.1', '22.7', '14.2']),
     ('ours', ['*MAGPIE (ours)', XX, XX, '*22.7', '*35.5', '*47.2', '*24.8', '*38.0', '*46.7', '*22.3']),
     ('rule', None),
     ('section', '(Oracle affordance type)'),
     ('', ['*MAGPIE (ours)', XX, XX, '23.5', '37.5', '53.7', '28.0', '42.7', '55.1', '24.9'])],
    wide=True)

T2 = table(2, '<b>Ablation on the SceneFun3D validation split</b>, under the ground-truth type. <i>Sel.</i> denotes '
    'the instance-selection accuracy that Section 4.4 defines.',
    ['', 'Sel.', 'AP', 'AP' + S(50), 'AP' + S(25), 'AR', 'AR' + S(50), 'AR' + S(25), 'mIoU'],
    [('section', 'Mask source (τ = 0.97)'),
     ('', ['*MAGPIE (full)', '69.3', '*23.5', '*37.5', '*53.7', '*28.0', '*42.7', '*55.1', '*24.9']),
     ('', ['w/o refine head', '69.3', '16.6', '26.7', '41.1', '27.7', '37.8', '47.0', '18.8']),
     ('section', 'Feature-cut threshold τ'),
     ('', ['off (xyz CC only)', '*70.6', '20.8', '32.8', '48.1', '28.0', '41.1', '52.8', '23.1']),
     ('', ['τ = 0.95', '69.2', '23.1', '36.6', '52.8', '*28.5', '*43.4', '55.1', '24.8']),
     ('', ['τ = 0.97 (default)', '69.3', '23.5', '37.5', '53.7', '28.0', '42.7', '55.1', '24.9']),
     ('', ['τ = 0.99', '55.2', '*25.2', '*39.3', '*54.4', '25.6', '41.4', '53.5', '24.8']),
     ('section', 'Selection ceiling'),
     ('', ['box-oracle selection', '–', '24.9', '40.0', '57.5', '30.7', '47.4', '59.3', '26.6'])])

T3 = table(3, '<b>Swapping the query-understanding VLM</b>, with the Concerto backbone and all downstream stages '
    'fixed. <i>Parse</i> measures affordance-type accuracy and <i>View</i> the fraction of the 445 queries whose '
    'selected view shows the target. <i>Fixed parse</i>: the parse of Qwen3.5-9B.',
    ['VLM', 'used by', 'Parse', 'View', 'AP' + S(50), 'AP' + S(25), 'mIoU', 'View', 'mIoU'],
    [('', ['Qwen2.5-VL-32B', 'AffordBot-32B', '0.598', '0.802', '32.6', '43.2', '21.3', '0.796', '22.3']),
     ('', ['Qwen2.5-VL-72B', 'AffordBot/TASA', '0.611', '0.805', '34.2', '44.5', '21.8', '0.802', '*22.4']),
     ('', ['Qwen3-VL-2B', '–', '*0.649', '0.647', '26.5', '35.3', '17.4', '0.649', '19.4']),
     ('', ['Qwen3-VL-8B', 'UniFunc3D-8B', '0.618', '0.807', '33.3', '43.6', '21.3', '0.811', '21.9']),
     ('', ['Qwen3-VL-30B-A3B', 'UniFunc3D-30B', '0.605', '0.760', '31.2', '41.4', '19.8', '0.771', '20.8']),
     ('', ['Qwen3.5-2B', '–', '0.647', '0.739', '28.1', '37.8', '18.2', '0.746', '20.6']),
     ('ours', ['*Qwen3.5-9B (ours)', '–', '0.609', '*0.843', '*35.5', '*47.2', '*22.3', '*0.843', '22.3'])],
    groups=[('', 7), ('Fixed parse', 2)])

T4 = table(4, '<b>Encoder ablation</b>, frozen Concerto-large against Sonata, under the predicted affordance type of '
    'Table 1. The probe columns read the frozen features before any head (Section G). The AffordBot-72B row repeats '
    'the published numbers of Table 1.',
    ['Method / encoder', 'Dim', 'AP' + S(50), 'AP' + S(25), 'mIoU', 'Margin', '9-way'],
    [('ours', ['*Concerto (ours)', '1728', '*35.5', '*47.2', '*22.3', '*0.129', '*0.846']),
     ('', ['Sonata', '1232', '27.9', '40.9', '16.1', '0.076', '0.767']),
     ('rule', None),
     ('', ['AffordBot-72B (published)', '–', '20.0', '23.3', '14.0', '–', '–'])],
    groups=[('', 2), ('SceneFun3D', 3), ('Feature probe', 2)])

T5 = table(5, '<b>Stage-wise outcome of the validation queries</b> under the ground-truth type. The rows partition '
    'the set, and the last two columns split each row by target visibility in the selected view.',
    ['Stage', 'Outcome', 'Queries', 'Share', 'Visible', 'Hidden'],
    [('', ['Type head + feature-cut', 'target absent from the candidate pool', '58', '13.0', '39', '19']),
     ('', ['ROI selector (frozen)', 'covering candidate outside the region', '88', '19.8', '24', '64']),
     ('', ['Set-selector', 'wrong candidate chosen', '31', '7.0', '26', '5']),
     ('rule', None),
     ('ours', ['Correct instance recovered', '', '*268', '*60.2', '231', '37']),
     ('rule', None),
     ('', ['Total', '', '445', '100.0', '320', '125'])])

T6 = table(6, '<b>Selection rules on identical candidate sets</b>, under the predicted type of Table 1. Parser, view, '
    'region and candidates are fixed; only the rule that picks one candidate changes. <i>Sel.</i> as in Table 2, over '
    'the 365 queries whose candidate pool covers the target.',
    ['Selection rule', 'Sel.', 'AP' + S(50), 'AP' + S(25), 'mIoU'],
    [('', ['Random', '0.123', '10.6', '14.4', '6.5']),
     ('', ['Sort by ordinal + qualifier', '0.129', '10.8', '14.4', '6.9']),
     ('', ['Sort by ordinal only', '0.129', '12.8', '16.9', '7.9']),
     ('', ['Proposal nearest to the set centroid', '0.140', '14.8', '18.2', '8.6']),
     ('', ['Largest cluster', '0.285', '15.7', '22.3', '11.2']),
     ('rule', None),
     ('', ['Qwen2.5-VL-72B', '0.200', '17.3', '22.3', '10.8']),
     ('', ['Qwen3.5-9B', '0.238', '19.6', '26.3', '12.5']),
     ('rule', None),
     ('', ['Set attention, no language', '0.310', '18.2', '25.8', '13.0']),
     ('', ['Selector w/o candidate self-attention', '0.449', '27.2', '36.9', '18.1']),
     ('', ['Selector, SA replaced by parameter-matched FFN', '0.441', '27.0', '36.0', '17.6']),
     ('rule', None),
     ('ours', ['*Set-selector (ours)', '*0.679', '*35.5', '*47.2', '*22.3'])])

OBJ_HEAD = ['Method', '2D', 'mIoU↑', 'AUC↑', 'SIM↑', 'MAE↓', 'mIoU↑', 'AUC↑', 'SIM↑', 'MAE↓']
OBJ_GRP = [('', 2), ('Seen', 4), ('Unseen', 4)]
CONCERTO = '§ Concerto is pretrained by its authors through self-supervision jointly on 2D and 3D data of public indoor scans, with no task labels.'

T7 = table(7, '<b>Language-guided affordance grounding on AGPIL, full-view setting.</b>', OBJ_HEAD,
    [('', ['3DAN', XX, '13.41', '80.67', '0.483', '0.114', '5.22', '66.52', '0.301', '0.156']),
     ('shade', ['IAGNet', CK, '20.51', '84.85', '0.545', '0.098', '7.95', '71.84', '0.352', '0.127']),
     ('', ['OpenAD', XX, '19.93', '85.84', '0.587', '0.094', '7.81', '73.75', '0.370', '0.119']),
     ('', ['PointRefer', XX, '20.02', '87.66', '0.595', '0.091', '8.13', '75.45', '0.385', '0.118']),
     ('shade', ['LMAff3D', CK, '21.23', '*88.95', '*0.610', '*0.082', '*9.03', '*77.41', '*0.409', '*0.095']),
     ('rule', None),
     ('ours', ['*MAGPIE (ours)§', XX, '*22.70', '81.87', '0.541', '0.115', '8.97', '68.08', '0.342', '0.138'])],
    groups=OBJ_GRP, foot=CONCERTO)

T8 = table(8, '<b>Language-guided affordance grounding on LASO.</b>', OBJ_HEAD,
    [('', ['ReferTrans', XX, '13.7', '79.8', '0.497', '0.124', '10.2', '69.1', '0.432', '0.145']),
     ('', ['3D-SPS', XX, '11.4', '76.2', '0.433', '0.138', '7.9', '68.8', '0.402', '0.158']),
     ('', ['ReLA', XX, '15.2', '78.9', '0.532', '0.118', '10.7', '69.7', '0.429', '0.144']),
     ('', ['IAGNet', XX, '17.8', '82.3', '0.561', '0.109', '12.9', '77.8', '0.443', '0.129']),
     ('', ['PointRefer', XX, '20.8', '87.3', '0.629', '0.093', '14.6', '80.2', '0.507', '0.119']),
     ('shade', ['GEAL', CK, '*22.0', '86.7', '0.634', '*0.092', '16.7', '80.9', '0.567', '*0.106']),
     ('', ['CMAT†', XX, '21.7', '*88.2', '*0.681', '0.096', '17.5', '*82.9', '*0.625', '0.112']),
     ('rule', None),
     ('ours', ['*MAGPIE (ours)§', XX, '21.4', '82.0', '0.561', '0.124', '*19.5', '80.9', '0.529', '0.125'])],
    groups=OBJ_GRP,
    foot='† 2D foundation-model features enter only the pretraining of the CMAT point encoder, on Objaverse and '
         'Behavior-1K. ' + CONCERTO)

def note(head, bullets):
    lis = ''.join(f'<li>{b}</li>' for b in bullets)
    return f'<div class="tnote"><p class="thead">{head}</p><ul>{lis}</ul></div>'


N1 = note('MAGPIE is the best point-cloud-only method on every metric.', [
    'The upper block reads the captured RGB-D frames; the lower block, MAGPIE included, sees only the point cloud.',
    'Against the reproduced AffordBot-72B, the only prior method with the same input, MAGPIE gains <b>+7.5 AP</b> and '
    '<b>+22.7 AP<sub>25</sub></b> with a language model one-eighth the size: the correct sibling is selected far more often.',
    'Against RGB pipelines, MAGPIE has the highest AP<sub>50</sub> in the table and beats TASA-72B and UniFunc3D-8B on '
    'mIoU; UniFunc3D-30B keeps the lead on AP<sub>25</sub>, mIoU and recall, but a pipeline reading captured frames '
    'cannot recover an instance no camera ever saw.',
    'Giving MAGPIE the ground-truth affordance type adds 2.6 mIoU: the cost of type-prediction errors, mostly '
    '<i>hook_pull</i> vs. <i>pinch_pull</i>.'])

N2 = note('The refine head owns the boundary; the selector owns the choice.', [
    'Removing the refine head leaves the selection hit rate unchanged (69.3), yet mIoU drops by 6.1 and '
    'AP<sub>25</sub> by 12.6: the right instance is still chosen, its mask is just looser.',
    'Feature-cut sets the unit that selection works on. Without it the hit rate peaks (70.6) but mIoU falls to 23.1, '
    'because merged neighbours form one blob that is easy to hit and loose to segment; τ = 0.99 fragments the '
    'candidates and the hit rate collapses to 55.2. The default τ = 0.97 sits in between.',
    'An oracle choice over the same candidates reaches 26.6 mIoU against 24.9: selection still has headroom.'])

N6 = note('Comparing the candidates with each other is what makes selection work.', [
    'The parser, view, region and candidate sets are fixed; only the rule that picks one candidate changes.',
    'Hand-crafted rules reach 0.123–0.285 selection accuracy, and handing the same candidates to Qwen2.5-VL-72B or '
    'Qwen3.5-9B reaches only 0.200 and 0.238, against <b>0.679</b> for the set-selector.',
    'Removing the self-attention among candidates drops accuracy to 0.449, and a parameter-matched per-candidate FFN '
    'in its place to 0.441: the <i>interaction</i>, not the capacity, accounts for 23 points.',
    'Keeping the interaction but dropping the instruction gives 0.310: the arrangement alone does not say which '
    'position (“leftmost”, “second”) the instruction names.'])

N78 = note('The same recipe transfers to single objects.', [
    'An already segmented object leaves nothing to locate and no siblings to choose among, so only the refine head '
    'is kept, on the same frozen backbone, with 1.02M trained parameters and the affordance type predicted by the '
    'same 9B parser.',
    'Among methods that use no 2D data of the task, MAGPIE leads on mIoU in three of the four splits and trails '
    'CMAT by 0.3 on LASO seen.',
    'The lead is specific to mIoU: PointRefer stays ahead in ten of the twelve AUC, SIM and MAE entries. The result '
    'shows competitive scene-to-object transfer rather than a new object-level state of the art.'])

RADAR = '''<figure class="figure radar-fig">
  <img src="static/images/radar.jpg" alt="Radar chart across SceneFun3D, AGPIL and LASO" loading="lazy">
  <figcaption><b>Breadth across three benchmarks.</b> MAGPIE against the strongest point-cloud-only baseline of each
    benchmark: AffordBot-72B on SceneFun3D (AP, AP<sub>50</sub>, AP<sub>25</sub>, mIoU) and PointRefer on the seen and
    unseen splits of AGPIL (full view) and LASO (mIoU). Each axis is scaled independently.</figcaption>
</figure>'''

SECTION = f'''<!-- RESULTS:BEGIN -->
<section class="container" id="results">
  <h2 class="center">Results</h2>

  <h3 class="rsub">Scene-level grounding on SceneFun3D</h3>
  {N1}
  {T1}

  <h3 class="rsub">Analysis</h3>
  {N2}
  {T2}
  {N6}
  {T6}
  <p class="more">More analyses are in the <a href="https://openreview.net/forum?id=7l7yCCeSYj" target="_blank" rel="noopener">paper</a>:
    swapping the query-understanding VLM, the encoder ablation, stage-wise failure analysis, and per-type and per-view breakdowns.</p>

  <h3 class="rsub">Object-level transfer: AGPIL and LASO</h3>
  {N78}
  <p class="note rnote">Gray shading marks methods that use 2D data of the task.</p>
  {T7}
  {T8}
</section>
<!-- RESULTS:END -->'''

s = open(INDEX).read()
if '<!-- RESULTS:BEGIN -->' in s:
    s = re.sub(r'<!-- RESULTS:BEGIN -->.*?<!-- RESULTS:END -->', lambda m: SECTION, s, flags=re.S)
else:   # first run: replace the hand-made results section
    s = re.sub(r'<section class="container" id="results">.*?</section>', lambda m: SECTION, s, count=1, flags=re.S)
open(INDEX, 'w').write(s)
print('results section written')
