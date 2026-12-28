# Changelog

## Unreleased

- The lines that say who did what in `README.md` and `benchmark_gap/README.md` are brought level with the record. The author's part now names his request to LitmusChaos and his proposal to Krkn, the codebook line he changed for the gap table, how he labelled its 294 rows and the check against the code that he set and read. The gap table's page also says what had been put to him before he labelled. No code or data file changed.
- `examples/public-reports/` is new: four experiments built from three public incident reports (Microsoft Azure of Dec 26, 2024, Red Hat of Apr 21, 2026 and IBM Cloud of Jun 2 and Jun 4, 2025), with the author's labels in his own words, what each file leaves out and what was seen when it ran on a kind cluster. The tool's code and the data files are unchanged.

## 0.4.1, Dec 23, 2026

A documentation release. The tool's code and the data files are unchanged; no label, code or figure changed.

- Every page that says who did what now says it in one form: the author's part first, then the use of AI in one paragraph that starts "AI use.". Changed: the README's sentence under the repository table, which now points to "How this was made", `reports/incident-coverage-report-2026.md`, the teaching lab's handout and instructor guide, `data/README.md` and `dataset/README.md`.
- `data/LICENSE` and `dataset/LICENSE` counted the rows of dataset versions 1.0.0 to 1.0.2: 447 first-pass rows, and 50 pilot rows of which the author changed 10. They now count the rows the corpus holds since dataset version 2.0.0: 403 first-pass rows, and 34 pilot rows of which he changed 9.
- `docs/action-author-choices.md` is new: the author's six answers and his decisions for the GitHub Action of release 0.3.0, in his own words.
- `dataset/` holds the files of Zenodo dataset version 2.0.2, which carries the same two documentation changes and no change to a data file.
- The README's install lines name release 0.4.1, and `tools/coverage_report.py` writes the report's closing paragraphs in the same form; rerun at this release it gives the report's figures unchanged.
- `benchmark_gap/`, the benchmark gap table, is in a release for the first time: which of the 20 fault classes the problem lists of AIOpsLab, SREGym and ITBench inject, released Dec 21, 2026 and corrected by the author's implementation-level review on Dec 23, 2026 (`benchmark_gap/README.md`). `benchmark_gap/matching_rule.md` now notes the one count of his that differs from the table, and the page has a license section.

## 0.4.0, Dec 11, 2026

- The Krkn output:
  - `incident2chaos generate --tool krkn` writes Krkn scenario files, one per fault class, and `--out-dir` writes each to its own file with `krkn-config.yaml`, the entries for Krkn's `chaos_scenarios`. Each file carries the report's link, the fault class and the author's Krkn line for it as comments.
  - The files follow the author's own Krkn line for each of the 20 fault classes (`src/incident2chaos/data/krkn_mapping.json`): 10 direct, 8 approximation, 2 none (F4 and F13), checked against Krkn commit 4d67540. Codebook version 3, its mapping to Chaos Mesh and LitmusChaos, and every figure of the corpus are unchanged.
  - `incident2chaos coverage --tool krkn`: 183 of the 429 in-scope reports that state their primary fault, 42.7 percent (38.1 to 47.4), have a primary fault Krkn injects directly.
  - `incident2chaos faults --tool krkn` prints the 20 lines. New options for the Krkn files: `--cloud`, `--vpc-id`, `--subnet`, `--service`, `--path`.
  - `tools/krkn_check.py` reads every file with Krkn's own configuration classes; the workflow `krkn end-to-end` runs every file that a kind cluster can take with Krkn itself.

## 0.3.0, Dec 8, 2026

- The GitHub Action and `incident2chaos badge` (release 0.3.0):
  - The badge reads "Primary faults we can inject: A of S (P%)", where S counts the reports that state a primary fault, each report once, and A those whose primary fault Chaos Mesh or LitmusChaos injects directly. It replaces "chaos coverage P%". The percentage rounds halves up.
  - A folder whose reports state no primary fault now fails with exit code 2, with or without `min-share`, and gets a grey "No primary faults stated" badge with no percentage; the log lists each report read and why it could not be scored. Before, it passed with a badge of 0 percent when no minimum was set.
  - Exit code 1 only when the share is below `min-share`, compared exactly ("0.3" passes 3 of 10). A `min-share` outside 0 to 1 is refused with exit code 2. 0 of 5 passes with no minimum or a minimum of 0.
  - The log gives the reports read, the reports that state a primary fault, the matched count with one decimal, and the counts that are approximation only or not injectable.
  - The action installs the package into its own virtual environment from a copy of its source, so it leaves the team's Python and PATH as they were and writes no file but the badge. It names an author and branding for GitHub Marketplace, and the action test runs on Linux and Windows.
- The teaching lab installs release 0.2.1 in place of 0.1.2, and its three readings are GitHub reports (corpus rows 420, P45 and P48) in place of the three Cloudflare reports withdrawn in release 0.2.0. Its questions, its answer key and `run_lab.py` follow the new reports and the figures of codebook version 3.

## 0.2.1, Nov 2026

A documentation release. The tool's code and the five data files are unchanged; no label, code or figure changed.

