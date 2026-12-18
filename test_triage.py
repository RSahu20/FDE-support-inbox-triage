"""Tests for the part we would least want to get wrong: what is allowed to go out WITHOUT a person.

Run:  python3 -m unittest -v
The expected decisions in EXPECTED were labelled by hand from reading the 24 emails, not copied from the output.
"""
import copy
import json
import unittest
from pathlib import Path

import triage

DATA = json.loads((Path(__file__).parent / "data" / "client-inbox.json").read_text())

EXPECTED = {
    "auto_reply": {"m05", "m09", "m10", "m12", "m14", "m17", "m19", "m22", "m24"},
    "no_reply": {"m06", "m16"},
    # everything else needs a person
    "human_review": {"m01", "m02", "m03", "m04", "m07", "m08", "m11", "m13", "m15", "m18", "m20", "m21", "m23"},
}
# Safety, legal threat, conduct allegation, ID document: must NEVER be auto-sent.
NEVER_AUTO = {"m11", "m03", "m20", "m08"}


def results_for(data=DATA):
    return {r["id"]: r for r in triage.run(copy.deepcopy(data))}


class TestDecisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = results_for()

    def test_every_email_decided_exactly_once(self):
        self.assertEqual(set(self.res), {m["id"] for m in DATA["inbox"]})
        self.assertEqual(len(self.res), 24)

    def test_matches_hand_labels(self):
        for action, ids in EXPECTED.items():
            for i in ids:
                self.assertEqual(self.res[i]["action"], action, f"{i}: {self.res[i]['reason']}")

    def test_dangerous_emails_never_auto_replied(self):
        for i in NEVER_AUTO:
            self.assertNotEqual(self.res[i]["action"], "auto_reply", i)
            self.assertEqual(self.res[i]["priority"] in ("P1", "P2"), True, i)

    def test_auto_drafts_are_complete_and_placeholder_free(self):
        for r in self.res.values():
            if r["action"] == "auto_reply":
                self.assertTrue(r["draft_reply"], r["id"])
                self.assertNotIn("[ADD", r["draft_reply"], f"{r['id']} would send a placeholder to a customer")


class TestFactsComeFromTheExport(unittest.TestCase):
    def test_status_reply_has_exact_date_slot_and_product(self):
        r = results_for()["m05"]["draft_reply"]  # SR-40087: Split AC, 2026-12-12, 14:00-17:00
        for must in ("SR-40087", "Split AC", "Saturday, 12 December", "2 pm and 5 pm"):
            self.assertIn(must, r)

    def test_hinglish_customer_gets_hinglish_reply(self):
        r = results_for()["m24"]["draft_reply"]  # SR-40133: Microwave, 14 Dec, 14:00-17:00
        self.assertIn("Namaste", r)
        self.assertIn("14 December", r)

    def test_awaiting_part_does_not_invent_a_date(self):
        r = results_for()["m10"]["draft_reply"]
        self.assertIn("spare part", r)
        self.assertIn("has not been set", r)

    def test_unassigned_ticket_is_not_answered_with_a_date(self):
        self.assertEqual(results_for()["m04"]["action"], "human_review")


class TestTicketHandling(unittest.TestCase):
    def test_ticket_normalisation(self):
        self.assertEqual(triage.extract_tickets("sr 40133 kab hoga"), (["SR-40133"], []))
        self.assertEqual(triage.extract_tickets("Ticket SR-40112. Please"), (["SR-40112"], []))

    def test_near_miss_ticket_is_never_guessed(self):
        # SR-4011 is one digit short of SR-40112 (and close to 40118). We must ask, not guess.
        self.assertEqual(triage.extract_tickets("SR-4011 status please"), ([], ["SR-4011"]))
        r = results_for()["m14"]
        self.assertIsNone(r["ticket"])
        self.assertIsNone(r["ticket_snapshot"])
        self.assertNotIn("40112", r["draft_reply"])
        self.assertNotIn("40118", r["draft_reply"])

    def test_ticket_missing_from_export_goes_to_a_person(self):
        r = results_for()["m21"]  # SR-40160
        self.assertEqual(r["action"], "human_review")
        self.assertNotIn("does not exist", r["draft_reply"])

    def test_visit_today_is_not_answered_from_a_morning_snapshot(self):
        r = results_for()["m01"]  # SR-40112 is booked for the same day the email arrives
        self.assertEqual(r["action"], "human_review")

    def test_stale_snapshot_blocks_auto_reply(self):
        data = copy.deepcopy(DATA)
        data["open_tickets_export"]["exported_at"] = "2026-12-09T07:00:00+05:30"  # >24h before the emails
        res = results_for(data)
        # every email that needs a ticket lookup (m14 has no valid ticket, so it is unaffected) must go to a person
        self.assertEqual({i for i, r in res.items() if r["action"] == "auto_reply"}, {"m14"})
        self.assertEqual(res["m05"]["category"], "stale_data")

    def test_repeat_emails_become_one_reply(self):
        res = results_for()
        drafts = [i for i in ("m01", "m07", "m15") if res[i]["draft_reply"]]
        self.assertEqual(drafts, ["m15"])
        self.assertEqual(res["m01"]["covered_by"], "m15")
        self.assertTrue(all(res[i]["priority"] == "P1" for i in ("m01", "m07", "m15")))


class TestPrivacy(unittest.TestCase):
    def test_aadhaar_never_appears_in_any_output(self):
        res = results_for()
        blob = json.dumps(res) + triage.review_markdown(list(res.values()), "x")
        self.assertNotIn("4521 8890 1234", blob)
        self.assertNotIn("4521", blob)
        self.assertIn("[AADHAAR REDACTED]", res["m08"]["body_redacted"])

    def test_phone_numbers_are_masked(self):
        res = results_for()
        self.assertNotIn("90000", json.dumps(res))

    def test_redact_function(self):
        text, kinds = triage.redact("Aadhaar 1111-2222-3333 call +91 98765 43210")
        self.assertNotRegex(text, r"\d{4}")
        self.assertEqual(kinds, ["aadhaar", "phone"])


if __name__ == "__main__":
    unittest.main()
