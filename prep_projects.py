"""Copy the student files of the credit projects into the website. Only files named here are published.
Project 04 is published as a solved example. The other solutions, the answer notes and the defence sheet are never copied. Run before `quarto render`."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re, shutil
import nbformat

here = Path(__file__).resolve().parent
source = here.parent / "credit_projects"
out = here / "projects"; out.mkdir(exist_ok=True)
REPO = "MarcinPlodzien/deep-learning-for-scientific-discovery"
UPLOAD = "https://www.dropbox.com/request/kcxwubloocla3i3844at"
RAW = f"https://github.com/{REPO}/raw/main/projects/"
ROWS = [("01_exoplanets", "Exoplanets in the Kepler data", "Astronomy", "table", "Which dips in the light of a star are caused by a planet?"),
        ("02_mars_surface", "Landforms on the surface of Mars", "Planetary science", "images", "Which landforms can a network recognise, and what happens to the rare ones?"),
        ("03_land_from_space", "Land cover in satellite images", "Earth science", "images", "What does a convolutional network see that a perceptron misses?"),
        ("04_particle_jets", "Particle jets at the Large Hadron Collider", "Physics", "table", "Which particle started the jet?"),
        ("05_cancer_tissue", "Tissue types in colorectal cancer", "Biology and medicine", "images", "Does a network recognise tissue by its colour or by its texture?"),
        ("06_scientific_abstracts", "Fields of science in the words of abstracts", "Language", "table with text", "Are learned word vectors enough to recognise the field of an article?")]
def colab(name):
    return f"https://colab.research.google.com/github/{REPO}/blob/main/projects/{name}"

table = []
for folder, title, field, kind, question in ROWS:
    n = folder[:2]
    data, = (source / folder / "starter").glob("P??_data.*")
    shutil.copyfile(data, out / data.name)
    brief = f"P{n}_brief.pdf"
    shutil.copyfile(source / folder / "description/project_description.pdf", out / brief)
    with ZipFile(out / f"P{n}_notebooks.zip", "w", ZIP_DEFLATED) as z:
        for part in ("description", "starter"):
            name = f"P{n}_{part}.ipynb"
            original = source / folder / part / name
            z.write(original, name)
            nb = nbformat.read(original, 4)
            label = "description" if part == "description" else "starter notebook"
            nb.cells[0].source = re.sub(r"^# .*\n+", "", nb.cells[0].source)
            front = nbformat.v4.new_raw_cell(f'---\ntitle: "{title}"\nsubtitle: "Credit project {n}, {label}"\n---'); front["id"] = "front"
            badge = nbformat.v4.new_markdown_cell(f'<a href="{colab(name)}"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open in Colab"></a>'); badge["id"] = "badge"
            nb.cells = [front, badge] + nb.cells
            nbformat.write(nb, out / name)
        z.write(out / brief, brief)
    if n == "04":
        table.append(f"| {n} | **{title}**<br>**Solved example.** {question} | {field}, {kind} | [Description](P04_description.ipynb) · [Solved notebook](P04_example_solution.ipynb) · [Open in Colab]({colab('P04_example_solution.ipynb')}) | [Example report (PDF)](P04_example_report.pdf) · [Example files (ZIP)](P04_example.zip) · [Data]({RAW}{data.name}) |")
        continue
    table.append(f"| {n} | **{title}**<br>{question} | {field}, {kind} | [Description](P{n}_description.ipynb) · [Starter](P{n}_starter.ipynb) · [Open starter in Colab]({colab(f'P{n}_starter.ipynb')}) | [Notebooks (ZIP)](P{n}_notebooks.zip) · [Data]({RAW}{data.name}) · [Brief (PDF)]({brief}) |")

# the only solution that is published
nb = nbformat.read(source / "04_particle_jets/solution/P04_solution.ipynb", 4)
with ZipFile(out / "P04_example.zip", "w", ZIP_DEFLATED) as z:
    z.write(source / "04_particle_jets/solution/P04_solution.ipynb", "PROJECT_04_BUILDER_BOBBY/PROJECT_04_BUILDER_BOBBY.ipynb")
    z.write(source / "example_report/report.pdf", "PROJECT_04_BUILDER_BOBBY/PROJECT_04_BUILDER_BOBBY.pdf")
    for f in sorted((source / "example_report").iterdir()):
        if f.name in ("report.tex", "references.bib") or f.name.startswith("fig_"):
            z.write(f, "PROJECT_04_BUILDER_BOBBY/PROJECT_04_BUILDER_BOBBY_report/" + f.name)
nb.cells[0].source = re.sub(r"^# .*\n+", "", nb.cells[0].source)
front = nbformat.v4.new_raw_cell('---\ntitle: "Particle jets at the Large Hadron Collider"\nsubtitle: "Solved example of a credit project"\n---'); front["id"] = "front"
nb.cells.insert(0, front)
nbformat.write(nb, out / "P04_example_solution.ipynb")
shutil.copyfile(source / "example_report/report.pdf", out / "P04_example_report.pdf")
for stale in ("P04_starter.ipynb", "P04_notebooks.zip"): (out / stale).unlink(missing_ok=True)

with ZipFile(out / "report_template.zip", "w", ZIP_DEFLATED) as z:
    for name in ("report.tex", "references.bib", "report.pdf"):
        z.write(source / "report_template" / name, "report_template/" + name)
shutil.copyfile(source / "report_template/report.pdf", out / "report_template.pdf")
shutil.copyfile(source / "common/rules_and_rubric.pdf", out / "student_guide.pdf")
shutil.copyfile(source / "oral_exam/oral_questions.pdf", out / "oral_questions.pdf")

upload = f"[Upload your ZIP file]({UPLOAD}){{.btn .btn-primary}}" if UPLOAD else "The Dropbox link for the upload will appear here."
(out / "index.qmd").write_text(f'''---
title: "Credit projects"
toc: true
code-tools: false
---

**Deadline for the notebook and the report: Sunday, 14 February 2027, 23:00 (Kraków time).**

Project 4 is a **solved example**. Its [notebook](P04_example_solution.ipynb) and its [report](P04_example_report.pdf) show what we expect. Choose one of the other five projects and work on it individually. Several students may choose the same topic. Send the lecturer an email with your choice before you begin. You may also propose a project on data from your own research. It follows the same six steps and has the number 00.

All projects follow the same path. You explore the data, draw maps with PCA, t-SNE and UMAP, train two neural networks, tune them with Optuna, test them once and carry out one small experiment of your own. A laptop without a graphics card is sufficient.

## The projects

| | Project | Field and data | Notebooks | Download |
|---|---|---|---|---|
{chr(10).join(table)}

: {{tbl-colwidths="[4,34,16,24,22]"}}

Read the description first. It explains the goal, the data, what we expect and the six tasks. Then work in the starter notebook, which introduces every method with a small example. The starter downloads its data automatically.

## What we expect

1. The question in your own words.
2. A description of the data with one figure.
3. Three maps, coloured by class, and a written prediction of the most frequent mistake.
4. Two different architectures, described by their layers and numbers of weights and shown in a figure, with their training and validation curves.
5. A search for good settings with Optuna, and a comment on whether it helped.
6. One final test with accuracy, its standard error, the recall of every class and two confusion matrices in percent.
7. Your own small experiment, described in Task 6.
8. A discussion with one mistake explained, one limitation and one idea for a further test.
9. A short report of three to five pages.

A high score of the network is not required. An unexpected result that is well explained is as good as an expected one.

## The report

The report has three to five pages and the form of a short scientific article. Every number and figure in it comes from your notebook. A figure shows both architectures, and equations state the loss function and the algorithm that minimises it.

::: {{.callout-important}}
**The format is a suggestion.** The template and the example report show one good way to write the report. You may organise it in your own way, provided that it is clear, complete and well written.
:::

[LaTeX template (ZIP)](report_template.zip){{.btn .btn-primary}} [Preview (PDF)](report_template.pdf){{.btn .btn-outline-primary}} [Student guide (PDF)](student_guide.pdf){{.btn .btn-outline-primary}}

The [example report](P04_example_report.pdf) shows a finished one. The lists in italics state the recommended content of each section. Your own report does not contain them. The ZIP file can be opened directly in Overleaf with *New project*, *Upload project*.

## Upload and file names

**Deadline: Sunday, 14 February 2027, 23:00 (Kraków time).**

Everyone uploads **one ZIP file**. The upload page asks for a password, which you receive from the lecturer. Bobby the Builder, who chose Project 03, sends `PROJECT_03_BUILDER_BOBBY.zip`, which contains

| File | Name inside the ZIP |
|---|---|
| notebook, with all cells run in order and the outputs saved | `PROJECT_03_BUILDER_BOBBY.ipynb` |
| report | `PROJECT_03_BUILDER_BOBBY.pdf` |
| folder with the sources of the report (`.tex`, `.bib` and figures) | `PROJECT_03_BUILDER_BOBBY_report` |

- Use capital letters and the order project number, surname, first name, separated by underscores.
- Write no Polish letters and no spaces. Łukasz Żak writes `ZAK_LUKASZ`.
- For a corrected version add `_v2` to the name of the ZIP file, for example `PROJECT_03_BUILDER_BOBBY_v2.zip`.
- A project on your own topic has the number `00`. Bobby the Builder then sends `PROJECT_00_BUILDER_BOBBY.zip`, with the same number in the names inside.
- Do not include the data file.

{upload}

## Oral examination

At the examination you show one figure from your project, explain one decision you made and answer three questions, which you draw from the [list of oral exam questions](../exam-questions.qmd).
''')
tex = (source / "oral_exam/questions.tex").read_text()
questions = [q.replace("--", "–").replace("~", " ") for q in re.findall(r"\\newcommand\{\\q\w\}\{(.*)\}\s*$", tex, re.M)]
assert len(questions) == 17 and not any("\\" in q or "{" in q for q in questions)
(here / "exam-questions.qmd").write_text('''---
title: "Oral exam questions"
code-tools: false
---

We discuss your [credit project](projects/index.qmd) first. Then you draw three questions from this list, one from each part, and answer them in your own words.

- **Part 1**, questions 1 to 6: basics of artificial intelligence, data, training and overfitting.
- **Part 2**, questions 7 to 12: convolutional networks, dimensionality reduction, anomaly detection, autoencoders, time series and reinforcement learning.
- **Part 3**, questions 13 to 17: text, word vectors, attention and language models.

You may exchange one question once. You then draw another question from the same part.

## Questions

''' + "\n".join(f"{i}. {q}" for i, q in enumerate(questions, 1)) + '''

[Oral exam questions (PDF)](projects/oral_questions.pdf){.btn .btn-outline-primary}
''')
print("projects:", sorted(p.name for p in out.iterdir()))