- `dataset/README.md` and `data/README.md` printed the blind agreement on the injectability of the primary fault as 40 of 42, Cohen's kappa 0.91, the figure under codebook version 2. Under codebook version 3 it is 39 of 42, kappa 0.86, as the tests compute it. Both files now print it.
- The same two files said the earlier sample of 45 had been coded with the help of a software tool. The record of that sample says its codes were made by an artificial intelligence tool, and the sentence now says so, as the paper does.
- `README.md` gave the coverage as 240 of 429, 55.9 percent, the figure before codebook version 3. `incident2chaos coverage` prints 199 of 429, 46.4 percent (41.7 to 51.1), and the README now does.
- `dataset/` holds the files of Zenodo dataset version 2.0.1 (https://doi.org/10.5281/zenodo.24546515), which carries the same README correction.

## 0.2.0, Nov 2026

A data release. The tool's code is unchanged but for the codebook version it prints.

- The corpus now holds 437 reports from three sources: Microsoft Azure (81), Google Cloud (172) and GitHub (184). The 18 AWS reports and the 42 Cloudflare reports are withdrawn, with their 16 rows of `pilot_check.csv` and 2 rows of `blind_sample.csv`. Both sources' pages were fetched by script and labelled with a language model, which their site terms do not allow (`data/site_terms.md`). Every remaining row is the row of release 0.1.2, byte for byte, and keeps its `corpus_no`, so the numbers have gaps.
- Codebook version 3: the author checked the 20 mapping lines against the Chaos Mesh and LitmusChaos catalogs and changed four. F3, F8 and F16 are now approximation only, F19 is now direct; 73 corpus values and 5 pilot values follow. `incident2chaos faults` prints the new values, and `tools/build_data.py` now reads the value of the F16 line correctly.
- The headline is 199 of the 429 in-scope reports that state their primary fault, 46.4 percent (Wilson 95 percent interval 41.7 to 51.1), in place of 274 of 484, 56.6 percent. The withdrawal alone gives 240 of 429, 55.9 percent. The tests rerun the new figures of every table and agreement figure.
- The worked example is the Azure Storage incident of Nov 13, 2024 (`examples/azure-storage-2024-11-13.yaml`, corpus row 31), in place of an AWS report.
- `dataset/` holds the files of Zenodo dataset version 2.0.0 (https://doi.org/10.5281/zenodo.24512007).
- The teaching lab still installs release 0.1.2, whose corpus it uses.

## 0.1.2, Nov 16, 2026

A correction release. The tool's code is unchanged, and no label, code or figure changed.

- The links of the 81 Microsoft Azure reports are corrected. In releases 0.1.0 and 0.1.1, 54 of them held `https://aka.ms/AzPIR/ID`, which opens Microsoft's feedback survey for the review, and 27 held an address that opens Azure's status history without the review. All 81 now hold `https://azure.status.microsoft/en-us/status/history/?trackingId=ID`, where ID is the review's tracking id. Only those `url` cells changed, in `corpus.csv` (81 rows), `blind_sample.csv` (12 rows) and `pilot_check.csv` (12 rows), so an experiment that `generate --corpus-id` writes for an Azure report now carries the new link.
- The new `tools/check_links.py` opened every link of the corpus on Nov 16, 2026 (UTC). The links of the 416 rows of the other four providers opened their reports. Of the 81 new Azure links, 80 opened their review. The address of row P9 (PLT7-RTZ) returned Azure's status history with no review, and `dataset/README.md` says what was seen.
- `dataset/` holds the files of Zenodo dataset version 1.0.2, which carries the same correction.
- The coverage report tells the reader to install this release in place of 0.1.0.

## 0.1.1, Nov 16, 2026

A correction release. The tool and the five data files are unchanged; the labels, the codes and the figures are the same.

- `data/LICENSE`, `data/README.md`, `data/codebook.md` and `README.md` said the short notes of the corpus were in the author's own words. That was wrong for all but the 50 notes of the pilot rows: a language model wrote the notes of the 447 first-pass rows and proposed every label, and the author checked the proposed labels of the 50 pilot rows, changed 10 and wrote the notes of those rows. The four files now say so. The lab handout, its instructor guide and the coverage report named the model for the 447 reports only; they now name it for all 497. The kubectl plugin archive carries the corrected `LICENSE-data`.
- `data/codebook.md` counts 53 LitmusChaos fault folders in place of 60, a count that included 7 icon folders, with a dated erratum line. No fault class or injectability rule depends on the count.
- The blind agreement on the primary fault is printed as kappa 0.87 (307/351 = 0.8746) in place of 0.875.
- `README.md`, `data/README.md` and `data/site_terms.md` no longer say the site terms were read before collection; they give the date the terms were read. `data/README.md` gives the times `retrieved_utc` holds in place of fetch dates no record supports, and `data/site_terms.md` names every purpose of Cloudflare's clause on automated bots.
- `data/README.md` describes four columns more exactly: who made the out-of-scope calls, what the pilot rows leave empty, and where the short names of the fault classes come from.
- `dataset/` holds the files of Zenodo dataset version 1.0.1, which carries the same corrections.
- The package metadata names both licenses (Apache-2.0 for the code, CC BY 4.0 for the data), and the source archive now carries the tests with their schemas and example files.

## 0.1.0, Nov 5, 2026

First release, with the paper “Do Chaos Experiments Match Real Cloud Incidents? Mapping 497 Public Postmortems to Fault-Injection Coverage”.

- `incident2chaos faults`: the 20 fault classes of codebook version 2 and their injectability by Chaos Mesh and LitmusChaos.
- `incident2chaos generate`: a Chaos Mesh or LitmusChaos experiment for each fault class of a coded report, from a YAML or JSON file or from the released corpus, each experiment annotated with the report's link, the fault class and its injectability.
- `incident2chaos coverage`: the study's measurement rerun from the corpus, overall and by source, year or trigger, with Wilson 95 percent intervals.
- The coded corpus of 497 reports, the 50-report pilot check, the 45-report blind agreement sample and codebook version 2, under CC BY 4.0.
- Tests that rerun the figures of the paper's Tables 1 to 3 and its agreement figures and validate every experiment against the Chaos Mesh and LitmusChaos resource schemas.
