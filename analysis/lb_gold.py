"""Gold word kinds for frequent Knossos and Pylos Linear B words (standard Mycenaean readings; stable reference
knowledge, coarse classes only). Used as the answer key for blind tests of meaning-assignment methods.
Kinds: person, place (incl. ethnics), title (occupations, officials, classes of people), goods (commodities,
objects, materials, land), transaction (totals, debts, deliveries, leases, allotments), function (verbs,
prepositions, connectives), religious (deities, sanctuaries, cult personnel), qualifier (adjectives)."""
G = {
 "person": "we-da-ne-wo we-we-si-jo u-ta-jo u-ta-jo-jo we-we-si-jo-jo di-wi-je-we a-pi-me-de-o a-ke-o-jo o-na-se-u a-ka-ma-wo "
           "pa-qo-si-jo re-u-ka-ta a-pi-qo-ta ko-ma-we-to a-ko-so-ta a-ko-so-ta-o ke-re-te-u du-ni-jo we-te-re-u a-pi-a2-ro "
           "mi-ru-ro pa-na-re-jo wi-na-jo a-tu-ko a3-ti-jo-qo e-do-mo-ne-u",
 "place": "pa-i-to ku-ta-to da-*22-to ru-ki-to su-ri-mo ra-su-to tu-ri-so ku-do-ni-ja a-mi-ni-so me-ta-pa ro-u-so pi-*82 "
          "ka-ra-do-ro pu-ro ko-no-so se-to-i-ja u-ta-no pe-to-no a-ke-re-wa ri-jo-no e-ra qa-ra da-wo e-ko-so do-ti-ja ti-ri-to "
          "ra-to tu-ni-ja pu-so ri-jo su-ki-ri-ta pa-ki-ja-na pa-ki-ja-si re-u-ko-to-ro pu-na-so a-si-ja-ti-ja a-pu2-we ro-o-wa "
          "ku-pi-ri-jo ru-ki-ti-jo pa-i-ti-ja ko-no-si-jo ko-no-si-ja ro-u-si-jo da-mi-ni-jo u-ru-pi-ja-jo a-mi-ni-si-ja ra-wa-ke-si-jo",
 "title": "ko-wo ko-wa do-e-ro do-e-ra ka-ke-we ka-ke-u po-me po-me-ne e-qe-ta ko-re-te po-ro-ko-re-te te-re-ta ra-pte ra-pte-re "
          "su-qo-ta-o e-re-ta ka-ma-e-u ko-to-no-o-ko ka-na-pe-u qa-si-re-u da-mo a-ze-ti-ri-ja ri-ne-ja-o po-ku-ta a-ke-ro "
          "qo-u-ko-ro ku-re-we a-ni-ja-pi",
 "goods": "pe-mo pe-ma ko-to-na ko-to-na-o pa-we-a ka-ko ko-ri-ja-do-no pte-re-wa e-ra3-wo ri-no a-mo-ta e-ri-ka ta-ra-nu "
          "e-re-pa-te pa-ka-na o-po-qo to-pe-za ka-ma wo-wo wo-ka a-ma ka-pa-ti-ja i-qi-ja pu-ri",
 "transaction": "to-so to-sa to-so-de to-sa-de o-pe-ro a-pu-do-si o-na-to o-na-ta e-to-ni-jo do-so-mo ta-ra-si-ja qe-te-o "
                "o-u-di-do-si de-do-me-na o-pa",
 "function": "pa-ro e-ke e-ke-qe o-da-a2 o-pi e-ko-te e-ko-si o-u-qe po-si me-ta-qe e-ne-ka e-ko-to au-de-pi",
 "religious": "te-o-jo pa-si-te-o-i po-se-da-o-ne po-ti-ni-ja di-we i-je-re-ja i-je-re-u te-o qe-ra-si-ja di-wo te-o-i",
 "qualifier": "me-zo-e me-zo-a2 me-u-jo-a2 me-u-jo-e ke-ke-me-na ke-ke-me-na-o ki-ti-me-na ne-wa ne-wo pa-ra-ja pa-ra-jo "
              "a-ja-me-na a-ja-me-no me-zo me-wi-jo-e me-wi-jo e-re-pa-te-jo re-u-ko-nu-ka wa-na-ka-te-ro e-re-u-te-ra "
              "a-ra-ro-mo-te-me-na te-mi-dwe-ta o-da-twe-ta wi-ri-ni-jo wi-ri-ne-o a-ra-ru-wo-a"}
GOLD = {w: k for k, L in G.items() for w in L.split()}
# 8 Dec (plan P0): words with 6+ uses that were not yet covered, standard readings only; doubtful ones left out
_ADD = {
 "place": "ma-ro-pi *56-ko-we ra-ja ti-mi-to a-ke-e wa-no-jo da-we-u-pi",
 "person": "a-ta-o pe-ri-qo-te-jo wa-na-ta-jo",
 "title": "ke-ro-si-ja qa-si-re-wi-ja ke-ki-de mo-ro-qa me-ri-te-wo",
 "goods": "tu-na-no po-ni-ki-jo di-pa ko-ru-to ko-u-ra a-ni-ja o-pi-i-ja-pi",
 "transaction": "o-no o-na a-ko-ra a-ta-ra-si-jo",
 "function": "pe-i pe-re wo-ze-qe o-ka",
 "religious": "po-ti-ni-ja-we-jo",
 "qualifier": "me-no we-te-i-we-te-i pa-ko-we po-ni-ki-ja we-ka-ta a-ro2-a a-no-wo-to ku-te-se-jo ke-ra-ja-pi",
}
for _k, _s in _ADD.items():
    for _w in _s.split(): GOLD.setdefault(_w, _k)
# The Linear B counterparts of KU-RO, PO-TO-KU-RO and KI-RO, which never receive a list vote in Linear A: left out of the
# targets when the list clue is calibrated. All other transaction and function words are targets (Z320, 15 Dec).
TOTAL_WORDS = {"to-so", "to-sa", "to-so-de", "to-sa-de", "o-pe-ro"}
