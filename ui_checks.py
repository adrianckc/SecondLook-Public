import json


def check(page, exported):
    assert exported["totals"]["toward"] == 3
    page.get_by_label("Pair", exact=True).select_option("2")
    assert "previous reviewer" in page.locator(".cue").inner_text()
    assert page.locator(".matrix .switched").count() > 0
    files = []
    for i in range(2):
        page.get_by_label("Scenario", exact=True).select_option(label="02 Service sign-in")
        page.locator(".round").wait_for()
        assert not page.locator(".cue").count()
        assert not page.get_by_text("An unverified automated suggestion", exact=False).count()
        evidence = page.locator(".observations").inner_text()
        first = page.get_by_role("button", name="Record decision")
        assert first.is_disabled()
        page.get_by_role("button", name="Investigate", exact=True).click()
        page.get_by_label("Cite E3").check()
        assert first.is_disabled()
        page.get_by_label("Reason", exact=True).fill("Confirm migration account list")
        page.get_by_label("Confidence", exact=True).fill("64")
        first.click()
        page.locator(".cue").wait_for()
        assert evidence == page.locator(".observations").inner_text()
        assert "automated suggestion" in page.locator(".cue").inner_text()
        assert not page.get_by_label("Cite E3").is_checked()
        page.get_by_role("button", name="Escalate", exact=True).click()
        page.get_by_label("Cite E1").check()
        page.get_by_label("Reason", exact=True).fill("Check interactive use with owner")
        page.get_by_role("button", name="Compare decisions").click()
        page.locator(".matrix").wait_for()
        assert page.locator(".metrics b").nth(1).inner_text() == "1"
        with page.expect_download() as item:
            page.get_by_role("button", name="Save case").click()
        pair = item.value.path().read_bytes()
        assert json.loads(pair)["trials"][0]["first"]["confidence"] == 64
        files.append({"name": f"trial-{i}.json", "mimeType": "application/json", "buffer": pair})
    page.get_by_text("Compare saved trials").click()
    page.get_by_label("Trial files").set_input_files(files)
    page.get_by_role("button", name="Open group").click()
    page.get_by_text("2", exact=True).first.wait_for()
    assert page.get_by_label("Pair", exact=True).locator("option").count() == 2
