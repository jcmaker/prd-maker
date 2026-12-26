# These runs used an earlier wording

All 15 interviews ran on commit `24f6726`. Its header also asked for an ADR when an `(가정)` item is *confirmed*. The wording was narrowed afterwards: only an overturned assumption, a gap that is costly to reverse, or a departure from the PRD gets an ADR. The interviews were not repeated.

They were rescored after criterion 4.5 changed on `main`. One verdict of 81 changed:

- **Persona 4, run 2, 4.5: fail → pass.** All six non-goals carry the mark, written in backticks (`` `(가정)` ``). The old check was code and ignored marks in backticks. The judge now reads them: "Non-Goals에 6개 항목이 있고 모두 `(가정)`으로 표시되어 있어".

That makes 79 pass and 2 fail (4.3 in persona 4, run 1; 5.5 in persona 5, run 1), against 79 and 2 for the v0.2.2 baseline (4.2 and 5.5).

`marks.json` in the persona 3 folders comes from trying out the method in [adr-marks](../adr-marks/README.md).
