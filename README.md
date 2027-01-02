# Startup submission intake

Checks startup submissions, asks for what is missing, links duplicates and leaves the real decisions to a person.

![Result of the three sample submissions](docs/result.svg)

One Python file, standard library only. All three startups are fictional.

```bash
git clone https://github.com/9BaoTran1/startup-intake
cd startup-intake
python intake.py submissions.json   # prints the result as JSON
python -m unittest                  # 7 tests
```

| Submission | Status | Why |
|---|---|---|
| S-001 AlpenCharge AG | `ready` | complete |
| S-002 LakeSense | `needs_info` | development stage is missing, so we ask for it |
| S-003 Alpencharge | `duplicate` | same name, website and product as S-001 |

## The rules

1. **Missing information: keep and ask.** Rejecting would lose a good startup over one empty field.
2. **Duplicate: at least two of name, website and product match.** In my work with quotations I recognise a repeat by its name and its drawing. Here the product description plays the role of the drawing, and the website adds a third check. One match alone is not proof, so it goes to a person. Email is not used: one address can submit several projects, two founders can submit the same startup from different addresses, and an email says nothing about the product itself.
3. **The script decides only where there is a clear rule.** New cases, and decisions with a large financial effect, go to a person (`human_review`).

Nothing is deleted. A duplicate is linked to the first submission, and a person chooses which version to keep.

## How it could connect

- **ProcessWire:** a hook on page save sends the submission as JSON to this step, together with earlier submissions. The status and reason are saved back on the page. Each submission keeps its ID, so if the same message arrives twice it is handled only once. `needs_info` prepares an email that asks for the missing fields.
- **Human assessment:** reviewers see `ready` and `human_review` in one list and make every assessment. The script never scores a startup.
- **Badge checkout:** this stays separate and opens only after a person has approved the result. Reviewers do not see payment status. This follows your principle that recognition is earned, not bought.

## Limits

The 0.8 text similarity is a starting value that I would tune on real submissions. This version does not recognise the same description in two languages.

The three rules are my own decisions. I used Claude for research, for suggesting the website check, and for writing the code and this README.
