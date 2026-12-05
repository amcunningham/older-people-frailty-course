# Older people and frailty: a CPD course for general practice

A 15-module self-study course on the care of older people, written from NICE guidelines and other UK sources. About 5 hours 20 minutes in total. Each module has learning objectives, a summary of current guidance, a case with discussion, self-test questions and a reflection prompt.

**Read the course:** https://amcunningham.github.io/older-people-frailty-course/

## Modules

| | Module | Minutes |
|---|---|---|
| 1 | Understanding ageing | 15 |
| 2 | Frailty: recognition and grading | 20 |
| 3 | Multimorbidity and comprehensive geriatric assessment | 20 |
| 4 | Polypharmacy, medication review and deprescribing | 25 |
| 5 | Delirium | 20 |
| 6 | Weight loss, malnutrition and sarcopenia | 20 |
| 7 | Dementia | 25 |
| 8 | Depression in later life | 15 |
| 9 | Osteoporosis and fragility fracture | 20 |
| 10 | Cardiovascular medicine in older people | 25 |
| 11 | Blood results: kidney injury, low sodium and myelodysplasia | 25 |
| 12 | Capacity, consent and decision-making | 25 |
| 13 | Safeguarding adults in care homes | 20 |
| 14 | Falls | 20 |
| 15 | End-of-life care and advance care planning | 25 |

## Provenance

The course was written by Claude, an AI model made by Anthropic, on 5 December 2026, at the request of a GP, for personal CPD. It has not been peer reviewed.

Each module was written from the guidance linked in its source list, checked on 5 December 2026. Guidance changes; read the linked sources before changing practice. Summaries of NICE guidance are paraphrased, and the original guidance is the authority.

Law and guidance differ between the four UK nations in places. Where they do, the module says so.

## Known limits

- NICE CKS pages could not be opened when the course was written. They are listed as companion reading, and the content rests on the NICE guidelines themselves.
- The myelodysplasia section (module 11) draws on the first three pages of the British Society for Haematology management guideline: epidemiology, risk groups, supportive care and the indication for erythropoiesis-stimulating agents. The rest of that guideline and its companion on diagnosis were not available, so the advice on tests before referral and the outline of other treatments rest on standard practice and NICE technology appraisals.
- The osteoporosis module uses NICE's published extracts of NG259 and the Royal Osteoporosis Society summary. It omits the full wording on who to assess and the treatment criteria.
- A few items were written from memory because the source page was blocked: 4AT scoring, the Clinical Frailty Scale descriptions, the 2024 Lancet Commission figures, the antihypertensive withdrawal trial and the capacity case law.
- Whether the Liberty Protection Safeguards consultation has opened since the June 2026 Supreme Court judgment was not confirmed.

## How it is built

The course is one self-contained HTML page, `docs/index.html`, which GitHub Pages serves. It is generated from plain-text content files.

```
content/01.txt … 05.txt   module text, three modules per file
template.html             page shell: styles and script
build.py                  builds docs/index.html
docs/index.html           the built page
```

To rebuild after editing content (Python 3.8 or later, no dependencies):

```
python3 build.py
```

The build stops with an error if a module is missing a section, a question does not have four options and one correct answer, or a table row has the wrong number of cells.

### Content format

| Line starts with | Meaning |
|---|---|
| `@module id \| Part \| Title \| minutes` | Starts a module |
| `@lead` | One-sentence summary |
| `@obj` | Learning objectives follow as `- ` lines |
| `## ` | Section heading |
| `- ` | Bullet |
| `\|` | Table row; the first row is the header |
| `!pp`, `!new`, `!warn` | Practice point, what changed, caution |
| `@case Title` | Case; `? ` lines are questions, `> ` lines are the discussion |
| `@quiz` | Questions: `Q ` question, `- ` wrong option, `+ ` correct option, `= ` explanation |
| `@src` | Sources as `- [Title](url) \| note` |
| `@reflect` | Reflection prompt |

Inline text supports `**bold**` and `[link text](url)`.

## Progress and notes

The page saves progress, self-test answers and reflections in the reader's own browser (local storage); they are not sent anywhere. Fonts load from Google Fonts. The page also contains sync code that runs only when it is opened as a Claude artifact; it does nothing on GitHub Pages.
