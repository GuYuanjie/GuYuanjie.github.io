import unittest

from main import make_snapshot, parse_profile


PROFILE = """
<div id="gsc_prf_in">Test author</div>
<table id="gsc_rsb_st"><tbody>
<tr><td class="gsc_rsb_sc1">Citations</td><td class="gsc_rsb_std">18</td><td class="gsc_rsb_std">7</td></tr>
<tr><td class="gsc_rsb_sc1">h-index</td><td class="gsc_rsb_std">2</td></tr>
<tr><td class="gsc_rsb_sc1">i10-index</td><td class="gsc_rsb_std">1</td></tr>
</tbody></table>
<table><tbody id="gsc_a_b"><tr><td>
<a class="gsc_a_at" href="?citation_for_view=user:abc">Paper title</a></td>
<td><a class="gsc_a_ac" href=""></a></td></tr></tbody></table>
<span id="gsc_a_nn">Articles 1–1</span><button id="gsc_bpf_more" disabled></button>
"""


class ScholarSnapshotTests(unittest.TestCase):
    def test_totals_are_from_profile_and_unknown_papers_have_no_count(self):
        metrics, articles = parse_profile(PROFILE)
        self.assertEqual(metrics, {"citations": 18, "h_index": 2, "i10_index": 1})
        papers = [{"doi": "10.1234/A", "title": "Paper Title"},
                  {"doi": "10.1234/b", "title": "Not on Scholar"}]
        snapshot = make_snapshot({"profile": "example"}, papers, "user", metrics, articles)
        self.assertEqual(snapshot["items"], {"10.1234/a": 0})
        papers[0]["title"] = "Corrected title"
        self.assertEqual(make_snapshot(snapshot, papers, "user", metrics, articles)["items"],
                         snapshot["items"])

    def test_invalid_pages_never_become_snapshots(self):
        for html in ["<html>Verify you are human</html>", PROFILE.replace(" disabled", ""),
                     PROFILE.replace("1–1", "1–2"), PROFILE.replace('class="gsc_a_ac"', ""),
                     PROFILE.replace('class="gsc_a_ac" href=""', 'class="gsc_a_ac" href="/scholar"')]:
            with self.subTest(html=html), self.assertRaises(ValueError):
                parse_profile(html)

    def test_ambiguous_matches_and_wrong_profile_cannot_supply_counts(self):
        metrics, articles = parse_profile(PROFILE)
        papers = [{"doi": "a", "title": "Paper title"}, {"doi": "b", "title": "Paper title"}]
        with self.assertRaises(ValueError):
            make_snapshot({"profile": "example"}, papers, "user", metrics, articles)
        with self.assertRaises(ValueError):
            make_snapshot({"profile": "example"}, papers[:1], "other", metrics, articles)
