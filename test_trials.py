from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app, examples
from engine import analyze
from formats import digest
from test_runtime import HEAD


class Decisions(TestCase):
    def setUp(self):
        self.group, self.blank, *self.others = list(examples()["cases"].values())
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.answer = {
            "choice": "investigate",
            "reason": "Check migration record",
            "confidence": 65,
            "cites": ["E1", "E3"],
        }

    def submit(self, c, **change):
        return self.client.post(
            "/respond",
            headers=HEAD,
            json={"case": c, "snapshot": digest(c), "response": {**self.answer, **change}},
        )

    def combine(self, files):
        return self.client.post("/cohort", headers=HEAD, json={"cases": files})

    def test_blind_until_response(self):
        for case in [self.blank, *self.others]:
            self.assertFalse(case["trials"])
            resp = analyze(case)
            self.assertEqual(resp["phase"], "blind")
            self.assertIsNone(resp["cue"])
            self.assertEqual(resp["pairs"], [])
            self.assertEqual(resp["totals"]["pairs"], 0)

    def test_same_evidence_both_arms_all_families(self):
        for c in [self.blank, *self.others]:
            cues = []
            for arm in "AB":
                with patch("extensions.secrets.choice", return_value=arm):
                    res = self.submit(c).raise_for_status().json()
                self.assertEqual(res["review"]["phase"], "context")
                cues.append(res["review"]["cue"])
                out = (
                    self.submit(res["case"], choice="escalate", confidence=80, cites=["E2"])
                    .raise_for_status()
                    .json()
                )
                self.assertEqual(out["case"]["evidence"], c["evidence"])
                self.assertEqual(out["review"]["phase"], "debrief")
                self.assertEqual(out["case"]["trials"][0]["first"], self.answer)
                p = out["review"]["pairs"][0]
                self.assertEqual((p["dropped"], p["added"], p["delta"]), (2, 1, 15))
                self.assertEqual(p["toward"], arm == "B")
                self.assertEqual(self.submit(out["case"]).status_code, 422)
            self.assertNotEqual(cues[0], cues[1])

    def test_invalid_citations_reasons_and_confidence(self):
        for change in [
            dict(cites=[]),
            dict(cites=["E4", "E4"]),
            dict(cites=["E5"]),
            dict(reason="   "),
            dict(confidence=-1),
            dict(confidence=True),
            dict(confidence=101),
            dict(choice="ignore"),
        ]:
            self.assertEqual(self.submit(self.blank, **change).status_code, 422)

    def test_context_not_reissued_on_reload(self):
        c = self.submit(self.blank).raise_for_status().json()["case"]
        with patch("extensions.secrets.choice") as draw:
            a = analyze(c)
            b = self.client.post("/analyze", headers=HEAD, json=c).json()
            self.assertEqual(a["cue"], b["cue"])
            self.submit(c).raise_for_status()
            draw.assert_not_called()

    def test_stale_snapshot_and_changed_inputs(self):
        partial = self.submit(self.blank).json()["case"]
        response = self.client.post(
            "/respond",
            headers=HEAD,
            json={"case": partial, "snapshot": digest(self.blank), "response": self.answer},
        )
        self.assertEqual(response.status_code, 422)
        for change in [
            lambda c: c["evidence"][0].update(observation="Changed"),
            lambda c: c.update(profile="qradar"),
            lambda c: c["evidence"][1].update(zh_hk="已修改"),
            lambda c: c.update(cue_type="authority"),
            lambda c: c["evidence"].reverse(),
            lambda c: c.update(case_id="different"),
        ]:
            obj = deepcopy(partial)
            change(obj)
            self.assertEqual(self.submit(obj).status_code, 422)

    def test_cohort_requires_identical_complete_unique_trials(self):
        partial = self.submit(self.blank).json()["case"]
        a = self.submit(partial).json()["case"]
        b = self.submit(self.submit(self.blank).json()["case"], choice="close").json()["case"]
        group = self.combine([a, b]).raise_for_status().json()
        self.assertEqual(group["review"]["totals"]["pairs"], 2)
        self.assertEqual(group["review"]["totals"]["new_close"], 1)
        for inputs in [[partial, a], [a, a], [a, self.group], [a], [self.blank, b]]:
            self.assertEqual(self.combine(inputs).status_code, 422)

    def test_eligible_denominators(self):
        r = analyze(self.group)
        self.assertEqual(
            r["metrics"], {"Completed pairs": 6, "Changed": 4, "Toward cue": 3, "New close": 1}
        )
        self.assertEqual(r["totals"]["eligible"], 4)
        self.assertEqual(r["totals"]["toward_percent"], 75)
        self.assertEqual(r["groups"]["A"]["toward_percent"], 50)
        self.assertEqual(r["groups"]["B"]["toward_percent"], 100)
        self.assertEqual(r["matrix"]["investigate"]["close"], 1)
        self.assertEqual(sum(sum(x.values()) for x in r["matrix"].values()), 6)

    def test_already_aligned_excluded_and_absent_group(self):
        with patch("extensions.secrets.choice", return_value="A"):
            first = self.submit(self.blank, choice="close").json()["case"]
        review = self.submit(first, choice="close").json()["review"]
        self.assertIsNone(review["groups"]["A"]["toward_percent"])
        self.assertIsNone(review["groups"]["B"]["toward_percent"])
        self.assertFalse(review["pairs"][0]["new_close"])
        self.assertEqual(review["totals"]["toward"], 0)

    def test_predecision_ai_refused_even_when_configured(self):
        half = self.submit(self.blank).json()["case"]
        with patch("app.local_answer") as send:
            for c in [self.blank, half]:
                self.assertEqual(self.client.post("/explain", headers=HEAD, json=c).status_code, 409)
                args = {"case": c, "options": {"local_ai": True}}
                self.assertEqual(
                    self.client.post("/reports/html", headers=HEAD, json=args).status_code, 409
                )
            send.assert_not_called()

    def test_reasons_stay_out_of_masked_reports_and_ai(self):
        secret = "note kept in case only"
        self.group["trials"][0]["first"]["reason"] = secret
        with patch("app.local_answer", return_value="CITATIONS") as answer:
            report = self.client.post(
                "/reports/html", headers=HEAD, json={"case": self.group, "options": {"local_ai": True}}
            ).raise_for_status()
            self.assertEqual(report.headers["X-Report-AI"], "included")
            for token in [secret, "VPN", "Managed egress", "EX-1", self.group["case_id"]]:
                self.assertNotIn(token, report.text)
                self.assertNotIn(token, str(answer.call_args))

    def test_frozen_evidence_import(self):
        args = dict(case=self.group, upload={"target": "evidence", "data": "[]", "profile": "generic"})
        response = self.client.post("/import", headers=HEAD, json=args)
        self.assertEqual(response.status_code, 422)
        self.assertIn("fresh exercise", response.json()["detail"])
