import json
import unittest

from intake import process

BASE = {"id": "A", "name": "Foo AG", "email": "a@foo.example", "website": "https://foo.example",
        "stage": "Early", "description": "Robots that sort glass bottles."}
OTHER = {"id": "B", "name": "Bar", "email": "b@bar.example", "website": "https://bar.example",
         "stage": "Growth", "description": "Online language lessons for hospital nurses."}


def status_of_second(**changes):
    return process([BASE, {**OTHER, **changes}])[1]["status"]


class Rules(unittest.TestCase):
    def test_three_samples(self):
        with open("submissions.json", encoding="utf-8") as f:
            result = process(json.load(f))
        self.assertEqual([r["status"] for r in result], ["ready", "needs_info", "duplicate"])
        self.assertEqual(result[2]["related_to"], "S-001")

    def test_different_startups_are_both_ready(self):
        self.assertEqual(status_of_second(), "ready")

    def test_two_signals_make_a_duplicate(self):
        self.assertEqual(status_of_second(name="FOO", description=BASE["description"]), "duplicate")
        self.assertEqual(status_of_second(name="FOO", website="www.foo.example/en"), "duplicate")

    def test_one_signal_goes_to_a_person(self):
        self.assertEqual(status_of_second(name="Foo GmbH"), "human_review")
        self.assertEqual(status_of_second(website="http://foo.example"), "human_review")
        self.assertEqual(status_of_second(description=BASE["description"]), "human_review")

    def test_closest_match_wins(self):
        weak = {**OTHER, "id": "W", "name": "Foo"}
        copy = {**BASE, "id": "C"}
        self.assertEqual(process([weak, BASE, copy])[2]["related_to"], "A")

    def test_unknown_stage_goes_to_a_person(self):
        self.assertEqual(status_of_second(stage="Seed"), "human_review")

    def test_missing_or_null_is_asked_for(self):
        self.assertEqual(status_of_second(stage=None), "needs_info")
        self.assertEqual(status_of_second(email="  "), "needs_info")


if __name__ == "__main__":
    unittest.main()
