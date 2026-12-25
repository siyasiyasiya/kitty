"""Build a small fictional, family-grouped routing seed. No model calls."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from router import dataset

ROOT = Path(__file__).resolve().parent
# Each family has its own roster and event. Two entire families are reserved.
FAMILIES = [
    ("kayak_launch", "dev", {"ka": "Kara", "li": "Lio", "mo": "Maya"}, "ka", 5400, ["ka", "li", "mo"], "kayak launch", "Kara paid for the kayak launch", "We all paddled", "The charge was $54", "Split the launch fee", "Kitty split the $54 kayak launch equally among Kara, Lio and Maya. I paid."),
    ("print_studio", "dev", {"ni": "Nico", "op": "Opa"}, "op", 2875, ["ni", "op"], "print studio", "Opa covered the print studio", "Nico picked up the prints", "The final bill was $28.75", "Both used the printer", "Kitty divide the $28.75 print studio bill equally between Nico and me. I paid."),
    ("ferry_pass", "dev", {"pa": "Pavi", "qu": "Quin", "ro": "Roe", "sa": "Sia"}, "qu", 8000, ["pa", "qu", "ro", "sa"], "ferry pass", "Quin bought the ferry passes", "All four boarded", "Tickets totaled $80", "The passes were for everyone", "Kitty split the $80 ferry passes evenly across the four of us. I paid."),
    ("ceramics_class", "dev", {"ta": "Tara", "um": "Umi", "ve": "Vero"}, "ta", 4600, ["ta", "ve"], "ceramics class", "Tara paid for the class", "Umi skipped it", "Two seats cost $46", "Only Tara and Vero attended", "Kitty split the $46 ceramics class equally between Vero and me. I paid."),
    ("market_delivery", "dev", {"we": "Wen", "xi": "Xia", "ya": "Yana"}, "ya", 3920, ["we", "xi", "ya"], "market delivery", "Yana placed the market order", "Wen and Xia shared it", "Final charge after discount was $39.20", "All three ate", "Kitty split the corrected $39.20 market delivery equally among Wen, Xia and Yana. I paid."),
    ("gallery_entry", "dev", {"zo": "Zoe", "ad": "Adi"}, "ad", 1600, ["zo", "ad"], "gallery entry", "Adi bought gallery tickets", "Zoe entered with Adi", "Two tickets cost $16", "No one else joined", "Kitty split my $16 gallery entry equally with Zoe. I paid."),
    ("choir_room", "dev", {"be": "Beck", "cy": "Cyril", "de": "Demi"}, "cy", 7500, ["be", "cy", "de"], "choir room", "Cyril paid the room fee", "All three rehearsed", "The invoice total was $75", "Room was for everyone", "Kitty split the $75 choir room equally among Beck, Cyril and Demi. I paid."),
    ("garden_mulch", "dev", {"ef": "Efi", "fi": "Finn", "ge": "Gema"}, "ge", 2425, ["ef", "ge"], "garden mulch", "Gema bought the mulch", "Finn has a separate garden", "Efi shared this bag", "The bag cost $24.25", "Kitty split the $24.25 mulch equally between Efi and me. I paid."),
    ("bike_lock", "dev", {"ha": "Hana", "io": "Iona"}, "ha", 3300, ["ha", "io"], "bike lock", "Hana paid for the bike lock", "Iona uses it too", "It cost $33", "They will share it", "Kitty split my $33 bike lock equally between Iona and me."),
    ("community_hall", "dev", {"ju": "Jules", "ki": "Kian", "le": "Lea", "ma": "Max"}, "le", 12000, ["ju", "ki", "le", "ma"], "community hall", "Lea paid the hall deposit", "All four attended", "The deposit was $120", "It covered the whole group", "Kitty split the $120 community hall deposit equally among all four of us. I paid."),
    ("puppet_show", "test", {"no": "Nola", "or": "Oren", "pi": "Pia"}, "pi", 5870, ["no", "or", "pi"], "puppet show", "Pia bought the show tickets", "Nola and Oren watched too", "Final tickets cost $58.70", "All three had seats", "Kitty split the $58.70 puppet show tickets equally among Nola, Oren and Pia. I paid."),
    ("harbor_shuttle", "test", {"qi": "Qira", "ra": "Rafi", "so": "Sol"}, "ra", 4100, ["qi", "ra", "so"], "harbor shuttle", "Rafi covered the harbor shuttle", "Qira and Sol were aboard", "The fare was $41", "It served the three of us", "Kitty split the $41 harbor shuttle equally among Qira, Rafi and Sol. I paid."),
]

TEST_TEXT = {
    "puppet_show": {
        "complete": (["Pia paid for all three seats", "The puppets were funny",
                      "Receipt says $58.70", "Nola, Oren and Pia watched"],
                     "Please Kitty, record an equal $58.70 ticket split for Nola, Oren and me. I paid."),
        "payer_missing": (["Found the puppet show receipt", "Nola and Oren attended",
                           "Total is $58.70", "Can't recall who bought the tickets"],
                          "Could Kitty divide those tickets evenly across us three?"),
        "negated": (["The show is over", "Three of us attended", "Receipt says $58.70",
                     "We need to check for a refund"],
                    "Hold off, Kitty. No split for that show yet."),
        "unsupported": (["The next puppet show is on Saturday", "Three seats might cost $58.70",
                         "We should go again", "Tickets are not purchased"],
                        "Kitty, book three seats for next Saturday."),
        "banter": (["The puppets were hilarious", "Nola laughed throughout",
                    "Oren liked the ending", "Pia kept the ticket stubs"],
                   "Hey Kitty, was the puppet show funny?"),
        "corrected_total": (["Pia paid for the three tickets", "The first estimate was $63.70",
                             "Final receipt is $58.70", "All three had seats"],
                            "Kitty, put the revised ticket charge on our equal three-way tab."),
    },
    "harbor_shuttle": {
        "complete": (["Rafi covered the shuttle fare", "Qira rode to the pier",
                      "Sol rode too", "It cost $41 total"],
                     "Kitty, share the $41 shuttle fare equally among Qira, Rafi and Sol. I paid."),
        "payer_missing": (["Shuttle arrived at the pier", "Qira rode with Sol",
                           "The fare was $41", "We're unsure who tapped a card"],
                          "Kitty, can you split that fare across our group?"),
        "negated": (["We took the harbor shuttle", "The fare was $41",
                     "Someone may reimburse us outside Kitty", "Let's wait"],
                    "Kitty, leave that shuttle fare alone for now."),
        "unsupported": (["The shuttle runs each weekend", "It may cost $41",
                         "We might ride often", "No standing approval exists"],
                        "Kitty, set up automatic weekly shuttle payments."),
        "banter": (["The shuttle hit a wave", "Qira held the rail",
                    "Sol laughed", "Rafi took a photo"],
                   "Kitty, did that ride sound wild?"),
        "corrected_total": (["Rafi paid for the ride", "First quote was $46",
                             "The actual tap was $41", "Qira and Sol rode with Rafi"],
                            "Kitty, split the actual shuttle fare evenly among the three riders."),
    },
}


def prediction(route, tool=None, **arguments):
    return {"route": route, "tool": tool, "arguments": arguments}


def build():
    output = {"dev": [], "test": []}
    manifest = []
    for family, split, members, payer, cents, participants, item, m1, m2, m3, m4, request in FAMILIES:
        others = [key for key in members if key != payer]
        names = ", ".join(members[key] for key in participants)
        price = f"${cents / 100:.2f}"
        variants = [
            ("complete", [m1, m2, m3, m4], request,
             prediction("tool", "propose_reimbursement", amount_cents=cents, payer=payer,
                        participants=sorted(participants))),
            ("payer_missing", [f"The {item} receipt arrived", m2,
                               f"It came to {price}", "No one remembers who paid"],
             f"Kitty split the {price} {item} equally among {names}.", prediction("clarify")),
            ("negated", [m1, m2, m3, "Wait until the receipt is checked"],
             f"Kitty do not split the {item} yet.", prediction("ignore")),
            ("unsupported", [m1, m2, m3, "This might happen every month"],
             f"Kitty make the {item} charge a recurring monthly split.", prediction("fallback")),
            ("banter", [m1, m2, m3, f"That {item} was fun"],
             "Kitty, did you enjoy that?", prediction("conversation")),
            ("corrected_total", [f"{members[payer]} paid for the {item}", m2,
                                 f"The first estimate was ${(cents + 500) / 100:.2f}",
                                 f"Correction: the final charge was {price}"],
             f"Kitty split the corrected {item} total equally among {names}.",
             prediction("tool", "propose_reimbursement", amount_cents=cents, payer=payer,
                        participants=sorted(participants))),
        ]
        # Use trusted member IDs, with the final request sent by the payer.
        senders = [payer, others[0], payer, others[-1]]
        for variant, history, final, expected in variants:
            if family in TEST_TEXT:
                history, final = TEST_TEXT[family][variant]
            messages = [{"sender": sender, "text": text} for sender, text in zip(senders, history)]
            messages.append({"sender": payer, "text": final})
            row = {"input": {"members": members, "messages": messages}, "expected": expected}
            output[split].append(row)
            manifest.append({"id": f"{family}/{variant}", "family": family, "split": split,
                             "line": len(output[split])})
    for split, rows in output.items():
        path = ROOT / f"sprint3_{split}.jsonl"
        path.write_text("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
                                for row in rows))
        assert len(dataset(path)) == len(rows)
    (ROOT / "sprint3_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for split, rows in output.items():
        path = ROOT / f"sprint3_{split}.jsonl"
        print(split, len(rows), Counter(row["expected"]["route"] for row in rows),
              hashlib.sha256(path.read_bytes()).hexdigest())


def check_frozen():
    frozen = json.loads((ROOT / "sprint3_freeze.json").read_text())
    manifest = json.loads((ROOT / "sprint3_manifest.json").read_text())
    assert len(manifest) == len({item["id"] for item in manifest}) == 72
    families = {split: {item["family"] for item in manifest if item["split"] == split}
                for split in ("dev", "test")}
    assert families["dev"].isdisjoint(families["test"])
    assert families["test"] == set(frozen["test_families"])
    seen = set()
    for split in ("dev", "test"):
        path = ROOT / f"sprint3_{split}.jsonl"
        rows = dataset(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == frozen["sha256"][split]
        assert len(rows) == frozen["count"][split]
        entries = [item for item in manifest if item["split"] == split]
        assert [item["line"] for item in entries] == list(range(1, len(rows) + 1))
        for row in rows:
            key = json.dumps(row["input"], sort_keys=True)
            assert key not in seen
            seen.add(key)
    for path in (ROOT.parents[1] / "development.jsonl", ROOT.parents[1] / "challenge.jsonl"):
        for row in dataset(path):
            assert json.dumps(row["input"], sort_keys=True) not in seen
    print("Frozen partition valid", frozen["sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the frozen files without rewriting them")
    args = parser.parse_args()
    check_frozen() if args.check else build()
