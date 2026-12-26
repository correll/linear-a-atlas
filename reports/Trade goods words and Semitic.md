# Trade goods words in Linear A and Semitic

26 December 2026. Follow-up to "Vessel words and the Akkadian lead". Rules were committed before each Linear A run (Z397 to Z399); the last look at the wine words was made afterwards.

## Result

**The Semitic match of the vessel words on HT 31 does not extend to other goods.** No kind of goods passed the test. Spices and wine came close, and both fell apart on closer checking. Metal and cloth could not be tested: no Linear A word stands directly before a sign for either.

This is weak evidence against shared goods names, because most words written before a goods sign are probably people or places.

## Main test

I took every word written directly before a goods sign and compared it with the Semitic names for that kind of goods. Other Linear A words of the same length were the control. The threshold for six kinds of goods is p 0.0083.

| Goods | Linear A words | p, all Semitic |
|---|---|---|
| Spices | 26 | 0.0084 |
| Wine and vinegar | 10 | 0.012 |
| Livestock | 12 | 0.19 |
| Figs | 4 | 0.32 |
| Grain | 32 | 0.43 |
| Oil and olives | 21 | 0.44 |

The p values move with the random draws: spices ranged from 0.008 to 0.022 and wine from 0.003 to 0.012.

## The two near misses

**Spices: rejected.** The match comes from obscure plant names that the dictionary explains only as "(a plant)". With real spice names such as cumin, sesame and myrrh, it disappears (p 0.69). The words before spice signs in Linear B also look Akkadian (p 0.01), though most should be names.

**Wine: passed five planned challenges, but I do not believe it.** Looking at the matches showed why:

- No Semitic language matches on its own: Akkadian p 0.57, Hebrew 0.33, Aramaic 0.24, Ugaritic 0.20. The pooled list picks a different language for each word.
- Greek matches as well: p 0.05 for all ten words, 0.005 for the seven before the wine sign itself.
- The partners are a mixture: "unripe grape", "vine", "something planted". They do not name what is being counted.

One word is worth remembering. KA-DI stands before wine 3 on Zakros tablet ZA 15b, and resembles Ugaritic *kd* and Hebrew *kad* "jar" (Greek *kados*). "Jars of wine: 3" would make sense. But short words match easily, so this is an observation, not a result.

## How far the method can see

I checked it on Linear B, where the answers are known.

| Check on Linear B | Result |
|---|---|
| Ten known spice names | Found: Greek p 0.0002, Semitic p 0.001 |
| Five known metal names | Found in Greek (p 0.002), not clearly in Semitic (0.09) |
| Seven known cloth names | Not found (Greek p 0.11) |
| Spice names mixed with three times as many other words | Found in 67% of trials |
| All words before spice signs | Not found (Greek p 0.65) |
| Searching the whole corpus for 20 borrowed goods names | Not found (p 0.35) |

So the method works when we know which words are goods names, and fails when names of people are mixed in. HT 31 was special because the words are written on the drawings.

This corrects my last report. Gold and cumin can be recognised in Linear B only when the right word is already picked out. A blind search does not find them.

On Linear A, the blind search also gave nothing (p 0.22), and Semitic spice names are no more common on spice tablets than elsewhere (p 0.25). Both checks fail on Linear B, so neither counts for or against.

## What it means for the Akkadian lead

The vessel names on HT 31 remain the only group with a Semitic match that holds up. That still fits names that travelled with the vessels. There is no sign of a wider Semitic vocabulary, but this test could have missed one.

More tests of this kind on the same tablets are unlikely to help. The missing piece is a way to tell goods names from people's names, or another tablet with words written on drawings.

## Sources

Chicago Assyrian Dictionary (text layer from archive.org); Ugaritic, Aramaic and Greek from Wiktionary (kaikki.org); Hebrew from Strong's dictionary; Linear B from DAMOS. Data: `data/z397_LA.json`, `data/z397_LB.json`, `data/z398_*.json`, `data/z399_*.json`, `data/z399_wine_look.txt`.
