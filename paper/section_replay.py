"""Section 5.3 of paper/paper.tex, written from data/z309_result.json so that its wording follows the outcome of the
three predictions fixed in data/z309_key.json. Writes paper/section_replay.tex (numbers stay macros of numbers.tex)."""
import json, os
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
z = json.load(open(ROOT + "/data/z309_result.json")); top = z["rows"][:2]
import re, glob
_off = 0
for _f in glob.glob(ROOT + "/data/z309_parts/*.json"):
    _p = json.load(open(_f)); _off += len(set(_p["newly_at_80"]) - {w["word"] for d in _p["documents"] for w in d["words"]})
nm = lambda i: re.sub(r"^([A-Z]+)(\d)", r"\1~\2", i)
t = ["We ran the same replay for \\repDocs{} documents drawn at random from the \\repPool{} that carry three or more words, each left out in turn (Fig.~\\ref{fig:replay}; design and predictions fixed before the run). "]
t.append("With the median document, the number of word probabilities that move is \\repMedianMoved{} and \\repMedianNew{} words come newly to 80\\% (at most \\repMaxNew); \\repNone{} of the \\repDocs{} bring none. The mean gain is \\repMeanBits{} bits and the median \\repMedianBits. "
         + ("% REPLAY-P2-HOLDS\n" if z["P2"] else "This is more than the three we had predicted for the median document. % REPLAY-P2-FAILS\n"))
t.append("The evidence is concentrated in a few documents: " + " and ".join(f"{nm(r['id'])} ({r['word_tokens']} words, {r['bits']:.1f} bits)" for r in top) + " lead the sample. ")
t.append(("Longer documents add more (Spearman rank correlation \\repRho{} between words and bits, $p=\\repRhoP$). % REPLAY-P3-HOLDS\n" if z["P3"] else
          "The gain does not simply follow length (Spearman rank correlation \\repRho{} between words and bits, $p=\\repRhoP$, short of the 0.3 set as the pass rule): what counts is whether a document is a list in which known words stand beside unknown ones. % REPLAY-P3-FAILS\n"))
t.append((("Of \\repOf{} words that stand at 80\\% without a document and also occur on it, " + ("all keep their label when it is added" if z["stability"]["kept"] == z["stability"]["of"] else "\\repKept{} keep their label when it is added") + "; \\repLostOn{} of them falls below 80\\%. % REPLAY-P1-HOLDS\n") if z["P1"] else
          "Labels at 80\\% are less stable than their stated confidence: of \\repOf{} words that stand at 80\\% without a document and also occur on it, only \\repKept{} keep their label when it is added. % REPLAY-P1-FAILS\n"))
t.append("Of the \\repNew{} cases of a word coming newly to 80\\%, \\repNewOn{} are words on the added document: \\repNewList{} of them gain a list or unit-list clue, whose rates are measured on Linear~B, \\repNewPeople{} the people count, and \\repNewFixed{} a clue of fixed rate (a name or place known from outside, or a sign written as a word). " + ("The remaining case is a word on another document. " if _off == 1 else "The other \\repNewOff{} are words on other documents. "))
t.append("Across the sample the best class of \\repRelabelled{} words changes when a document is added, \\repRelBelow{} of them below 80\\% before, and words drop below 80\\% in \\repLost{} cases (\\repLostWords{} different words, each shown as a name without a decision between person and place), each time because the share of its usage vote falls below \\repStep, where the rate in the table steps from \\useRateTwo{} down to \\useRateThree. A document can also move words it does not contain: the usage clue is refitted on the whole corpus, and the rate of the find-context clue is counted on Linear A's own offering objects, so one more inscribed offering table shifts that rate for every word of its class.")
open(ROOT + "/paper/section_replay.tex", "w").write("".join(t) + "\n\n\\begin{figure}[t]\\centering\\includegraphics[width=0.92\\linewidth]{fig_replay.pdf}\n\\caption{\\textbf{What one document is worth.} Each of \\repDocs{} documents was left out of the corpus and added back. (A) Evidence added to the ledger against the number of words on the document; larger red points bring more words to 80\\% or better. (B) Number of documents by words newly at 80\\%.}\\label{fig:replay}\n\\end{figure}\n")
print("paper/section_replay.tex")
