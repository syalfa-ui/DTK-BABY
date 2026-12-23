import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('BUMILIY_TOPIC_SOURCE', os.path.join(HERE, '..', '..', 'catalog', 'topic_source_of_truth.json'))
FIX = os.path.join(HERE, '..', 'storyboards', 'storyboard_fixes_20261222.json')
IDS = [f'VTOP-B{i:02d}' for i in range(1, 11)] + ['VTOP-C01', 'VTOP-C02', 'VTOP-C03', 'VTOP-C04', 'VTOP-C05', 'VTOP-C06', 'VTOP-C07', 'VTOP-C08', 'VTOP-C09', 'VTOP-C10']
POS = {'VTOP-C01': [7, 9], 'VTOP-C02': [3, 4], 'VTOP-C03': [2, 4]}
d = json.load(open(SRC, encoding='utf-8')); fx = json.load(open(FIX, encoding='utf-8'))
out = []
for v in d['videos']:
    vid = v['video_topic_id']
    if vid not in IDS: continue
    shots = fx.get(vid, v['storyboard'])
    qs = []
    for k, q in enumerate(v['interactive_quiz_checkpoints']):
        m = re.search(r'shot\s*(\d+)', q['approximate_position']); after = int(m.group(1))
        if vid in POS: after = POS[vid][k]
        letters = 'ABCD'
        opts = [dict(id=letters[i].lower(), text=t) for i, t in enumerate(q['options'])]
        qs.append(dict(quiz_id=f"{vid}-Q{q['checkpoint']}", video_topic_id=vid, after_shot=after, question=q['question'], options=opts,
                       correct_option_id=q['correct_option'].lower(), explanation_correct=q['feedback_correct'], feedback_incorrect=q['feedback_wrong'],
                       retry_policy='retry_once_then_show_answer', star_rule={'first_try': 2, 'after_retry': 1, 'not_answered': 0}, max_stars=q.get('max_stars', 2),
                       resume_policy='resume_after_feedback', source_ids=v['source_ids']))
    tag = 'Bilirubin' if v['module'].lower().startswith('bili') else 'Celah Bibir & Langit-langit'
    out.append(dict(id=vid, title=v['title'], module=v['module'], tag=tag, articles=v['covers_articles'], source_ids=v['source_ids'], shots=shots, quiz=qs))
    mp = os.path.join(HERE, '..', 'narration', vid, vid + '.meta.json')
    nseg = len(json.load(open(mp))['segments']) if os.path.exists(mp) else None
    print(vid, len(shots), 'segments', nseg, 'quiz after', [q['after_shot'] for q in qs], '|', [q['question'][:40] for q in qs] if vid.startswith('VTOP-C0') else '')
json.dump(out, open(os.path.join(HERE, '..', 'storyboards', 'video_spec_rendered.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
