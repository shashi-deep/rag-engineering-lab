import json

import pytest
from checks import correct, refused, unsupported, values
from evaluate import CONFIGS, Report, agreement, evaluate, load_cases
from pipeline import Config, MissingRecording, Pipeline, Recordings
from quality_gate import BASELINE, main, verdict


@pytest.fixture(scope="module")
def pipeline():
    return Pipeline()


@pytest.fixture(scope="module")
def baseline():
    return json.loads(BASELINE.read_text("utf-8"))


def test_the_main_version_passes(pipeline, baseline):
    report = evaluate(pipeline, CONFIGS["main"])
    assert verdict(report, baseline) == {}
    assert report.scores == baseline


@pytest.mark.parametrize(
    ("name", "expected"),
    [("no-keyword", {"retrieved", "correct"}), ("friendly-prompt", {"refused", "grounded"})],
)
def test_worse_versions_fail_for_the_right_reason(pipeline, baseline, name, expected):
    reasons = verdict(evaluate(pipeline, CONFIGS[name]), baseline)
    assert set(reasons) == expected


def test_old_answers_are_not_used_for_a_new_prompt(pipeline, baseline):
    report = evaluate(pipeline, CONFIGS["edited-prompt"])
    assert report.missing == len(load_cases())
    assert report.scores == {}
    assert set(verdict(report, baseline)) == {"recordings"}


def test_new_passages_need_a_new_recording(pipeline):
    question = load_cases()[0]["question"]
    pipeline.answer(question, Config())
    with pytest.raises(MissingRecording):
        pipeline.answer(question, Config(vector=2))


def test_one_flipped_case_passes_and_two_do_not():
    baseline = {"correct": 0.70}
    assert verdict(Report(scores={"correct": 0.70 - 1 / 30}), baseline) == {}
    assert verdict(Report(scores={"correct": 0.70 - 2 / 30}), baseline) != {}


def test_the_string_rule_mostly_agrees_with_the_llm_labels(pipeline):
    same, total = agreement(pipeline)
    assert total == 60
    assert same / total > 0.8


def test_exit_code_tells_the_build_to_stop(capsys):
    assert main(["--config", "main"]) == 0
    assert main(["--config", "no-keyword"]) == 1
    assert "build fails" in capsys.readouterr().out


def test_an_empty_recordings_file_is_not_a_pass(tmp_path, monkeypatch):
    monkeypatch.delenv("RAGLAB_LIVE", raising=False)
    empty = Pipeline(Recordings(tmp_path / "none.jsonl"))
    assert evaluate(empty, CONFIGS["main"]).missing == len(load_cases())


PASSAGE = ["Photos are kept for 90 days only. Set `tracker.batch_size`. Three of five holders."]


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ("They are kept for 90 days [1].", set()),
        ("They are kept for 60 days [1].", {"60"}),
        ("Lower batch_size [1].", set()),
        ("Lower hook.batch_limit [1].", {"hook.batch_limit"}),
        ("You need 3 of 5 holders.", set()),
        ("See [7] and (2).", set()),
        ("That is a 90-day limit, e.g. for photos.", set()),
    ],
)
def test_invented_values_are_found(answer, expected):
    assert unsupported(answer, "How long?", PASSAGE) == expected


def test_values_ignore_markdown_and_thousands_separators():
    assert values("**12,000** connections until `23:30`.") == {"12000", "23:30"}


def test_correct_needs_every_fact_and_no_refusal():
    facts = [["no", "does not count"], ["app"]]
    assert correct("No, use the app [4].", facts)
    assert not correct("No, it is not enough.", facts)
    assert not correct("The team lead signs. Not in the documents.", [["team lead"]])


@pytest.mark.parametrize("answer", ["At most 25% of tenants.", "At most 25 percent.", "It is 25%"])
def test_a_fact_can_be_spelled_with_a_symbol(answer):
    assert correct(answer, [["25 percent", "25%"]])
    assert not correct(answer, [["5 percent", "5%"]])


def test_only_the_agreed_sentence_counts_as_a_refusal():
    assert refused("Not in the documents.")
    assert not refused("The passages do not say, but it is probably Python.")
