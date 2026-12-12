"""Lore-to-factor map: every lore statement encoded at every layer of the evidence tree.

Writes data/lore/factor_map.json and checks it:
  - every statement in data/lore/{mycenaean,sumerian}/statements.json has one row,
  - every row has a cell for every layer (an encoding, or 'none' with a reason),
  - every factor form is one of FORMS,
  - statements that share an evidential root and act on the same layer target are merged
    into one factor (no double counting), and the merge is recorded,
  - text-derived statements (T*) are encoded only in the informed arm.
Method: notes/method-evidence-tree.md. Run: ~/venv/bin/python -I analysis/co/factor_map.py
"""
import json, os, sys

ROOT = os.environ.get("ATLAS_ROOT", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = os.path.join(ROOT, "data", "lore")

# The seven layers of the tree, from the hidden meaning outwards.
LAYERS = {
    "L1_inventory": "label set and prior P(g): which goods / word classes exist and how common they are",
    "L2_sign": "how a good is written, per use: pictograph, unit / measure system, sex mark, size of number",
    "L3_document": "what the document's context says about the KIND of good or text: room finds, archive, object, genre",
    "L4_together": "which goods are recorded on the same document (pairwise between signs)",
    "L5_slot": "where a word stands in an entry: heading, entry before an amount, total, after a goods sign",
    "L6_word": "word-type evidence over all uses of a word: goods families it precedes, archives it occurs in",
    "L7_global": "constraints over the whole assignment: one-to-one capacity, arithmetic, definitions",
}

# Factor forms (the encoding rule picks the WEAKEST form the statement supports).
FORMS = {
    "hard": "definitional constraint: assignments violating it have probability 0",
    "capacity": "one-to-one / at-most-c assignment constraint (sum_i z_il <= c_l); soft as a penalty where allographs are possible",
    "label_set": "adds a label (good, kind or word class) to the inventory, or removes an absent one; changes no score",
    "prior": "unary log prior on the label, log P(g) (e.g. abundance band -> expected share of uses)",
    "likelihood": "per-use log P(observation | label), summed over uses with tempered n_eff = n/(1+(n-1)rho), rho 0.2",
    "group": "coarse factor s*1[F(g) in G] entering through the kind; summed over documents like a likelihood; cannot separate goods inside G",
    "pairwise": "log P(h on the same document | g) between two hidden labels (mean-field or ILP)",
    "lf": "labelling function on a word type: votes a class set when its condition holds, abstains otherwise; accuracy learned on a known archive",
    "expectation": "posterior-regularisation / GE constraint on an aggregate: E_q[phi] >= b - slack",
    "none": "the statement predicts nothing observable at this layer",
}

def c(form, target, how, impl=None, weight=None, factor=None):
    d = {"form": form, "target": target, "how": how}
    if impl: d["implemented_in"] = impl
    if weight is not None: d["weight"] = weight
    if factor: d["factor_id"] = factor
    return d

def n(reason):
    return {"form": "none", "reason": reason}

# Evidential roots: statements with one root are one source.
ROOTS = {
    "excavation": "find contexts of tablets and goods (rooms, buildings, deposits)",
    "zooarch": "animal bones, plant remains, tools of production",
    "iconography": "frescoes, seals, reliefs, vessels showing activities",
    "pictograph": "what a sign depicts (read off the script itself)",
    "numerals": "structure of the number and measure systems (read off the script)",
    "neighbour_archives": "read archives of other states (Ugarit, Nuzi, Alalakh, Egypt)",
    "geography": "how far apart archives and states were",
    "assumption": "our own working assumption, not a published fact",
    "reading": "the decipherment of the script itself (circular for that script; informed arm only)",
}

# ---------------------------------------------------------------- Mycenaean (Linear B test bed)
# Shared factors (one factor, several statements; weights are per factor, not per statement):
#   M_room    room finds -> kind of good (L3)            M_genre  document genre prior / signature (L3)
#   M_writing unit, measure, sex mark, number size (L2)  M_abund  abundance band prior (L1)
#   M_tog     goods recorded together (L4)               M_offer  offering-list pattern (L4)
#   R*/I*     rules.json labelling functions (L5, L6)    M_onetoone  assignment capacity (L7)
MYC = {
 "A01": ("excavation", {
    "L3_document": c("group", "room -> P(kind | room finds); archive rooms carry no kind", "a tablet from the archive rooms adds 0; a tablet from a magazine or workshop adds s*1[F(g) in room kinds]", "Z193 (pylos_rooms.json)", 1.0, "M_room")}),
 "A02": ("excavation", {
    "L1_inventory": c("label_set", "kinds liquid, foodstuff, vessel", "liquid and vessel kinds exist"),
    "L2_sign": c("likelihood", "liquids share one measure system", "a tie, not a known unit: signs of liquids should carry the same measure sign (the blind arm does not know which measure is liquid)", "W layer", 1.0, "M_writing"),
    "L3_document": c("group", "rooms with pithos benches -> liquid", "merged into the room factor", "Z193", 1.0, "M_room"),
    "L4_together": c("pairwise", "liquids with vessel signs", "storage jars and liquids recorded together", "Z195", 0.7, "M_tog"),
    "L6_word": c("lf", "words before vessel signs -> vessel name / qualifier", "rule R5 (P04, A02, A11)", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R5_vessels")}),
 "A03": ("excavation", {
    "L2_sign": c("likelihood", "VIN stamped on sealings from a jar store", "P(sign on a sealing from a liquid store | g liquid) high; independent of A10 (different sign, different target)", None, None, "M_sealing"),
    "L3_document": c("group", "Wine Magazine -> liquid", "merged into the room factor", "Z193", 1.0, "M_room")}),
 "A04": ("excavation", {
    "L3_document": c("group", "Knossos deposits (RCT, Arsenal) -> vehicle/armour kind", "room factor at Knossos; area codes not mapped yet (Z197)", None, 1.0, "M_room"),
    "L4_together": c("pairwise", "chariot, wheel and armour signs together", "equipment documents", "Z195", 0.7, "M_tog"),
    "L6_word": c("lf", "words before vehicle/armour signs", "rule R4", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R4_equipment")}),
 "A05": ("excavation", {
    "L1_inventory": c("label_set", "word classes craftsman, workplace", "classes exist"),
    "L3_document": c("group", "workshop rooms -> metal/equipment kind", "merged into the room factor; wrong for the NE Workshop tablets (Z193, post hoc)", "Z193", 1.0, "M_room")}),
 "A06": ("iconography", {
    "L1_inventory": c("label_set", "word classes deity, recipient; offering genre", "offering texts exist"),
    "L3_document": c("prior", "offering genre exists, small", "genre prior", "W3-W4", None, "M_genre"),
    "L4_together": c("pairwise", "animals with vessels / liquids", "processions combine animals and vessels", None, 0.5, "M_offer"),
    "L6_word": c("lf", "entries on offering-like documents -> deity/sanctuary", "rule R10 (A06, A07, N06)", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R10_offerings")}),
 "A07": ("excavation", {
    "L1_inventory": c("expectation", "share of religious words", "religious register present but small: E_q[share religious] <= 0.1 + slack"),
    "L3_document": c("prior", "offering genre small", "genre prior", "W3-W4", None, "M_genre"),
    "L6_word": c("lf", "offering entries", "rule R10", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R10_offerings")}),
 "A08": ("zooarch", {
    "L1_inventory": c("prior", "abundance: OVIS/CAP staple, BOS/SUS common, cloth staple", "log prior from the band (goods_inventory.json)", "Z164-Z201 (A layer)", 1.0, "M_abund"),
    "L2_sign": c("likelihood", "staples carry large numbers; livestock carry sex marks", "number-size and sex-mark terms of the writing layer", "Z164, Z191", 1.0, "M_writing"),
    "L3_document": c("prior", "livestock and textile documents common", "genre prior", "W3-W4", None, "M_genre"),
    "L6_word": c("lf", "words before livestock / cloth", "rules R2, R9", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R2_livestock")}),
 "A09": ("iconography", {
    "L1_inventory": c("label_set", "kind vehicle", "vehicles exist"),
    "L4_together": c("pairwise", "chariots with wheels", "equipment documents", "Z195", 0.7, "M_tog"),
    "L6_word": c("lf", "words before vehicle signs", "rule R4", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R4_equipment")}),
 "A10": ("excavation", {
    "L1_inventory": c("prior", "metal rare by count of entries", "abundance band rare", "A layer", 1.0, "M_abund"),
    "L2_sign": c("likelihood", "metal is weighed", "P(weight measure after the sign | metal); merged with N04", "W layer", 1.0, "M_writing"),
    "L3_document": c("prior", "metal-issue documents exist", "genre prior", "W3-W4", None, "M_genre")}),
 "A11": ("excavation", {
    "L1_inventory": c("label_set", "kind vessel (stirrup jar)", "vessels exist"),
    "L4_together": c("pairwise", "stirrup jars with liquids", "positive pair term", "Z195", 0.7, "M_tog"),
    "L6_word": c("lf", "words before vessel signs", "rule R5", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R5_vessels")}),
 "A12": ("geography", {
    "L3_document": c("group", "archive is a document variable; tables are learned per archive", "structural: no pooling of slot tables across archives (G11)", "G11"),
    "L6_word": c("lf", "word in both archives -> not a local name", "rule R11 (G01, A12, N08)", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R11_both_archives")}),
 "P01": ("pictograph", {
    "L2_sign": c("hard", "VIR, MUL = people", "pictograph read directly; definitional in the blind arm"),
    "L5_slot": c("lf", "entry counted with a people sign -> person/worker group", "rule R1", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R1_people_count")}),
 "P02": ("pictograph", {
    "L2_sign": c("hard", "livestock signs = their animals; sex marks", "pictographs are definitional; the sex mark also enters the writing likelihood (M_writing via A08)"),
    "L6_word": c("lf", "words before livestock", "rule R2", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R2_livestock")}),
 "P03": ("pictograph", {
    "L2_sign": c("hard", "BIG, CUR, ROTA = vehicle family", "definitional"),
    "L4_together": c("pairwise", "chariot with wheel", "merged pair term", "Z195", 0.7, "M_tog"),
    "L6_word": c("lf", "words before vehicle signs", "rule R4", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R4_equipment")}),
 "P04": ("pictograph", {
    "L2_sign": c("hard", "*2xxVAS = vessel family", "definitional"),
    "L6_word": c("lf", "words before vessel signs", "rule R5", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R5_vessels")}),
 "P05": ("pictograph", {
    "L2_sign": c("hard", "armour and weapon signs = equipment family", "definitional"),
    "L6_word": c("lf", "words before armour signs", "rule R4", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R4_equipment")}),
 "P06": ("pictograph", {
    "L2_sign": c("hard", "GRA, HORD = grain family; VIN = plant product", "definitional at family level; which grain is which is not")}),
 "P07": ("pictograph", {
    "L2_sign": c("hard", "TELA = cloth", "definitional"),
    "L6_word": c("lf", "words before cloth", "rule R9", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R9_cloth")}),
 "P08": ("pictograph", {
    "L1_inventory": c("label_set", "blind arm: one family 'unidentified goods sign'", "these signs are the unknowns g"),
    "L7_global": c("capacity", "one good per unknown sign, at most one sign per good", "the rows of the assignment", "Z158-Z201", None, "M_onetoone")}),
 "P09": ("numerals", {
    "L2_sign": c("likelihood", "measure signs after numbers", "P(measure | g), the writing layer W", "Z158-Z201 (W)", 1.0, "M_writing"),
    "L5_slot": c("lf", "word with the sum of preceding amounts -> total", "rule R7 (N01, P09)", "Z155, Z207", 1.0, "R7_total"),
    "L7_global": c("hard", "numerals and measure signs are not commodity words; total = sum of entries", "definitional")}),
 "N01": ("neighbour_archives", {
    "L1_inventory": c("label_set", "classes person, settlement, official, total", "the list format implies them"),
    "L5_slot": c("lf", "heading -> settlement/official/heading term; last with sum -> total", "rules R6, R7", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R6_heading")}),
 "N02": ("neighbour_archives", {
    "L3_document": c("prior", "ration genre exists and is common", "genre prior", "W3-W4", None, "M_genre"),
    "L4_together": c("pairwise", "people signs with grain/food signs", "rations: people and staples on one document", "Z195", 0.7, "M_tog"),
    "L5_slot": c("lf", "entries counted in people -> worker groups", "rule R1", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R1_people_count"),
    "L6_word": c("lf", "words before cloth with groups", "rule R9", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R9_cloth")}),
 "N03": ("neighbour_archives", {
    "L3_document": c("prior", "herding genre exists", "genre prior", "W3-W4", None, "M_genre"),
    "L6_word": c("lf", "words before livestock -> herder/settlement", "rule R2", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R2_livestock")}),
 "N04": ("neighbour_archives", {
    "L2_sign": c("likelihood", "metal goes with weight units", "merged with A10 (two roots agree; the table is learned from data, the lore only sets the direction)", "W layer", 1.0, "M_writing"),
    "L3_document": c("prior", "metal-issue genre", "genre prior", "W3-W4", None, "M_genre")}),
 "N05": ("neighbour_archives", {
    "L3_document": c("prior", "equipment inventory genre", "genre prior", "W3-W4", None, "M_genre"),
    "L4_together": c("pairwise", "chariots with wheels", "merged pair term", "Z195", 0.7, "M_tog"),
    "L6_word": c("lf", "words before vehicle/armour -> material/condition qualifier, holder", "rule R4", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R4_equipment")}),
 "N06": ("neighbour_archives", {
    "L3_document": c("prior", "small amounts of 3+ families -> offering genre", "genre signature", "W3-W4", None, "M_genre"),
    "L4_together": c("pairwise", "animals, oil, wine, cloth together in small amounts", "offering pair term", None, 0.5, "M_offer"),
    "L6_word": c("lf", "entries on such documents -> deity/sanctuary/festival", "rule R10", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R10_offerings")}),
 "N07": ("neighbour_archives", {
    "L3_document": c("prior", "grain-only documents with holders -> land genre", "informed arm only in practice: which measure is land is not known blind", "W3-W4", None, "M_genre")}),
 "N08": ("neighbour_archives", {
    "L6_word": c("lf", "titles recur across lists and sites -> official", "rule R11", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R11_both_archives")}),
 "G01": ("assumption", {
    "L6_word": c("lf", "word in both archives -> office/term/goods", "rule R11", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R11_both_archives")}),
 "G02": ("assumption", {
    "L6_word": c("lf", "word before 3+ goods families -> operation", "rule R12", "Z155, Z207-Z208 (no transfer; ceiling 0.27-0.30)", 0.5, "R12_many_goods")}),
 "T01": ("reading", {"L1_inventory": c("label_set", "informed arm: editorial goods families", "the answer key; never a prior for Linear A", "Z153")}),
 "T02": ("reading", {"L6_word": c("lf", "words before AES -> craftsman/owed", "informed rule I1", "Z155", 0.5, "I1_bronze")}),
 "T03": ("reading", {"L3_document": c("prior", "grain-only documents -> land genre", "informed rule I2", "Z155", 0.5, "I2_land")}),
 "T04": ("reading", {"L5_slot": c("lf", "people-counted entries -> groups not individuals", "informed rule I3 replaces R1", "Z155", 0.5, "I3_people_groups")}),
 "T05": ("reading", {"L6_word": c("lf", "offering entries -> deity/sanctuary/festival", "informed rule I4", "Z155", 0.5, "I4_offerings")}),
 "T06": ("reading", {"L4_together": c("pairwise", "OLE with AROM", "informed pair; TOG in goods_inventory", "Z195", 0.7, "M_tog")}),
 "T07": ("reading", {"L3_document": c("prior", "series letter as genre", "informed arm only (series were assigned after reading)", "Z153", None, "M_genre")}),
}

# ---------------------------------------------------------------- Sumerian (ED IIIb test bed)
SUM = {
 "A01": ("excavation", {"L3_document": c("group", "archive = provenience; no rooms", "document-level archive variable only; the room layer is empty for Sumerian", None, None, "S_archive")}),
 "A02": ("excavation", {
    "L1_inventory": c("label_set", "classes workplace, sanctuary, craftsman", "temple household accounts expected"),
    "L3_document": c("prior", "household account genres", "genre prior", None, None, "S_genre")}),
 "A03": ("excavation", {
    "L2_sign": c("likelihood", "rations measured in a capacity system", "bread/grain carry the capacity system (merged with P05)", "Z156", 1.0, "S_writing"),
    "L3_document": c("prior", "ration genre common", "genre prior", None, None, "S_genre"),
    "L4_together": c("pairwise", "people signs with grain/bread", "rations to groups", None, 0.7, "S_tog"),
    "L5_slot": c("lf", "entries counted in people -> worker groups", "rule R1", "Z156", 0.5, "R1_people_count")}),
 "A04": ("zooarch", {
    "L1_inventory": c("prior", "barley staple; sheep/goat staple; fish common", "abundance bands", "Z156 (A layer)", 1.0, "S_abund"),
    "L2_sign": c("likelihood", "staples carry large numbers", "number-size term of the writing layer", "Z156", 1.0, "S_writing"),
    "L3_document": c("prior", "livestock documents common", "genre prior", None, None, "S_genre"),
    "L6_word": c("lf", "words with livestock entries", "rule R2", "Z156", 0.5, "R2_livestock")}),
 "A05": ("iconography", {
    "L1_inventory": c("label_set", "kinds vehicle, weapon; delivery transaction", "these exist")}),
 "A06": ("iconography", {
    "L1_inventory": c("label_set", "classes deity, cult term", "religious register exists"),
    "L3_document": c("prior", "offering genre", "genre prior", None, None, "S_genre"),
    "L6_word": c("lf", "entries on small-amount mixed documents -> deity", "rule R10", "Z156", 0.5, "R10_offerings")}),
 "A07": ("iconography", {"L1_inventory": c("label_set", "transaction classes received/issued", "these exist")}),
 "A08": ("geography", {
    "L3_document": c("group", "city archive as document variable", "per-archive tables", None, None, "S_archive"),
    "L6_word": c("lf", "word in 2+ city archives -> not a local name", "rule R11", "Z156", 0.5, "R11_several_archives")}),
 "A09": ("zooarch", {
    "L1_inventory": c("prior", "wool and cloth staple", "abundance band", "Z156", 1.0, "S_abund"),
    "L3_document": c("prior", "textile documents common", "genre prior", None, None, "S_genre"),
    "L6_word": c("lf", "words with cloth entries", "rule R9", "Z156", 0.5, "R9_cloth")}),
 "A10": ("excavation", {
    "L1_inventory": c("prior", "metal rare by count", "abundance band rare", "Z156", 1.0, "S_abund"),
    "L2_sign": c("likelihood", "metal is weighed", "weight system (merged with P05)", "Z156", 1.0, "S_writing")}),
 "P01": ("pictograph", {
    "L2_sign": c("hard", "SAL, SAG = people", "definitional"),
    "L5_slot": c("lf", "entries with people signs", "rule R1", "Z156", 0.5, "R1_people_count")}),
 "P02": ("pictograph", {
    "L2_sign": c("hard", "livestock pictographs", "definitional"),
    "L6_word": c("lf", "words with livestock entries", "rule R2", "Z156", 0.5, "R2_livestock")}),
 "P03": ("pictograph", {
    "L2_sign": c("hard", "grain, bread bowl, beer jar, oil jar, fish", "definitional at family level"),
    "L4_together": c("pairwise", "bread with beer", "ration pair", None, 0.7, "S_tog")}),
 "P04": ("pictograph", {
    "L2_sign": c("hard", "cloth, fleece, vessel, reed, tree", "definitional"),
    "L6_word": c("lf", "words with vessel/cloth entries", "rules R5, R9", "Z156", 0.5, "R5_vessels")}),
 "P05": ("numerals", {
    "L2_sign": c("likelihood", "counting system per use (discrete, capacity, area, weight)", "the writing layer W: P(system | g); the strongest good-level evidence here and in proto-cuneiform", "Z156, Z192", 1.0, "S_writing"),
    "L5_slot": c("lf", "entry with the sum -> total", "rule R7", "Z156", 1.0, "R7_total"),
    "L7_global": c("hard", "numerals and units are not commodity words; total = sum", "definitional")}),
 "N01": ("neighbour_archives", {
    "L1_inventory": c("label_set", "classes person, settlement, official, total", "list format"),
    "L5_slot": c("lf", "heading -> institution/place/operation; last with sum -> total", "rules R6, R7", "Z156", 0.5, "R6_heading")}),
 "N02": ("neighbour_archives", {
    "L3_document": c("prior", "ration genre", "genre prior", None, None, "S_genre"),
    "L4_together": c("pairwise", "people with bread/beer", "rations", None, 0.7, "S_tog"),
    "L5_slot": c("lf", "people-counted entries -> worker groups", "rule R1", "Z156", 0.5, "R1_people_count")}),
 "N03": ("neighbour_archives", {
    "L3_document": c("prior", "herding genre", "genre prior", None, None, "S_genre"),
    "L6_word": c("lf", "words with livestock -> herder", "rule R2", "Z156", 0.5, "R2_livestock")}),
 "N04": ("neighbour_archives", {
    "L3_document": c("prior", "small amounts of animals and food -> offering genre", "genre signature", None, None, "S_genre"),
    "L6_word": c("lf", "entries on offering documents -> deity/festival", "rule R10", "Z156", 0.5, "R10_offerings")}),
 "N05": ("neighbour_archives", {"L1_inventory": c("label_set", "class held (land tenure)", "no blind rule: which unit is area is known only through P05")}),
 "G01": ("assumption", {"L6_word": c("lf", "word in 2+ archives -> not a name", "rule R11", "Z156", 0.5, "R11_several_archives")}),
 "G02": ("assumption", {"L6_word": c("lf", "word with 3+ goods families -> operation", "rule R12", "Z156", 0.5, "R12_many_goods")}),
 "G03": ("assumption", {"L5_slot": c("lf", "word right after a goods sign -> qualifier", "rule R13", "Z156", 0.5, "R13_after_goods")}),
 "T01": ("reading", {
    "L3_document": c("prior", "Bau household rations", "informed genre prior", None, None, "S_genre"),
    "L5_slot": c("lf", "grain entries on documents with people -> persons", "informed rule I3", "Z156", 0.5, "I3_rations")}),
 "T02": ("reading", {"L5_slot": c("lf", "last word without amount -> transaction/official", "informed rule I1", "Z156", 0.5, "I1_closing_line")}),
 "T03": ("reading", {"L6_word": c("lf", "offering entries -> deity/festival", "informed rule I4", "Z156", 0.5, "I4_offerings")}),
}

# ---------------------------------------------------------------- Minoan (Linear A target; no known answers)
# Shared factors: N_genre (document genre prior x record channel, L3), N_writing (L2), N_tog (L4), N_unitlist (L5),
# N_roles / N_trans / N_places / N_vessels (L6 word rules), N_object (L3 object type), N_reserve (L1).
# Image-derived genre priors enter as attested-or-not (G02) and are multiplied by P(clay | topic) (G03).
MIN = {
 "I01": ("iconography", {
    "L1_inventory": c("label_set", "genre festival/participants; class athlete/participant; bulls (male cattle)", "presence only (G02)"),
    "L2_sign": c("likelihood", "cattle recorded with a male mark", "sex mark term of the writing layer", None, 1.0, "N_writing"),
    "L3_document": c("prior", "festival genre x P(clay | festival), channel perishable", "small on clay: T01 says bull imagery went to the perishable archive", None, None, "N_genre"),
    "L5_slot": c("lf", "persons counted one each in a list -> participants", "the unit-list cue (U8), shared with I02", None, 0.5, "N_unitlist"),
    "L6_word": c("lf", "words heading participant lists -> role/group words", "role-word rule", None, 0.5, "N_roles")}),
 "I02": ("iconography", {
    "L1_inventory": c("label_set", "genre contests; class athlete", "presence only; as likely as I01"),
    "L3_document": c("prior", "contest genre x P(clay | contest), channel unknown", "merged genre factor", None, None, "N_genre"),
    "L5_slot": c("lf", "persons counted one each", "unit-list cue", None, 0.5, "N_unitlist")}),
 "I03": ("iconography", {
    "L1_inventory": c("label_set", "classes officiant, bearer; offering genre", "presence only"),
    "L3_document": c("prior", "offering genre", "merged genre factor", None, None, "N_genre"),
    "L4_together": c("pairwise", "vessels with people", "procession pair", None, 0.5, "N_tog"),
    "L6_word": c("lf", "words before vessel signs on people documents -> bearer/officiant", "role-word rule", None, 0.5, "N_roles")}),
 "I04": ("iconography", {
    "L1_inventory": c("label_set", "festival genre", "presence only"),
    "L3_document": c("prior", "festival genre x channel perishable", "merged genre factor", None, None, "N_genre")}),
 "I05": ("iconography", {
    "L1_inventory": c("label_set", "libation: liquids given to cult; ritual vessels", "presence only"),
    "L3_document": c("prior", "offering genre", "merged genre factor", None, None, "N_genre"),
    "L4_together": c("pairwise", "liquids with vessel signs", "libation pair", None, 0.5, "N_tog"),
    "L6_word": c("lf", "words ligatured with or before vessel signs -> vessel names", "vessel-word rule", None, 0.5, "N_vessels")}),
 "I06": ("iconography", {
    "L1_inventory": c("label_set", "sanctuary place class; votive offerings", "presence only"),
    "L3_document": c("prior", "offering genre", "merged genre factor", None, None, "N_genre"),
    "L4_together": c("pairwise", "goats with offerings", "peak-shrine pair", None, 0.5, "N_tog"),
    "L6_word": c("lf", "words on offering documents and votives -> sanctuary/deity", "place-word rule", None, 0.5, "N_places")}),
 "I07": ("iconography", {
    "L1_inventory": c("label_set", "good saffron; women's work groups", "presence only"),
    "L4_together": c("pairwise", "saffron with women", "work-group pair", None, 0.5, "N_tog")}),
 "I08": ("iconography", {
    "L1_inventory": c("label_set", "work gang with leader", "presence only"),
    "L3_document": c("prior", "rations genre, channel clay", "merged genre factor", None, None, "N_genre"),
    "L4_together": c("pairwise", "people with grain", "rations pair", None, 0.5, "N_tog"),
    "L6_word": c("lf", "words heading people-with-grain documents -> work group / leader", "role-word rule", None, 0.5, "N_roles")}),
 "I09": ("iconography", {
    "L1_inventory": c("label_set", "title class; transaction 'received/delivered'", "presence only"),
    "L6_word": c("lf", "heading words of delivery documents -> transaction/title", "transaction-word rule", None, 0.5, "N_trans")}),
 "I10": ("iconography", {"L1_inventory": c("label_set", "fine cloth, dress", "presence only")}),
 "I11": ("iconography", {"L1_inventory": c("label_set", "fish possible; sea trade", "presence only")}),
 "I12": ("iconography", {
    "L1_inventory": c("label_set", "feasting", "presence only"),
    "L3_document": c("prior", "feasting issues, channel clay", "merged genre factor", None, None, "N_genre"),
    "L4_together": c("pairwise", "food and drink with vessels", "feasting pair", None, 0.5, "N_tog")}),
 "I13": ("iconography", {"L1_inventory": c("label_set", "honey possible", "presence only")}),
 "A01": ("excavation", {
    "L1_inventory": c("prior", "metal rare by count; ivory possible", "abundance band rare", None, 1.0, "N_abund"),
    "L2_sign": c("likelihood", "metal is weighed", "weight measure after the sign (Linear A: talent sign *118, I9)", None, 1.0, "N_writing")}),
 "A02": ("excavation", {"L1_inventory": c("label_set", "metal objects, double axes", "presence only")}),
 "A03": ("excavation", {
    "L2_sign": c("likelihood", "livestock with young/sex distinctions", "merged with A01 into the writing factor (same root, same layer)", None, 1.0, "N_writing")}),
 "A04": ("excavation", {"L1_inventory": c("expectation", "share of religious words", "religious register present, small: E_q[share religious] <= 0.1 + slack")}),
 "A05": ("excavation", {
    "L3_document": c("group", "object type: stone/metal votive -> religious words", "dedicatory texts on votive objects, not clay accounts (cf. W4: the formula is on votive objects)", None, 1.0, "N_object")}),
 "T01": ("reading", {"L3_document": c("prior", "record channel: bull/cult topics perishable", "target-derived; informed arm only", "I2", None, "N_channel")}),
 "G01": ("assumption", {"L1_inventory": c("prior", "'other/unattested' label with reserved mass", "open world: lack of lore is not absence", None, None, "N_reserve")}),
 "G02": ("assumption", {"L1_inventory": c("prior", "image themes attested-or-not", "number of works does not raise the prior", None, None, "N_reserve")}),
 "G03": ("assumption", {"L3_document": c("prior", "P(topic on clay) = P(topic) x P(clay | topic)", "channel field of each statement", None, None, "N_channel")}),
}

# What a statement of each kind says about layers it does not encode (the 'none' reasons).
def none_reason(sid, layer):
    p = sid[0]
    if layer == "L7_global":
        return "adds no constraint on the whole assignment; one-to-one comes from P08/P05 (the unknowns) and is shared by all"
    if p == "A":
        return {"L2_sign": "a find says nothing about how a sign is written",
                "L5_slot": "a find says nothing about where a word stands in an entry"}.get(
                layer, "this find has no observable consequence on this layer")
    if p == "P":
        return "a pictograph fixes the sign it depicts; its other effects run through rules on other layers"
    if p == "N":
        return "a neighbour-archive pattern constrains document format and word classes, not this layer"
    if p == "G":
        return "a working assumption; it acts only on the layers where it is encoded"
    if p == "T":
        return "text-derived; encoded only where its informed rule acts"
    if p == "I":
        return "an image shows that an activity existed; it says nothing observable on this layer"
    return "no observable"

def build(stmts, table, culture):
    rows, errors = [], []
    ids = [s["id"] for s in stmts]
    for s in stmts:
        if s["id"] not in table:
            errors.append(f"{culture} {s['id']}: no encoding"); continue
        root, cells = table[s["id"]]
        if root not in ROOTS: errors.append(f"{culture} {s['id']}: unknown root {root}")
        full = {}
        for L in LAYERS:
            if L in cells:
                cell = cells[L]
                if cell["form"] not in FORMS: errors.append(f"{culture} {s['id']} {L}: bad form")
                full[L] = cell
            else:
                full[L] = n(none_reason(s["id"], L))
        arm = "informed" if s["id"].startswith("T") or root == "reading" else "blind"
        rows.append({"id": s["id"], "culture": culture, "status": s["status"], "root": root, "arm": arm,
                     "observable": s.get("observable"), **({"channel": s["channel"]} if "channel" in s else {}), "layers": full})
    for k in table:
        if k not in ids: errors.append(f"{culture} {k}: encoded but not a statement")
    return rows, errors

def merges(rows):
    """Factors shared by several statements: one factor, its statements and their roots."""
    f = {}
    for r in rows:
        for L, cell in r["layers"].items():
            if "factor_id" in cell:
                key = f"{r['culture']}:{L}:{cell['factor_id']}"
                f.setdefault(key, {"statements": [], "roots": set()})
                f[key]["statements"].append(r["id"]); f[key]["roots"].add(r["root"])
    return {k: {"statements": v["statements"], "roots": sorted(v["roots"])} for k, v in sorted(f.items())}

def double_count_check(rows):
    """Two statements with the same root on the same layer must share a factor_id or target different labels."""
    bad = []
    by = {}
    for r in rows:
        for L, cell in r["layers"].items():
            if cell["form"] in ("none", "label_set", "hard"): continue
            by.setdefault((r["culture"], r["root"], L), []).append((r["id"], cell.get("factor_id"), cell["target"]))
    for key, lst in by.items():
        unmerged = [x for x in lst if x[1] is None]
        if len(unmerged) > 1:
            bad.append({"culture": key[0], "root": key[1], "layer": key[2], "statements": [x[0] for x in unmerged],
                        "note": "same root, same layer, separate factors: check targets differ"})
    return bad

def other_sources():
    """Lore files that are not statements, and the linguistic (word-statistics) factors."""
    return {
     "goods_inventory.present/absent": c("label_set", "L1_inventory", "present goods are labels; absent goods are removed (hard only if the absence is definitional, else prior -inf replaced by a strong negative prior)", "Z159-Z162"),
     "goods_inventory.abundance": c("prior", "L1_inventory", "band rare/common/staple -> expected share of uses; enters as log prior per sign use (A layer)", "Z164-Z201", 1.0),
     "goods_inventory.together / goods_relations": c("pairwise", "L4_together", "pair term 0.7 vs share (C layer); dropped by Z197 outside Pylos", "Z195-Z197", 0.7),
     "pylos_rooms.json": c("group", "L3_document", "P(kind | room) summed over the room's tablets; inclusive arm for room 38", "Z193-Z198", 1.0),
     "rules.json": c("lf", "L5_slot / L6_word", "each rule is one labelling function over word types; statements it lists are merged into it", "Z155, Z207-Z208", 0.5),
     "concepts.json": c("label_set", "L1_inventory", "word-class inventory (person/place/transaction/religious/goods and sub-concepts)"),
     "evidence_store (linguistic priors)": {
        "list": c("likelihood", "L5_slot", "word in a list entry before an amount: P(slot | class), learned inside the archive (G11)"),
        "unit list": c("likelihood", "L5_slot", "entry counted 1 in a list of single units: persons in head-count lists (U8)"),
        "entry slot": c("likelihood", "L5_slot", "heading / entry / last: P(slot | class)"),
        "bench": c("likelihood", "L6_word", "calibrated bench rate for the word's pattern"),
        "anchor": c("hard", "L6_word", "known-answer words (anchors) fixed; never literature anchors in the paper"),
        "usage": c("likelihood", "L6_word", "usage profile over documents"),
        "findspot": c("group", "L3_document", "findspot -> document genre (I5, K1)"),
        "people count": c("likelihood", "L5_slot", "word counted with a people sign"),
        "logogram": c("likelihood", "L6_word", "goods family the word precedes"),
        "frequency": c("likelihood", "L6_word", "document count (persons on fewer documents, G27)"),
        "vessel name": c("likelihood", "L6_word", "word ligatured or before a vessel sign"),
        "arithmetic": c("hard", "L7_global", "total = sum of entries"),
        "derivation": c("pairwise", "L6_word", "final-sign siblings share a stem class (R26)"),
     },
    }

def main():
    out = {"_about": "Every lore statement encoded at every layer of the evidence tree. Built by analysis/co/factor_map.py; method in notes/method-evidence-tree.md. Cells with form 'none' give the reason the statement predicts nothing on that layer.",
           "layers": LAYERS, "forms": FORMS, "roots": ROOTS, "rows": [], "errors": []}
    for culture, table in (("mycenaean", MYC), ("sumerian", SUM), ("minoan", MIN)):
        stmts = json.load(open(os.path.join(D, culture, "statements.json")))["statements"]
        rows, errs = build(stmts, table, culture)
        out["rows"] += rows; out["errors"] += errs
    out["merged_factors"] = merges(out["rows"])
    out["double_count_flags"] = double_count_check(out["rows"])
    out["other_sources"] = other_sources()
    cnt = {}
    for r in out["rows"]:
        for L, cell in r["layers"].items():
            cnt.setdefault(L, {}).setdefault(cell["form"], 0); cnt[L][cell["form"]] += 1
    out["counts"] = cnt
    json.dump(out, open(os.path.join(D, "factor_map.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{len(out['rows'])} statements x {len(LAYERS)} layers; errors {len(out['errors'])}; "
          f"merged factors {len(out['merged_factors'])}; double-count flags {len(out['double_count_flags'])}")
    for e in out["errors"]: print("ERROR", e)
    for f in out["double_count_flags"]: print("FLAG", f)
    for L in LAYERS: print(L, cnt.get(L))
    if out["errors"]: sys.exit(1)

if __name__ == "__main__":
    main()
