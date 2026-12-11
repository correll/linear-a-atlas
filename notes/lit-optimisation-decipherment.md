# Combinatorial optimisation in decipherment: what the literature says (11 Dec 2026)

Quick review requested by the owner (05:11Z) after Z144/Z145 solved the corpus reading exactly with CP-SAT.
Paraphrased; links only. Nothing here is a finding of ours.

- Ravi & Knight 2008 (EMNLP) and 2009 (Cryptologia 33:4): letter-substitution ciphers solved exactly as integer
  programs, so no key is missed; exact search beat EM. https://aclanthology.org/www.mt-archive.info/EMNLP-2008-Ravi.pdf
- Corlett & Penn 2010 (ACL): the same ciphers by A* search; they argue integer programming is slow for this.
  https://aclanthology.org/P10-1106.pdf
- Nuhn, Schamper & Ney 2013 (ACL): 1:1 substitution with a bigram model is NP-hard; the exact optimum under a
  weak (3-gram) model still had high error, while a stronger model with beam search did far better: the model
  matters more than exactness. https://aclanthology.org/www.mt-archive.info/10/ACL-2013-Nuhn-2.pdf
- Knight (ENIGMA as an integer program, recent). https://kevincrawfordknight.github.io/ciphers/enigma-ilp-2026.pdf
- Snyder, Barzilay & Knight 2010 (ACL): Ugaritic deciphered against Hebrew with a Bayesian model; needs a known
  related language. https://aclanthology.org/P10-1107
- Berg-Kirkpatrick & Klein 2011 (EMNLP): decipherment and cognate finding as one combinatorial objective over two
  matchings, solved by coordinate descent. https://aclanthology.org/D11-1029
- Luo, Cao & Barzilay 2019 (ACL): neural decipherment trained through a minimum-cost-flow matching; Ugaritic and
  Linear B (67% of cognates). https://aclanthology.org/P19-1303/
- Roth & Yih 2004, 2007; Srikumar & Roth's ILP inference cookbook: NLP global inference as integer programs with
  learned objectives and hard/soft constraints ('constrained conditional models'); joint inference helps when the
  constraints couple many decisions. https://ar5iv.labs.arxiv.org/html/2307.00171
- Corazza 2023 (Bologna PhD, with Ferrara and Tamburini): Linear A fraction values by constraint programming plus
  metrics and palaeography; the closest Linear A precedent. https://amsdottorato.unibo.it/id/eprint/10975/
- Braovic et al. 2024 (Computational Linguistics 50:2): survey of computational work on the Aegean and Cypriot
  scripts. https://aclanthology.org/2024.cl-2.7.pdf
- Barber 1974, Archaeological Decipherment: an estimate of how much text a script needs before a decipherment can
  be proven or disproven (as relayed on Language Log). https://languagelog.ldc.upenn.edu/nll/?p=58786

Lessons for this project: (1) exact solvers are standard; their value is a certificate, not accuracy; (2) every
success needed a known related language or a strong language model to score candidates; we have neither, so our
objective is weak; (3) global constraints help only when they couple many decisions (Roth & Yih), and Linear A's
recurring words are barely coupled (92 links among 154 words, Z145); (4) Barber's point is the limit we keep
hitting: below a text threshold no reading can be proven or disproven.
