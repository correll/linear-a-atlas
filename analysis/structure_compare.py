"""Assemble the 'Linear A against Greek' table on the Statistics page from the data files of the individual tests."""
import json
D = lambda n: json.load(open(f'data/{n}.json'))
pe = D('position_entropy')['results']; vh = D('vowel_harmony')['results']; sl = D('suffix_lb'); pl = D('prefix_lb'); cy = D('company_cypriot'); sn = D('sign_neighbors')
def ratio(r): return round(r['pairs'] / r['expected'], 1)
rows = [
 dict(measure='Signs with the same Linear B consonant keep the same company', finding='signcompany', unit='closest sign shares consonant (chance in brackets)',
      linear_a='21% (7%)', linear_b='39% (5%)', cypriot='17% (9%), 425 words'),
 dict(measure='Signs with the same vowel keep the same company', finding='signcompany', unit='closest sign shares vowel (chance)',
      linear_a='28% (24%)', linear_b='41% (20%) at Linear A size', cypriot='37% (20%)'),
 dict(measure='Last sign of a word less varied than middle signs', finding='endingspread', unit='entropy last − middle, bits',
      linear_a=round(pe['Linear A']['last'] - pe['Linear A']['middle'], 2), linear_b=f"{round(pe['Linear B Knossos']['last'] - pe['Linear B Knossos']['middle'], 2)} / {round(pe['Linear B Pylos']['last'] - pe['Linear B Pylos']['middle'], 2)}",
      cypriot=round(pe['Cypriot (Greek)']['last'] - pe['Cypriot (Greek)']['middle'], 2)),
 dict(measure='Word + final sign pairs (endings, enclitics)', finding='suffixpairs', unit='× chance',
      linear_a=ratio(sl[0]), linear_b=f"{ratio(sl[1])} / {ratio(sl[2])}", cypriot='—'),
 dict(measure='I- + word pairs', finding='morph', unit='× chance', linear_a=next(x['ratio'] for x in pl[0]['A_I'] if x['prefix'] == 'I'),
      linear_b=next((str(x['ratio']) for x in pl[1]['A_I'] if x['prefix'] == 'I'), '—'), cypriot='—'),
 dict(measure='Neighbouring signs share a vowel', finding='vowelagree', unit='× reshuffled', linear_a=vh['Linear A']['ratio'],
      linear_b=f"{vh['Linear B Knossos']['ratio']} / {vh['Linear B Pylos']['ratio']}", cypriot=vh['Cypriot (Greek)']['ratio']),
 dict(measure='Adjacent identical signs (SA-SA, DI-DI…)', finding='vowelagree', unit='× reshuffled', linear_a=D('vowel_harmony')['reduplication']['Linear A']['ratio'],
      linear_b=f"{D('vowel_harmony')['reduplication']['Linear B Knossos']['ratio']} / {D('vowel_harmony')['reduplication']['Linear B Pylos']['ratio']}", cypriot=D('vowel_harmony')['reduplication']['Cypriot (Greek)']['ratio']),
 dict(measure='Religious texts: word families beginning I-, JA- or U-', finding='votiveinitials', unit='offering texts vs other documents',
      linear_a=f"{round(100*D('votive_initials')['I_JA_U']['votive']/D('votive_initials')['votive_families'])}% vs {round(100*D('votive_initials')['I_JA_U']['admin']/D('votive_initials')['admin_families'])}%",
      linear_b=f"{round(100*D('votive_initials')['linear_b_control']['religious'][0]/D('votive_initials')['linear_b_control']['religious'][1])}% vs {round(100*D('votive_initials')['linear_b_control']['other'][0]/D('votive_initials')['linear_b_control']['other'][1])}%", cypriot='—'),
 dict(measure='Two-sign words', finding='endingspread', unit='share of word types', linear_a=pe['word_length']['Linear A']['two_sign_share'],
      linear_b=f"{pe['word_length']['Linear B Knossos']['two_sign_share']} / {pe['word_length']['Linear B Pylos']['two_sign_share']}", cypriot=pe['word_length']['Cypriot (Greek)']['two_sign_share']),
 dict(measure='Signs added in front vs at the end of whole words', finding='affixinventory', unit='prefix pairs / suffix pairs, × chance',
      linear_a='2.2 / 2.3', linear_b='2.2 / 3.4 and 2.6 / 5.6', cypriot='—'),
 dict(measure='E and O in the last syllable against the first', finding='vowelposition', unit='× (share of e/o signs)',
      linear_a=next(r['ratios_bootstrap']['Linear A']['last_vs_first'] for r in D('vowel_position') if 'ratios_bootstrap' in r),
      linear_b=' / '.join(str(next(r['ratios_bootstrap'][k]['last_vs_first'] for r in D('vowel_position') if 'ratios_bootstrap' in r)) for k in ('Linear B Knossos', 'Linear B Pylos')), cypriot='—'),
 dict(measure='Words differing only in the last sign keep its consonant', finding='kober', unit='× chance (frequency-matched)',
      linear_a='1.28', linear_b='about 2.2 (Knossos at Linear A size)', cypriot='—'),
 dict(measure='Persons in lists: typical ending enriched', finding='nameendings', unit='persons vs other words',
      linear_a='-RE/-RU 17% vs 6%', linear_b='-o 67% vs 50% (Knossos)', cypriot='—'),
 dict(measure='e-u written inside words (Greek -eus)', finding='', unit='words',
      linear_a=D('vowel_sequences')['tests_vs_knossos']['E-U']['linear_a_words'], linear_b=f"{D('vowel_sequences')['tests_vs_knossos']['E-U']['knossos_words']} (Knossos)", cypriot='—'),
 dict(measure='Word kind (person, place, transaction, religious) predicted from usage', finding='roles3', unit='leave-one-out accuracy (shuffled ≈ 25%)',
      linear_a=f"{round(100*D('roles3')['accuracy'])}% (64% on shared features)", linear_b=f"{round(100*D('roles3_lb')['full']['accuracy'])}% (Knossos + Pylos)", cypriot='—'),
]
json.dump(dict(note='Linear B values are Knossos / Pylos where two are given. See each finding for samples and controls.', rows=rows), open('data/structure_compare.json', 'w'), ensure_ascii=False, indent=1)
for r in rows: print(r)
