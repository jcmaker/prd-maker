"""Tests for validate_prd.py — the deterministic PRD structure linter.

Run with: cd skills/prd-maker/scripts && python3 test_validate_prd.py
"""

import pathlib
import re
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPT = pathlib.Path(__file__).parent / "validate_prd.py"
TEMPLATE = SCRIPT.parent.parent / "references" / "prd-template.md"


def run_validator(text):
    """Write `text` to a temp file and run validate_prd.py against it.

    Returns (returncode, stdout).
    """
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False, encoding="utf-8"
    ) as f:
        f.write(text)
        path = f.name
    try:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), path],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.returncode, result.stdout + result.stderr
    finally:
        pathlib.Path(path).unlink()


VALID_PRD = """# 러닝 크루 PRD

> **AI 에이전트에게:** 이 문서는 구현 지침입니다. 불명확한 부분은 추측하지 마세요.

## 1. 개요
문제와 목표 2~3문장.

## 2. 대상 사용자 & JTBD
누가, 어떤 상황에서, 무엇을 이루려고.

## 3. 핵심 기능 (스코프)
1. **기능 A** — 설명
2. **기능 B** — 설명

## 4. Non-Goals (하지 않는 것)
- 이번 버전에서 결제는 구현하지 않는다.
- 이번 버전에서 소셜 로그인은 구현하지 않는다.
- 이번 버전에서 푸시 알림은 구현하지 않는다.

## 5. 기술 제약 & 기존 결정
- 로컬 저장 — 혼자 쓰는 도구이므로 (가정)

## 6. 페이즈별 요구사항

### Phase 1: 기본 동작
**목표:** 동작 확인
**요구사항:**
1. 요구사항 1
2. 요구사항 2
**수용 기준:**
- [ ] 기준 1

### Phase 2: 확장 (Phase 1의 저장소 필요)
**목표:** 확장 기능 제공
**요구사항:**
1. 요구사항 1
**수용 기준:**
- [x] 기준 1

## 7. 성공 지표
- 지표 1 (가정)
"""


def make_valid_prd():
    return VALID_PRD


class TestValidPrd(unittest.TestCase):
    def test_valid_prd_passes_all_checks(self):
        code, out = run_validator(make_valid_prd())
        self.assertEqual(code, 0, msg=out)
        self.assertNotIn("FAIL", out)
        self.assertIn("PASS", out)


