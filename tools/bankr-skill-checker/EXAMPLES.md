# EXAMPLES - Bankr Skill Checker

Pinned snapshot: https://github.com/BankrBot/skills@8ee1465861bded02880324ae200d400e1b034936

Each example is a synthetic fixture in a temp directory. Text and
`--json` outputs below are DERIVED from `bankr_skill_checker.py`
logic. Labels: FACT (observed in fixture), DERIVED (computed by
checker), UNKNOWN (not known).

Run any example as:

    python3 bankr_skill_checker.py <skills-dir>
    python3 bankr_skill_checker.py --json <skills-dir>

## 1. Good (FACT: closed front matter, short description)

Fixture: `good/SKILL.md`

    ---
    name: good
    description: Short description.
    ---

Text (DERIVED):

    bankr_skill_checker: 0 problem(s)

JSON (DERIVED):

    {
      "ok": true,
      "problems": []
    }

## 2. Unclosed front matter (FACT: no closing fence)

Fixture: `bad/SKILL.md`

    ---
    name: bad
    description: Short.

Text (DERIVED):

    PROBLEM bad/SKILL.md: unclosed front matter
    bankr_skill_checker: 1 problem(s)

JSON (DERIVED): `{"ok": false, "problems": ["bad/SKILL.md: unclosed front matter"]}`

## 3. Lowercase-only skill.md (FACT: only `skill.md`)

Fixture: `lower/skill.md` with the good content above.

Text (DERIVED):

    PROBLEM lower: lowercase-only skill.md (expected SKILL.md)
    bankr_skill_checker: 1 problem(s)

JSON (DERIVED): `{"ok": false, "problems": ["lower: lowercase-only skill.md (expected SKILL.md)"]}`

## 4. Long description (FACT: 1025 characters)

Fixture: `long/SKILL.md` with `description:` followed by 1025 `x`
characters, front matter closed.

Text (DERIVED):

    PROBLEM long/SKILL.md: description 1025 chars > 1024
    bankr_skill_checker: 1 problem(s)

JSON (DERIVED): `{"ok": false, "problems": ["long/SKILL.md: description 1025 chars > 1024"]}`

Status: UNTESTED as standalone CLI runs. I ran nothing locally;
these DERIVED outputs are verified only by the self-test checks
in `self_test.py` once HivemindOS logs a passing run. No publish,
post or upload.