class TestCheck1Header(unittest.TestCase):
    def test_missing_blockquote_header_fails(self):
        text = make_valid_prd().replace(
            "> **AI 에이전트에게:** 이 문서는 구현 지침입니다. 불명확한 부분은 추측하지 마세요.\n",
            "",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        self.assertIn("CHECK 1", out)
        check1_line = [l for l in out.splitlines() if "CHECK 1" in l][0]
        self.assertIn("FAIL", check1_line)

    def test_blockquote_too_late_fails(self):
        # Push the blockquote past the first 5 non-empty lines.
        filler = "\n".join(f"필러 라인 {i}" for i in range(1, 6))
        text = make_valid_prd().replace(
            "# 러닝 크루 PRD\n\n> **AI 에이전트에게:**",
            f"# 러닝 크루 PRD\n\n{filler}\n\n> **AI 에이전트에게:**",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        self.assertTrue(
            "FAIL" in out and "CHECK 1" in out,
            msg=out,
        )


class TestFencedCodeBlocks(unittest.TestCase):
    def test_fenced_heading_and_assumption_are_ignored(self):
        # A fenced markdown example containing `## 3.` must not trip CHECK 2,
        # and a `(가정)` line inside the fence must not be listed.
        fenced = (
            "예시:\n"
            "```markdown\n"
            "## 3. 펜스 안 가짜 섹션\n"
            "- 펜스 안 항목 (가정)\n"
            "```\n"
        )
        text = make_valid_prd().replace(
            "## 5. 기술 제약 & 기존 결정\n",
            "## 5. 기술 제약 & 기존 결정\n" + fenced,
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check2_line = [l for l in out.splitlines() if "CHECK 2" in l][0]
        self.assertIn("PASS", check2_line)
        self.assertIn("ASSUMPTIONS (2):", out)

    def test_tilde_fenced_heading_and_assumption_are_ignored(self):
        # A tilde-fenced markdown example containing `## 3.` must not trip CHECK 2,
        # and a `(가정)` line inside the fence must not be listed.
        fenced = (
            "예시:\n"
            "~~~markdown\n"
            "## 3. 펜스 안 가짜 섹션\n"
            "- 펜스 안 항목 (가정)\n"
            "~~~\n"
        )
        text = make_valid_prd().replace(
            "## 5. 기술 제약 & 기존 결정\n",
            "## 5. 기술 제약 & 기존 결정\n" + fenced,
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check2_line = [l for l in out.splitlines() if "CHECK 2" in l][0]
        self.assertIn("PASS", check2_line)
        self.assertIn("ASSUMPTIONS (2):", out)

    def test_mixed_delimiter_fenced_blocks(self):
        # Nested opposite delimiter within fenced code block does not close early.
        fenced = (
            "예시 1:\n"
            "```markdown\n"
            "~~~markdown\n"
            "## 3. 펜스 안 가짜 섹션\n"
            "~~~\n"
            "```\n"
            "예시 2:\n"
            "~~~markdown\n"
            "```markdown\n"
            "## 4. 펜스 안 가짜 섹션\n"
            "```\n"
            "~~~\n"
        )
        text = make_valid_prd().replace(
            "## 5. 기술 제약 & 기존 결정\n",
            "## 5. 기술 제약 & 기존 결정\n" + fenced,
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check2_line = [l for l in out.splitlines() if "CHECK 2" in l][0]
        self.assertIn("PASS", check2_line)


class TestCheck2Sections(unittest.TestCase):
    def test_out_of_order_only_fails(self):
        # All 7 sections present exactly once, but sections 2 and 3 swapped.
        text = make_valid_prd()
        lines = text.splitlines(keepends=True)
        s2 = next(i for i, l in enumerate(lines) if l.startswith("## 2."))
        s3 = next(i for i, l in enumerate(lines) if l.startswith("## 3."))
        s4 = next(i for i, l in enumerate(lines) if l.startswith("## 4."))
        swapped = lines[:s2] + lines[s3:s4] + lines[s2:s3] + lines[s4:]
        code, out = run_validator("".join(swapped))
        self.assertEqual(code, 1)
        check2_line = [l for l in out.splitlines() if "CHECK 2" in l][0]
        self.assertIn("FAIL", check2_line)
        self.assertIn("order", check2_line)

    def test_missing_section_fails(self):
        text = make_valid_prd()
        # Remove section 4 entirely (heading through the line before section 5).
        lines = text.splitlines(keepends=True)
        start = next(i for i, l in enumerate(lines) if l.startswith("## 4."))
        end = next(i for i, l in enumerate(lines) if l.startswith("## 5."))
        new_text = "".join(lines[:start] + lines[end:])
        code, out = run_validator(new_text)
        self.assertEqual(code, 1)
        self.assertIn("CHECK 2", out)
        check2_line = [l for l in out.splitlines() if "CHECK 2" in l][0]
        self.assertIn("FAIL", check2_line)

    def test_duplicated_section_fails(self):
        text = make_valid_prd()
        text = text.replace(
            "## 7. 성공 지표",
            "## 3. 중복 섹션",  # duplicate section number 3
            1,
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        check2_line = [l for l in out.splitlines() if "CHECK 2" in l][0]
        self.assertIn("FAIL", check2_line)


class TestCheck3NonGoals(unittest.TestCase):
    def test_only_two_non_goals_fails(self):
        text = make_valid_prd().replace(
            "- 이번 버전에서 푸시 알림은 구현하지 않는다.\n", ""
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        check3_line = [l for l in out.splitlines() if "CHECK 3" in l][0]
        self.assertIn("FAIL", check3_line)
        self.assertIn("2", check3_line)


class TestCheck4PhasesCheckboxes(unittest.TestCase):
    def test_section_6_without_any_phase_heading_fails(self):
        text = make_valid_prd()
        lines = text.splitlines(keepends=True)
        s6 = next(i for i, l in enumerate(lines) if l.startswith("## 6."))
        s7 = next(i for i, l in enumerate(lines) if l.startswith("## 7."))
        # Replace section 6's body with phase-less content.
        new_body = "요구사항이 phase 없이 나열됨.\n- [ ] 기준 1\n\n"
        new_text = "".join(lines[: s6 + 1]) + new_body + "".join(lines[s7:])
        code, out = run_validator(new_text)
        self.assertEqual(code, 1)
        check4_line = [l for l in out.splitlines() if "CHECK 4" in l][0]
        self.assertIn("FAIL", check4_line)

    def test_phase_without_checkbox_fails(self):
        text = make_valid_prd().replace(
            "**수용 기준:**\n- [x] 기준 1\n", "**수용 기준:**\n(없음)\n"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        check4_line = [l for l in out.splitlines() if "CHECK 4" in l][0]
        self.assertIn("FAIL", check4_line)
        self.assertIn("Phase 2", check4_line)

class TestIndentedItems(unittest.TestCase):
    def test_indented_non_goal_bullets_count(self):
        text = make_valid_prd().replace(
            "- 이번 버전에서 푸시 알림은 구현하지 않는다.\n",
            "  - 이번 버전에서 푸시 알림은 구현하지 않는다.\n",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check3_line = [l for l in out.splitlines() if "CHECK 3" in l][0]
        self.assertIn("PASS", check3_line)

    def test_indented_checkbox_recognized(self):
        text = make_valid_prd().replace(
            "- [x] 기준 1\n", "  - [x] 기준 1\n"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check4_line = [l for l in out.splitlines() if "CHECK 4" in l][0]
        self.assertIn("PASS", check4_line)

    def test_indented_checkbox_with_space_prefix(self):
        text = make_valid_prd().replace(
            "- [ ] 기준 1\n", "   - [ ] 기준 1\n"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check4_line = [l for l in out.splitlines() if "CHECK 4" in l][0]
        self.assertIn("PASS", check4_line)

    def test_indented_numbered_items_not_counted_for_check5(self):
        """CHECK 5 counts top-level numbered items only (option a of issue #17).

        26 top-level requirements + 25 indented sub-items = 51 numbered lines,
        but only the 26 top-level ones are requirements, so the phase stays
        under the cap of 50.
        """
        reqs = []
        for i in range(1, 27):
            reqs.append(f"{i}. 요구사항 {i}")
            if i <= 25:
                reqs.append(f"  {i}. 세부 {i}")
        many_reqs = "\n".join(reqs)
        text = make_valid_prd().replace(
            "**요구사항:**\n1. 요구사항 1\n2. 요구사항 2\n**수용 기준:**\n- [ ] 기준 1",
            f"**요구사항:**\n{many_reqs}\n**수용 기준:**\n- [ ] 기준 1",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check5_line = [l for l in out.splitlines() if "CHECK 5" in l][0]
        self.assertIn("PASS", check5_line)
        self.assertNotIn("ADVISORY", out)


class TestCheck5RequirementsCap(unittest.TestCase):
    def test_51_requirements_in_phase_fails(self):
        many_reqs = "\n".join(f"{i}. 요구사항 {i}" for i in range(1, 52))
        text = make_valid_prd().replace(
            "**요구사항:**\n1. 요구사항 1\n2. 요구사항 2\n**수용 기준:**\n- [ ] 기준 1",
            f"**요구사항:**\n{many_reqs}\n**수용 기준:**\n- [ ] 기준 1",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        check5_line = [l for l in out.splitlines() if "CHECK 5" in l][0]
        self.assertIn("FAIL", check5_line)
        self.assertIn("Phase 1", check5_line)
        self.assertIn("51", check5_line)

    def test_30_requirements_no_advisory_passes(self):
        many_reqs = "\n".join(f"{i}. 요구사항 {i}" for i in range(1, 31))
        text = make_valid_prd().replace(
            "**요구사항:**\n1. 요구사항 1\n2. 요구사항 2\n**수용 기준:**\n- [ ] 기준 1",
            f"**요구사항:**\n{many_reqs}\n**수용 기준:**\n- [ ] 기준 1",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check5_line = [l for l in out.splitlines() if "CHECK 5" in l][0]
        self.assertIn("PASS", check5_line)
        self.assertNotIn("ADVISORY", out)

    def test_35_requirements_advisory_but_still_passes(self):
        many_reqs = "\n".join(f"{i}. 요구사항 {i}" for i in range(1, 36))
        text = make_valid_prd().replace(
            "**요구사항:**\n1. 요구사항 1\n2. 요구사항 2\n**수용 기준:**\n- [ ] 기준 1",
            f"**요구사항:**\n{many_reqs}\n**수용 기준:**\n- [ ] 기준 1",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        check5_line = [l for l in out.splitlines() if "CHECK 5" in l][0]
        self.assertIn("PASS", check5_line)
        advisory_lines = [l for l in out.splitlines() if "ADVISORY" in l]
        self.assertEqual(len(advisory_lines), 1)
        self.assertIn("Phase 1", advisory_lines[0])
        self.assertIn("35", advisory_lines[0])


class TestAssumptions(unittest.TestCase):
    def test_korean_and_english_assumption_markers_are_both_counted(self):
        text = make_valid_prd().replace(
            "- 지표 1 (가정)", "- 지표 1 (가정)\n- Metric 2 (assumption)"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        self.assertIn("ASSUMPTIONS (3):", out)

    def test_no_assumptions_reports_zero(self):
        text = make_valid_prd().replace(" (가정)", "")
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        self.assertIn("ASSUMPTIONS (0):", out)

    def test_backticked_marker_is_a_mention_not_an_assumption(self):
        """The mandated PRD header names the marker in backticks.

        Counting that line made every generated PRD report one phantom
        assumption. A bare marker on the same line must still count.
        """
        text = make_valid_prd().replace(
            "> **AI 에이전트에게:** 이 문서는 구현 지침입니다. 불명확한 부분은 추측하지 마세요.",
            "> **AI 에이전트에게:** `(가정)` 표시는 사용자가 확인하지 않은 항목입니다.",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        self.assertIn("ASSUMPTIONS (2):", out)  # the two bare markers only
        self.assertNotIn("에이전트에게", out.split("ASSUMPTIONS", 1)[1])

    def test_bare_marker_outside_backticks_on_the_same_line_still_counts(self):
        text = make_valid_prd().replace(
            "- 로컬 저장 — 혼자 쓰는 도구이므로 (가정)",
            "- 로컬 저장 — `(가정)` 규칙에 따라 표시함 (가정)",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        self.assertIn("ASSUMPTIONS (2):", out)


def advisory_for_backticks(out):
    return [l for l in out.splitlines() if "in backticks" in l]


class TestBacktickedMarkerAdvisory(unittest.TestCase):
    def test_korean_backticked_marker_in_body_is_advised_with_line_number(self):
        text = make_valid_prd().replace(
            "- 로컬 저장 — 혼자 쓰는 도구이므로 (가정)",
            "- 로컬 저장 — 혼자 쓰는 도구이므로 `(가정)`",
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        lines = advisory_for_backticks(out)
        self.assertEqual(len(lines), 1, msg=out)
        self.assertIn(str(line_of(text, "혼자 쓰는 도구이므로")), lines[0])
        self.assertIn("not counted", lines[0])
        self.assertIn("bare", lines[0])

    def test_english_backticked_marker_in_body_is_advised(self):
        text = make_valid_prd().replace(
            "- 지표 1 (가정)", "- 지표 1 (가정)\n- Metric 2 `(assumption)`"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        lines = advisory_for_backticks(out)
        self.assertEqual(len(lines), 1, msg=out)
        self.assertIn(str(line_of(text, "Metric 2")), lines[0])
        self.assertIn("ASSUMPTIONS (2):", out)  # exit code and count unchanged

    def test_first_line_heading_ends_header_before_blockquote(self):
        text = make_valid_prd()
        text = text[text.index("## 1. 개요") :].replace(
            "문제와 목표 2~3문장.", "> 로컬 저장 `(가정)`"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        lines = advisory_for_backticks(out)
        self.assertEqual(len(lines), 1, msg=out)
        self.assertIn("ADVISORY - L2:", lines[0])
        self.assertIn("ASSUMPTIONS (2):", out)

    def test_only_blockquotes_before_first_heading_are_exempt(self):
        text = make_valid_prd().replace(
            "불명확한 부분은 추측하지 마세요.", "Use `(assumption)`."
        ).replace("## 1. 개요", "## 1. 개요\n> Local storage `(assumption)`")
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        lines = advisory_for_backticks(out)
        self.assertEqual(len(lines), 1, msg=out)
        self.assertIn(f"ADVISORY - L{line_of(text, 'Local storage')}:", lines[0])
        self.assertIn("ASSUMPTIONS (2):", out)

    def test_heading_line_backticked_marker_is_advised(self):
        text = make_valid_prd().replace("## 1.", "## 1. `(가정)`", 1)
        _, out = run_validator(text)
        lines = advisory_for_backticks(out)
        self.assertEqual(len(lines), 1, msg=out)
        self.assertIn(f"L{line_of(text, '`(가정)`')}", lines[0])

    def test_multiple_lines_are_listed(self):
        text = make_valid_prd().replace(
            "- 지표 1 (가정)", "- 지표 1 (가정)\n- A `(가정)`\n- B `(assumption)`"
        )
        _, out = run_validator(text)
        lines = advisory_for_backticks(out)
        self.assertEqual(len(lines), 1, msg=out)
        self.assertIn(f"L{line_of(text, '- A ')}, L{line_of(text, '- B ')}", lines[0])

    def test_header_blockquote_mention_gives_no_advisory(self):
        for marker in ("(가정)", "(assumption)"):
            with self.subTest(marker=marker):
                text = make_valid_prd().replace(
                    "불명확한 부분은 추측하지 마세요.",
                    f"`{marker}` 표시는 확인하지 않은 항목입니다.",
                )
                code, out = run_validator(text)
                self.assertEqual(code, 0, msg=out)
                self.assertEqual(advisory_for_backticks(out), [], msg=out)

    def test_fenced_backticked_marker_gives_no_advisory(self):
        text = make_valid_prd().replace(
            "- 로컬 저장 — 혼자 쓰는 도구이므로 (가정)",
            "- 로컬 저장 — 혼자 쓰는 도구이므로 (가정)\n```\n`(가정)`\n```",
        )
        _, out = run_validator(text)
        self.assertEqual(advisory_for_backticks(out), [], msg=out)

    def test_docs_examples_give_no_advisory(self):
        examples = SCRIPT.parents[3] / "docs" / "examples"
        for path in sorted(examples.glob("*.md")):
            with self.subTest(path=path.name):
                _, out = run_validator(path.read_text(encoding="utf-8"))
                self.assertEqual(advisory_for_backticks(out), [], msg=out)


def check_line(out, number):
    return next(l for l in out.splitlines() if f"CHECK {number} " in l)


def line_of(text, needle):
    return text.split(needle, 1)[0].count("\n") + 1


class TestEmptyPhase(unittest.TestCase):
    def test_phase_without_requirements_fails_and_is_named(self):
        text = make_valid_prd().replace(
            "**요구사항:**\n1. 요구사항 1\n**수용 기준:**", "**요구사항:**\n**수용 기준:**"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1, msg=out)
        self.assertIn("FAIL", check_line(out, 5))
        self.assertIn("Phase 2: 확장", check_line(out, 5))
        self.assertNotIn("Phase 1: 기본", check_line(out, 5))

    def test_one_requirement_phase_passes(self):
        # Phase 2 of the fixture has exactly one requirement.
        code, out = run_validator(make_valid_prd())
        self.assertEqual(code, 0, msg=out)
        self.assertIn("PASS", check_line(out, 5))

    def test_empty_and_over_cap_phases_are_both_reported(self):
        many = "\n".join(f"{i}. 요구사항 {i}" for i in range(1, 52))
        text = make_valid_prd().replace("1. 요구사항 1\n2. 요구사항 2", many)
        text = text.replace("**요구사항:**\n1. 요구사항 1\n**수용", "**요구사항:**\n**수용")
        _, out = run_validator(text)
        self.assertIn("51", check_line(out, 5))
        self.assertIn("Phase 2: 확장", check_line(out, 5))


class TestEmptySections(unittest.TestCase):
    BODY = "문제와 목표 2~3문장.\n"

    def with_overview(self, body):
        return run_validator(make_valid_prd().replace(self.BODY, body))

    def assert_overview_empty(self, body):
        code, out = self.with_overview(body)
        self.assertEqual(code, 1, msg=out)
        self.assertIn("FAIL", check_line(out, 2))
        self.assertIn("## 1. 개요", check_line(out, 2))

    def test_empty_sections_fail_and_are_named(self):
        self.assert_overview_empty("")
        text = make_valid_prd().replace("- 지표 1 (가정)\n", "  \n")
        code, out = run_validator(text)
        self.assertEqual(code, 1, msg=out)
        self.assertIn("## 7. 성공 지표", check_line(out, 2))

    def test_comment_only_section_fails(self):
        self.assert_overview_empty("<!-- 나중에 -->\n")
        self.assert_overview_empty("<!--\n나중에\n\n채우기\n-->\n<!-- a --> <!-- b -->\n")
        self.assert_overview_empty("<!--\n닫지 않은 주석\n")
        self.assert_overview_empty("<!--\n```\n예시\n```\n-->\n")

    def test_one_line_section_passes(self):
        for body in (
            "한 줄.\n",
            "<!-- 메모 --> 한 줄.\n",
            "<!--\n메모\n--> 한 줄.\n",
            "```\n<!-- 펜스 안 내용 -->\n```\n",
        ):
            with self.subTest(body=body):
                code, out = self.with_overview(body)
                self.assertEqual(code, 0, msg=out)

    def test_sections_4_and_6_are_left_to_their_own_checks(self):
        text = re.sub(
            r"(?ms)^(## [46]\.[^\n]*\n).*?(?=^## )", r"\1\n", make_valid_prd()
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        self.assertIn("PASS", check_line(out, 2))
        for number in (3, 4, 5):
            self.assertIn("FAIL", check_line(out, number))


# Finished text that must never fail CHECK 6. The second column is the word the
# linter may still ask about in an ADVISORY, or None when it must stay silent.
ORDINARY_TEXT = [
    # message templates
    ("안녕하세요 [이름]님, 예약이 확정됐습니다.", "[이름]"),
    ("Hi [Name], your booking is confirmed.", "[Name]"),
    ('Send "[제품 이름] 주문이 접수되었습니다" as the push title.', "[제품 이름]"),
    ("- 푸시 문구: [이름]님이 초대했습니다.", "[이름]"),
    ("- Subject line: [Product Name] weekly digest", "[Product Name]"),
    ("- 회의록 머리말은 [결정], [근거] 순서로 표시한다.", "[결정]"),
    ("Hi [first name], welcome back.", None),
    # dynamic routes
    ("The page lives at app/[name]/page.tsx.", None),
    ("- app/users/[id]/page.tsx — 사용자 상세", None),
    ("- 글 주소는 /blog/[slug] 형식이다.", None),
    # button names and labels
    ("사용자는 [X] 버튼으로 창을 닫는다.", None),
    ("- [X] [X] 버튼", None),
    ("- 이번 버전에서 [X] 버튼은 구현하지 않는다.", None),
    ("- 이번 버전에서 [X]는 구현하지 않고 바깥 영역을 눌러 닫는다.", None),
    ("Phase 2 requires Phase 1's [X] button.", None),
    ("### Phase 2: 공유 (requires Phase 1's [X] button)", None),
    ("골격에는 `(Phase 1의 [X] 필요)`라고 적혀 있다.", None),
    ("- [저장] 버튼을 누르면 목록으로 돌아간다.", None),
    ("- Next.js [변경 금지]", None),
    ("- Next.js [DO NOT CHANGE]", None),
    # TODO, TBD and ??? as words
    ("A simple TODO app for one person.", None),
    ("할 일을 TODO 목록으로 관리하는 앱이다.", None),
    ("TODO 목록을 보여준다", None),
    ("- TODO 추가", None),
    ("**TODO** 목록", None),
    ("[TODO] 탭", None),
    ("할 일(TODO)을 관리한다", None),
    ("Each item is a TODO.", None),
    ("저장 방식은 TBD", None),
    ("todo 앱, Todo 목록", None),
    ("TODO를 추가한다", None),
    ("TODO_LIST", None),
    ("TODO.md", None),
    ("정말???", None),
    # status values
    ("상태: TODO, DOING, DONE", None),
    ("TODO/DOING/DONE", None),
    ("- 기본 상태: TODO", "TODO"),
    ("- TODO: 아직 시작하지 않은 일", "TODO"),
    # tables
    ("| 저장 | [X] |", None),
    ("| TODO 목록 | 화면 |", None),
    ("| TODO | DOING | DONE |", "TODO"),
    ("| 인사말 | [이름]님 환영합니다 |", "[이름]"),
    # checkboxes
    ("- [ ] 할 일", None),
    ("- [x] 할 일", None),
    ("  - [X] 할 일", None),
    ("* [X] 할 일", None),
    ("1. [X] 할 일", None),
    ("- [x] is not implemented 배지를 숨긴다", None),
    # links
    ("[이름](https://example.com)", None),
    ("![이름](logo.png)", None),
    ("- [결정](docs/adr.md) — 결정 기록", None),
    ("[측정 가능한 지표](docs/metrics.md)", None),
    ("[이름][home]\n\n[home]: https://x.com", None),
    ('[X](https://x.com "프로필")', None),
    ("[TODO 앱](https://example.com/TODO)", None),
    # links whose text is a slot name, in the position of that slot
    ("- Supabase 사용 — [근거](docs/adr/0001-supabase.md)", None),
    ("- Next.js 14 App Router — [근거](https://example.com/adr/1) [변경 금지]", None),
    ("- Manifest V3 — [Rationale](docs/adr/0001-mv3.md)", None),
    ("- PostgreSQL — [Rationale][adr-1]\n\n[adr-1]: docs/a.md", None),
    ("- PostgreSQL — [근거][]\n\n[근거]: docs/a.md", None),
    ("- PostgreSQL — [근거]\n\n[근거]: <docs/a b.md> \"ADR 1\"", None),
    ('- PostgreSQL — [근거](docs/a.md "ADR 1")', None),
    ("- PostgreSQL — [근거](docs/a.md 'ADR 1') (가정)", None),
    ("- PostgreSQL — [근거](<docs/adr 1.md>)", None),
    ("- PostgreSQL — [근거](https://example.com/wiki/Postgres_(DB))", None),
    ("- [결정][adr-1] — 이유\n\n[adr-1]: docs/a.md", None),
    ("- [결정] — 이유\n\n[결정]: docs/a.md", None),
    ("# [제품 이름](https://example.com) PRD", None),
    ("# [Product Name] PRD\n\n[product name]: https://example.com", None),
    ("### Phase 1: [이름](docs/phase-1.md)", None),
    ("### Phase 1: [Name][p1] (MVP)\n\n[p1]: docs/phase-1.md", None),
    ("### Phase 1: [이름]\n\n[이름]: docs/phase-1.md", None),
    ("### Phase 2: Sharing (requires Phase 1's [X](https://x.com))", None),
    ("1. **[기능명](docs/f.md)** — [한 문단](docs/f.md)", None),
    ('1. **Saver** — [One paragraph](docs/f.md "Saver (v1)")', None),
    ("**목표:** [1문장](docs/goal.md)", None),
    ("**Goal:** [One sentence][goal]\n\n[goal]: docs/goal.md", None),
    ("- [측정 가능한 지표](docs/metrics_(v1).md) (가정)", None),
    ('- [Measurable metric](<docs/my metrics.md> "Metrics")', None),
    ("- [ ] [기계 검증 가능한 항목][checks]\n\n[checks]: docs/checks.md", None),
    ("- 다루는 데이터: [저장/표시할 정보 목록](docs/data.md 'Data')", None),
    ("https://example.com/?q=TODO", None),
    # inline code and fences
    ("상태 값은 `TODO`, `DONE`이다.", None),
    ("| `TODO` | `DOING` |", None),
    ("주석은 `TODO: 이유` 형식으로 쓴다.", None),
    ("인사말에 `[이름]`을 넣는다.", None),
    ("### Phase 2: `공유 (Phase 1의 [X] 필요)`", None),
    ("### Phase 2: `share (requires Phase 1's [X])`", None),
    ("- 예시 — `이유 — [근거] (가정)`", None),
    ("- 예시는 `결정 — [근거] [변경 금지]` 형식이다.", None),
    ("1. **예시** `**이름** — [한 문단]`", None),
    ("`[측정 가능한 지표]` 칸은 비워 둔다.", None),
    ("```\n# [제품 이름] PRD\n[이름] TODO ???\n```", None),
    ("~~~\n### Phase 1: [이름]\nTBD\n~~~", None),
]

# The skeleton of prd-template.md in English, one line per line that has a slot.
ENGLISH_SKELETON = """# [Product Name] PRD
[Problem and goal in 2–3 sentences — include the "why"]
[Who, in what situation, trying to accomplish what]
1. **[Feature Name]** — [One paragraph]
- [X] is not implemented in this version.
- In this version, [X] is not implemented.
- [Decision] — [Rationale] [`[DO NOT CHANGE]` or `(assumption)` if needed]
- Data handled: [List of information to store/display]
### Phase 1: [Name]
**Goal:** [One sentence]
- [ ] [Machine-verifiable item]
### Phase 2: [Name] (requires Phase 1's [X])
- [Measurable metric] [(assumption)]"""

# Bracketed text, allowing one nested level; a checkbox box is not a slot.
SLOT_RE = re.compile(r"\[(?! \])(?:[^\[\]]|\[[^\[\]]*\])*\]")


def template_skeleton():
    template = TEMPLATE.read_text(encoding="utf-8")
    skeleton = template.split("## Skeleton", 1)[1].split("```markdown\n", 1)[1]
    return skeleton.rsplit("```", 1)[0]


class TestLeftoverPlaceholders(unittest.TestCase):
    ANCHOR = "문제와 목표 2~3문장.\n"

    def run_with(self, body):
        text = make_valid_prd().replace(self.ANCHOR, body + "\n")
        code, out = run_validator(text)
        advisories = [l for l in out.splitlines() if l.startswith("ADVISORY")]
        return line_of(text, body), code, out, advisories

    def assert_failed(self, *cases):
        for body, slot in cases:
            with self.subTest(body=body):
                line, code, out, _ = self.run_with(body)
                self.assertEqual(code, 1, msg=out)
                self.assertIn("FAIL", check_line(out, 6))
                self.assertIn(f"L{line} {slot}", check_line(out, 6))

    def assert_advised(self, *cases):
        for body, word in cases:
            with self.subTest(body=body):
                line, code, out, advisories = self.run_with(body)
                self.assertEqual(code, 0, msg=out)
                self.assertIn("PASS", check_line(out, 6))
                self.assertEqual(len(advisories), 1, msg=out)
                self.assertIn(f"L{line} {word}", advisories[0])

    def test_ordinary_text_never_fails(self):
        for body, word in ORDINARY_TEXT:
            if word:
                self.assert_advised((body, word))
                continue
            with self.subTest(body=body):
                _, code, out, advisories = self.run_with(body)
                self.assertEqual(code, 0, msg=out)
                self.assertEqual(advisories, [])

    def test_slot_list_matches_the_template_skeleton(self):
        """Editing the skeleton without the linter's list (or vice versa) fails."""
        sys.path.insert(0, str(SCRIPT.parent))
        from validate_prd import DESCRIPTIVE_SLOTS, SHORT_SLOTS

        pairs = DESCRIPTIVE_SLOTS + SHORT_SLOTS + [("X", "X")]
        for column, skeleton in enumerate((template_skeleton(), ENGLISH_SKELETON)):
            self.assertEqual(
                set(SLOT_RE.findall(skeleton)), {f"[{pair[column]}]" for pair in pairs}
            )

    def test_untouched_skeleton_reports_every_slot(self):
        for skeleton in (template_skeleton(), ENGLISH_SKELETON):
            expected = [
                f"L{number} {slot}"
                for number, text in enumerate(skeleton.split("\n"), 1)
                for slot in SLOT_RE.findall(text)
            ]
            code, out = run_validator(skeleton)
            self.assertEqual(code, 1)
            self.assertTrue(
                check_line(out, 6).endswith(": " + ", ".join(expected)), msg=out
            )

    def test_each_slot_is_caught_when_it_is_the_only_one_left(self):
        def fill(match):
            # The two slots that offer the marker are filled with it.
            return "(가정)" if "(가정)" in match[0] or "(assumption)" in match[0] else "내용"

        for skeleton in (template_skeleton(), ENGLISH_SKELETON):
            _, out = run_validator(SLOT_RE.sub(fill, skeleton))
            self.assertIn("PASS", check_line(out, 6))
            for slot in SLOT_RE.finditer(skeleton):
                # Fill every slot except this one; no slot spans two lines.
                text = (
                    SLOT_RE.sub(fill, skeleton[: slot.start()])
                    + slot[0]
                    + SLOT_RE.sub(fill, skeleton[slot.end():])
                )
                number = skeleton[: slot.start()].count("\n") + 1
                with self.subTest(line=number, slot=slot[0]):
                    _, out = run_validator(text)
                    self.assertTrue(
                        check_line(out, 6).endswith(f": L{number} {slot[0]}"), msg=out
                    )

    def test_slot_position_allows_small_edits_around_it(self):
        self.assert_failed(
            ("- **[기능명]** — 설명", "[기능명]"),
            ("**[기능명]**", "[기능명]"),
            ("- Next.js — [근거]", "[근거]"),
            ("- Next.js — [근거] (가정)", "[근거]"),
            ("### Phase 3: [이름]", "[이름]"),
            ("### Phase 3: 공유 (Phase 2의 [X] 필요)", "[X]"),
            ("- 이번 버전에서 [X]는 구현하지 않는다. (가정)", "[X]"),
            ("[X] is not implemented.", "[X]"),
            ("1. **[Feature name]** — Saves links.", "[Feature name]"),
            ("### Phase 1: [name]", "[name]"),
            ("- [ ] [machine-verifiable item]", "[machine-verifiable item]"),
            ("- [측정 가능한 지표](가정)", "[측정 가능한 지표]"),
            ("- [Measurable metric](assumption)", "[Measurable metric]"),
            ("- Next.js — [근거](가정)", "[근거]"),
            ("- Next.js — [근거](TODO)", "[근거]"),
            ("- Next.js — [근거][변경 금지]", "[근거]"),
            ("- Next.js — [근거][필요 시 `[변경 금지]` 또는 `(가정)`]", "[근거]"),
            ("- 이번 버전에서 [X]는 구현하지 않습니다.", "[X]"),
            ("(Phase 2 requires Phase 1's [X])", "[X]"),
            ("- Next.js — [근거]()", "[근거]"),
            # one line of a type listing is not a link definition
            ("### Phase 1: [이름]\n\n[이름]: string", "[이름]"),
            ("### Phase 2: Sharing (Phase 2 requires Phase 1's [X])", "[X]"),
            ("본문 [누가, 어떤 상황에서, 무엇을 이루려고]", "[누가, 어떤 상황에서, 무엇을 이루려고]"),
        )

    def test_inline_code_on_the_same_line_does_not_hide_a_slot(self):
        self.assert_failed(
            ("### Phase 2: `/api/share` 연동 (Phase 1의 [X] 필요)", "[X]"),
            ("### Phase 2: `share` API (requires Phase 1's [X])", "[X]"),
            ("### Phase 2: `a` `b` (Phase 2 requires Phase 1's [X])", "[X]"),
            ("### Phase 2: 5` 연동 (Phase 1의 [X] 필요)", "[X]"),
            ("### Phase 2: 공유 (Phase 1의 [X] 필요) `v2`", "[X]"),
            ("### Phase 2: [이름] (`v2`)", "[이름]"),
            ("- 이번 버전에서 [X]는 구현하지 않는다. `v2`", "[X]"),
            ("- [X] is not implemented in `v1`.", "[X]"),
            ("1. **[기능명]** — `/api` 호출", "[기능명]"),
            ("1. **`/api` 저장** — [한 문단]", "[한 문단]"),
            ("- [결정] — `next` 사용", "[결정]"),
            ("- `next` 사용 — [근거]", "[근거]"),
            ("- Next.js — [근거] (`next`)", "[근거]"),
            ("**목표 `a*b`:** [1문장]", "[1문장]"),
            ("- `p95` 200ms [(가정)]", "[(가정)]"),
            ("- `p95`: [측정 가능한 지표] `ms`", "[측정 가능한 지표]"),
        )

    def test_short_slot_outside_its_position_is_advised(self):
        self.assert_advised(
            ("[이름]", "[이름]"),
            ("[Product Name]", "[Product Name]"),
            ("[이름](Phase 1의 저장소 필요)", "[이름]"),
            ("[기능명][한 문단]", "[한 문단]"),
            ("[결정]: 이유는 나중에", "[결정]"),
        )

    def test_marker_standing_alone_is_advised(self):
        self.assert_advised(
            ("TODO", "TODO"), ("TBD", "TBD"), ("???", "???"), ("- TODO", "TODO"),
            ("* TBD", "TBD"), ("1. ???", "???"), ("> TODO", "TODO"),
            ("- [ ] TODO", "TODO"), ("- [x] TBD", "TBD"), ("[TBD]", "TBD"),
            ("_TBD_", "TBD"), ("**TODO**", "TODO"), ("- **TBD**.", "TBD"),
            ("(TODO)", "TODO"), ("본문 <!-- TODO -->", "TODO"),
            ("| 저장 | TODO |", "TODO"), ("| ??? | 저장 |", "???"),
            ("가격: ???", "???"), ("저장소: TBD", "TBD"), ("**저장소:** TODO", "TODO"),
            ("- 저장소: TBD (가정)", "TBD"), ("결제 — TODO", "TODO"),
            ("한 사람이 쓰는 앱이다. TODO", "TODO"), ("[디자인](TODO)", "TODO"),
        )

    def test_marker_followed_by_a_colon_is_advised(self):
        self.assert_advised(
            ("TODO: decide storage", "TODO"), ("**TODO:** 저장소", "TODO"),
            ("**TBD**: 저장소", "TBD"), ("TODO(담당자): 저장소", "TODO"),
            ("저장소는 아직 TODO: 나중에 정한다", "TODO"),
        )

    def test_fail_and_advisory_on_one_line_are_reported_apart(self):
        line, code, out, advisories = self.run_with(
            '[문제와 목표 2~3문장 — "왜" 포함] TODO'
        )
        self.assertEqual(code, 1)
        self.assertNotIn("TODO", check_line(out, 6))
        self.assertEqual(len(advisories), 1)
        self.assertIn(f"L{line} TODO", advisories[0])
        self.assertNotIn("문제와", advisories[0])

    def test_advisory_says_to_leave_intended_text_alone(self):
        *_, advisories = self.run_with("Hi [Name], your booking is confirmed.")
        self.assertIn("leave intended text as it is", advisories[0])

    def test_line_number_survives_a_preceding_fence_and_odd_line_breaks(self):
        # U+2028 is a line break to str.splitlines() but not to an editor.
        text = make_valid_prd().replace(
            self.ANCHOR, "```\n[X]\nTODO\n```\n앞\u2028뒤\n\n1. **[기능명]** — 설명\n"
        )
        code, out = run_validator(text)
        self.assertEqual(code, 1)
        self.assertIn(f"L{line_of(text, '1. **[기능명]')} [기능명]", check_line(out, 6))
        self.assertNotIn("ADVISORY", out)


class TestLongLines(unittest.TestCase):
    """A single huge line must not make the running time grow quadratically."""

    def assert_fast(self, line):
        example = SCRIPT.parents[3] / "docs" / "examples" / "bookmark-saas.md"
        text = example.read_text(encoding="utf-8") + "\n" + line
        start = time.perf_counter()
        code, out = run_validator(text)
        self.assertLess(time.perf_counter() - start, 1, msg=line[:20])
        self.assertEqual(code, 0, msg=out)

    def test_unclosed_links(self):
        self.assert_fast("[a](b" * 15000)

    def test_question_mark_run_followed_by_a_letter(self):
        self.assert_fast("?" * 64000 + "x")

    def test_similar_long_runs(self):
        for unit in (
            "(", "[", "_", " ", "`", "*", "<!--", "* ", "- ", "# ", "> ", ": ", ". ",
            "|", "TODO(", ": TODO ", "[이름](", "[이름](a", "[이름](<a", "[이름](a(b)",
            '[이름](a "b', "[이름](a 'b", "[이름](a (b", "[이름][a", "[이름](a) ",
            "`a` (", "`a` [이름] ", " — ", "**a** — ",
        ):
            with self.subTest(unit=unit):
                self.assert_fast(unit * (64000 // len(unit)) + "x")
        for prefix in (
            "[이름](a", "[이름](a ", "[이름](<a", '[이름](a "', "[이름]: a", "[이름][",
        ):
            for run in ("x", " ", "(b)", "()", "\\("):
                with self.subTest(prefix=prefix, run=run):
                    self.assert_fast(prefix + run * (64000 // len(run)) + "x")
        for prefix in (
            "- ", "- a — ", "1. **", "**a** ", "### Phase 1: ", ": TODO", "초",
            "[이름]:",
        ):
            with self.subTest(prefix=prefix):
                self.assert_fast(prefix + " " * 64000 + "x")


class TestVagueCriteria(unittest.TestCase):
    def run_with(self, criterion):
        text = make_valid_prd().replace("- [x] 기준 1", criterion)
        code, out = run_validator(text)
        self.assertEqual(code, 0, msg=out)
        advisories = [l for l in out.splitlines() if l.startswith("ADVISORY")]
        return line_of(text, criterion), advisories

    def test_vague_criterion_is_advised_with_its_line(self):
        for criterion, word in (
            ("- [ ] The UI is Intuitive.", "intuitive"),
            ("- [x] Search is fast.", "fast"),
            ("- [ ] 화면이 빠르게 열린다.", "빠르게"),
            ("- [ ] 직관적인 화면", "직관적"),
            ("- [ ] The second screen is fast.", "fast"),
        ):
            with self.subTest(criterion=criterion):
                line, advisories = self.run_with(criterion)
                self.assertEqual(len(advisories), 1)
                self.assertIn(f"L{line}:", advisories[0])
                self.assertIn(word, advisories[0].lower())

    def test_number_unit_or_command_silences_the_advisory(self):
        for criterion in (
            "- [ ] fast: first screen within 3s",
            "- [ ] fast: first screen within one second",
            "- [ ] 첫 화면이 몇 초 이내에 빠르게 열린다",
            "- [ ] fast: `npm run bench` passes",
            "- [ ] Breakfast entries are listed.",
        ):
            with self.subTest(criterion=criterion):
                self.assertEqual(self.run_with(criterion)[1], [])

    def test_only_acceptance_checkboxes_are_inspected(self):
        for old, new in (
            ("**목표:** 확장 기능 제공", "**목표:** 빠르게 확장"),
            ("- 지표 1 (가정)", "- [ ] 빠르게 (가정)"),
        ):
            with self.subTest(new=new):
                code, out = run_validator(make_valid_prd().replace(old, new))
                self.assertEqual(code, 0, msg=out)
                self.assertNotIn("ADVISORY", out)


class TestExamples(unittest.TestCase):
    def test_examples_pass_without_advisories(self):
        examples = sorted((SCRIPT.parents[3] / "docs" / "examples").glob("*.md"))
        self.assertTrue(examples)
        for path in examples:
            with self.subTest(path=path.name):
                code, out = run_validator(path.read_text(encoding="utf-8"))
                self.assertEqual(code, 0, msg=out)
                self.assertNotIn("ADVISORY", out)


class TestCliUsage(unittest.TestCase):
    def test_no_argument_exits_2(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 2)

    def test_missing_file_exits_2(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "/no/such/file/PRD.md"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)

    def test_error_messages_go_to_stderr(self):
        no_arg = subprocess.run(
            [sys.executable, str(SCRIPT)], capture_output=True, text=True
        )
        self.assertEqual(no_arg.stdout, "")
        self.assertIn("Usage", no_arg.stderr)
        missing = subprocess.run(
            [sys.executable, str(SCRIPT), "/no/such/file/PRD.md"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(missing.stdout, "")
        self.assertNotEqual(missing.stderr, "")

    def test_byte_order_mark_is_not_part_of_the_text(self):
        code, out = run_validator("\ufeff" + VALID_PRD[VALID_PRD.index("> "):])
        self.assertEqual(code, 0, out)

    def test_non_utf8_file_exits_2(self):
        with tempfile.NamedTemporaryFile(
            mode="wb", suffix=".md", delete=False
        ) as f:
            f.write("# 제목\n> 헤더\n".encode("euc-kr"))
            path = f.name
        try:
            result = subprocess.run(
                [sys.executable, str(SCRIPT), path],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("UTF-8", result.stderr)
        finally:
            pathlib.Path(path).unlink()


if __name__ == "__main__":
    unittest.main()
