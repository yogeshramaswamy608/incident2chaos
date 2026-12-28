# incident2chaos

![Primary faults we can inject: 199 of 429 (46%)](.github/badges/corpus-coverage.svg)

Chaos experiments derived from real cloud incidents.

A post-incident report, coded under a published codebook, goes in. A ready-to-run Chaos Mesh or LitmusChaos experiment, or a Krkn scenario file, for the failure it describes comes out, marked as a direct injection, an approximation, or not injectable.

The tool comes with the coded corpus of the study “Which Real Cloud Failures Can Chaos Tools Inject? A Mapping Study of 437 Public Post-Incident Reports and Two Fault Catalogs”: 437 public post-incident reports from Microsoft Azure, Google Cloud and GitHub, 2020 to 2026, each coded for its trigger and its fault classes. Its `coverage` command reruns the study's measurement: of the 429 in-scope reports that state their primary fault, 199 (46.4 percent, Wilson 95 percent interval 41.7 to 51.1 percent) have a primary fault in a class for which Chaos Mesh or LitmusChaos has a built-in fault. That is coverage at the level of fault classes, an upper bound on what can be reproduced. Release 0.2.0 withdrew the 60 reports of AWS and Cloudflare under those sites' terms (`data/site_terms.md`) and carries codebook version 3, the author's check of the 20 mapping lines.

## Worked example, under five minutes

You need Python 3.9 or later. The package is on PyPI: https://pypi.org/project/incident2chaos/

```bash
pip install incident2chaos==0.4.1
incident2chaos faults
```

`faults` lists the 20 fault classes of the codebook and what the two tools can inject for each (A direct, P approximation only, N not injectable).

Take the Azure Storage incident of Nov 13, 2024, when Blob and Data Lake storage accounts were unreachable in several regions. Its review is coded in `examples/azure-storage-2024-11-13.yaml`: trigger T3, primary fault F9 (DNS resolution failure), then F15, F16 and F14.

```bash
curl -sLO https://raw.githubusercontent.com/yogeshramaswamy608/incident2chaos/v0.4.1/examples/azure-storage-2024-11-13.yaml
incident2chaos generate --report azure-storage-2024-11-13.yaml --all-faults \
  --namespace shop --label app=checkout --dependency-label app=orders-db \
  --host mystorageaccount.blob.core.windows.net --out storage-experiments.yaml
```

The file holds four Chaos Mesh experiments: a DNSChaos that fails the lookups of the storage endpoint for the `app=checkout` pods (F9, direct), an IOChaos that corrupts reads of the configuration files, to approximate a bad configuration state (F15, approximation), a NetworkChaos partition from the `app=orders-db` pods (F16, approximation) and an HTTPChaos that returns error responses (F14, direct).

The end-to-end test (workflow `end-to-end`) builds a Kubernetes cluster with kind, installs Chaos Mesh, and applies every Chaos Mesh experiment the tool writes: all 17 reached the injected state. Every LitmusChaos experiment it writes is accepted by the Kubernetes API server with the LitmusChaos resource definitions installed; running them needs the LitmusChaos operator.

Every experiment carries the report's link, the fault class and the injectability as annotations, so a team can trace each experiment to the incident behind it.

To run the experiments, install [Chaos Mesh](https://chaos-mesh.org/docs/quick-start/) or [LitmusChaos](https://docs.litmuschaos.io/) in a test cluster, read the file, set the targets to your own services, and apply it with `kubectl apply -f storage-experiments.yaml`. Run chaos experiments only on systems you own and are allowed to test.

A report from the released corpus can be used directly by its number:

```bash
incident2chaos generate --corpus-id 31 --tool litmus
```

## Krkn

From release 0.4.0 the tool also writes [Krkn](https://github.com/krkn-chaos/krkn) scenario files. Krkn is a chaos tool for Kubernetes and OpenShift. Codebook version 3 maps the 20 fault classes to Chaos Mesh and LitmusChaos only, so the Krkn output follows a separate mapping: the author's own line for each class, which says whether Krkn injects it directly, only by approximation, or not at all, and with which scenario. The lines were checked against Krkn commit 4d67540 (Dec 11, 2026) and are in `src/incident2chaos/data/krkn_mapping.json`. `incident2chaos faults --tool krkn` prints them.

Of the 20 classes, Krkn injects 10 directly, 8 by approximation and 2 not at all:

| Krkn | Fault classes |
|---|---|
| Direct | F1, F2, F5, F6, F7, F9, F10, F11, F12 (on bare-metal nodes only), F14 |
| Approximation | F3, F8, F15, F16, F17, F18, F19, F20 |
| None | F4 (Power Outage reaches one cluster, not a region or a provider's control plane), F13 (at commit 4d67540, Time Scenarios sets no clock) |

```bash
pip install incident2chaos==0.4.1
incident2chaos generate --corpus-id 31 --tool krkn --all-faults \
  --namespace shop --label app=checkout --out-dir krkn-scenarios
```

Krkn reads each scenario from its own file, so `--out-dir` writes one file per experiment and `krkn-config.yaml`, which holds the entries for `chaos_scenarios` in Krkn's `config/config.yaml`. Some Krkn scenario types refuse keys they do not know, so the report's link, the fault class and the author's line for it are comments at the top of each file. Without `--out-dir` the files come as one stream on standard output, each document headed by its file name.

The Krkn options: `--cloud` gives the `cloud_type` of the node scenarios (F2; `aws` or `gcp` also selects the zone outage of F3), `--vpc-id` and `--subnet` the subnets of an AWS zone outage, `--service` and `--path` the Kubernetes service and the HTTP path that Service Hijacking and HTTP Load act on (default: the value of `--label`, and `/`). The node scenarios select the nodes labelled `node-role.kubernetes.io/worker`, as Krkn's own examples do; on a cluster whose nodes carry no such label, give one node with `--node`. DNS Outage (F9) blocks every query on port 53 from the target pods, so `--host` does not narrow it.

`incident2chaos coverage --tool krkn` measures the corpus under these lines: of the 429 in-scope reports that state their primary fault, Krkn injects 183 directly (42.7 percent, Wilson 95 percent interval 38.1 to 47.4 percent), against 199 for Chaos Mesh or LitmusChaos. The difference is F19, data corruption: 16 primary faults that Krkn only approximates. F13 is no report's primary fault. `tools/krkn_check.py` reads every file the tool writes with Krkn's own configuration classes at that commit. The workflow `krkn end-to-end` runs each file that a kind cluster can take with Krkn at that commit, one at a time: on Dec 11, 2026 all 14 (F1, F5, F6, F8 to F11, F14 to F20) ran, Krkn exited with code 0 and its log showed the fault on its target each time. The files for F2, F3, F7 and F12 need cloud or bare-metal nodes, or a node the cluster can afford to lose, and were not run there.

## As a kubectl plugin

On Linux and macOS, with Python 3.9 or later on the PATH as `python3`, the tool also runs as a kubectl plugin. The GitHub release v0.4.1 carries it as the archive `kubectl-incident2chaos.tar.gz`, which holds the plugin file `kubectl-incident2chaos` (the tool and the pure Python part of PyYAML) and its license files:

```bash
curl -fsSLO https://github.com/yogeshramaswamy608/incident2chaos/releases/download/v0.4.1/kubectl-incident2chaos.tar.gz
tar -xzf kubectl-incident2chaos.tar.gz kubectl-incident2chaos
sudo mv kubectl-incident2chaos /usr/local/bin/
kubectl incident2chaos faults
```

The Krew manifest for the plugin is `deploy/krew/incident2chaos.yaml`.

## Coverage

```bash
incident2chaos coverage            # the whole corpus
incident2chaos coverage --by source
incident2chaos coverage --by trigger
incident2chaos coverage --by year --json
```

Each report's injectability is derived from its primary fault class and its provider under the codebook's mapping, and checked against the value stored in the corpus. Give `--corpus FILE` to measure another corpus coded with the same columns.

## A coverage badge for your own postmortems

Code your team's postmortems as YAML files like the example above, in one folder, and add this workflow to your repository, for example as `.github/workflows/chaos-coverage.yml`:

```yaml
name: chaos coverage
on: [push, pull_request]
permissions:
  contents: read
jobs:
  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: yogeshramaswamy608/incident2chaos@v0.4.1
        with:
          reports: postmortems/coded
          badge: .github/badges/chaos-coverage.svg
          min-share: "0.5"   # optional
```

On each run the step reads every coded report in the folder and counts the reports that state a primary fault. Of those, it counts the ones whose primary fault Chaos Mesh or LitmusChaos can inject directly, and writes a badge such as "Primary faults we can inject: 3 of 5 (60%)". Each report counts once, even when several reports name the same fault class. The log shows the same count with one decimal, and how many reports stated no primary fault and were left out.

The step fails in three cases:

| Case | Exit code | Badge |
| --- | --- | --- |
| The share is below `min-share` (exactly at it passes) | 1 | The count and percentage |
| The folder holds no coded report | 2 | None written |
| No report in the folder states a primary fault | 2 | Grey, "No primary faults stated", no percentage |

Without `min-share`, or with `min-share: "0"`, any scored result passes, 0 of 5 included.

The step runs no fault experiment, contacts no cluster, reads no secret or token and sends nothing from your reports anywhere. The badge is the only file it writes; whether to commit or publish it is your team's choice. It installs incident2chaos into its own virtual environment, so your later steps keep their own Python.

A matched report is a candidate for a drill: run its experiment in staging (`incident2chaos generate --report FILE`) and check that the service recovers. A report whose primary fault has no direct match shows a failure your team still has to find a way to test.

The same check works locally: `incident2chaos badge --reports postmortems/coded --out chaos-coverage.svg`.

## Coding a new report

Write a YAML file like the example:

```yaml
id: my-incident-2026-11-01
title: Summary of the incident
url: https://example.com/postmortem
source: Google Cloud incident report  # optional; the provider, kept with the report
trigger: T2              # T1 to T13, T99 when the report does not state it
faults: [F15, F14, F20]  # every failure the report states, primary first
primary_fault: F15
```

Code only what the report states. The codes, their definitions and the coding rules are in [data/codebook.md](data/codebook.md).

## What is in this repository

| Path | What it is |
|---|---|
| `src/incident2chaos/` | The command line tool (Apache 2.0) |
| `src/incident2chaos/data/corpus.csv` | The coded corpus: link, title, date and labels for each of 437 reports (CC BY 4.0) |
| `src/incident2chaos/data/blind_sample.csv` | The 43-report blind agreement sample, both codings (CC BY 4.0) |
| `src/incident2chaos/data/krkn_mapping.json` | The author's 20 Krkn lines, with the Krkn commit they were checked against (CC BY 4.0) |
| `src/incident2chaos/data/pilot_check.csv` | The 34-report pilot: the proposed labels, the author's verdict and the final labels (CC BY 4.0) |
| `data/codebook.md` | Codebook version 3: 13 trigger codes, 20 fault classes, the mapping to Chaos Mesh and LitmusChaos, the coding rules (CC BY 4.0) |
| `data/site_terms.md` | The site terms of each provider, with the date they were read |
| `data/README.md` | The columns of the data files |
| `dataset/` | The files of the Zenodo dataset record, version 2.0.2, as uploaded there |
| `deploy/krew/incident2chaos.yaml` | The Krew manifest of the kubectl plugin |
| `tools/all_faults_coverage.py` | Reruns the comparison of the paper's Section 4.6: reports with a direct match for at least one recorded fault class, and for every recorded fault class |
| `tools/krkn_check.py` | Reads every Krkn scenario file the tool writes with Krkn's own configuration classes, given a Krkn checkout |
| `tools/check_links.py` | Opens every link of the corpus and lists the rows whose link does not open the report it names |
| `tools/krew/build_plugin.py` | Builds the kubectl plugin file from the release wheel; the release workflow runs it and publishes the package to PyPI |
| `tests/` | Tests that rerun the figures of the paper's Tables 1 to 3 and its agreement figures, and validate every experiment against the Chaos Mesh and LitmusChaos resource schemas |
| `benchmark_gap/` | The benchmark gap table: which of the codebook's 20 fault classes three AI SRE benchmarks inject (AIOpsLab, SREGym, ITBench), 294 benchmark rows labelled by the author; its own README says who did what |
| `examples/public-reports/` | Four experiments built from the public incident reports of Microsoft Azure, Red Hat and IBM Cloud, each run on a kind cluster, with the author's labels in his own words |
| `docs/action-author-choices.md` | The author's six answers and his decisions for the GitHub Action of release 0.3.0, in his own words |
| `teaching/incident-to-chaos-lab/` | A two-hour lab for courses in cloud computing, distributed systems and software engineering: the student handout, the instructor guide with its answer key, and the script that checks every command (CC BY 4.0) |

No report text is redistributed. The corpus holds each report's link, its title and date as the provider's index lists them, labels, and short notes that paraphrase the report. Who checked, coded and proposed which labels and notes is in [How this was made](#how-this-was-made).

## Versions the mapping was read from

- Chaos Mesh, commit e636338c (Nov 3, 2026), the API types under `api/v1alpha1`
- LitmusChaos chaos-charts, commit b2662c23 (Apr 16, 2026), 53 fault folders (the codebook as first released, in dataset version 1.0.0 and tool release 0.1.0, said 60, a count that included 7 icon folders)

- Krkn, commit 4d67540 (Dec 11, 2026), for the author's Krkn lines and the Krkn scenario files

A fault added to any of these tools after these commits may change a class from approximation to direct.

## How to cite

Cite the paper and the software. The `CITATION.cff` file gives the software citation, and GitHub shows it under "Cite this repository".

> Ramaswamy Y (2026) Which Real Cloud Failures Can Chaos Tools Inject? A Mapping Study of 437 Public Post-Incident Reports and Two Fault Catalogs. In preparation for the Journal of Cloud Computing.

The dataset on Zenodo: https://doi.org/10.5281/zenodo.23973150 (all versions; corpus, codebook, pilot and blind samples, CC BY 4.0). Version 2.0.2 (https://doi.org/10.5281/zenodo.25584691) changes documentation only: its README says who did what in one form, with the author's part first, and its LICENSE counts the rows the corpus holds; no data file changed. Version 2.0.1 (https://doi.org/10.5281/zenodo.24546515) corrects two sentences of its README on the blind sample and changes no data file. Version 2.0.0 (https://doi.org/10.5281/zenodo.24512007) withdraws the 18 AWS and 42 Cloudflare reports and carries codebook version 3, which changes the injectability of four fault classes; no trigger or fault label of a report that remains changed. Version 1.0.2 (https://doi.org/10.5281/zenodo.24287066) corrects the links of the 81 Microsoft Azure reports, which did not open the reviews in versions 1.0.0 and 1.0.1. Version 1.0.1 (https://doi.org/10.5281/zenodo.24274876) corrected the documentation of version 1.0.0 (https://doi.org/10.5281/zenodo.23973151), the version the paper cites. No label, code or figure differs between versions 1.0.0 to 1.0.2. It is mirrored on Hugging Face at https://huggingface.co/datasets/yogeshramaswamy608/incident2chaos-corpus, and the Zenodo record stays the version of record. The software on Zenodo: https://doi.org/10.5281/zenodo.23973728 (all versions; release 0.4.1 is https://doi.org/10.5281/zenodo.25585171, release 0.4.0 is https://doi.org/10.5281/zenodo.25115296, release 0.3.0 is https://doi.org/10.5281/zenodo.24983767, release 0.2.1 is https://doi.org/10.5281/zenodo.24546641, release 0.2.0 is https://doi.org/10.5281/zenodo.24512569, release 0.1.2 is https://doi.org/10.5281/zenodo.24289017, release 0.1.1 is https://doi.org/10.5281/zenodo.24276565, release 0.1.0 is https://doi.org/10.5281/zenodo.23973729).

## How this was made

**What the author, Yogesh Ramaswamy, did.**

- Chose the study's question.
- Checked the proposed labels of every pilot report against the report: 50 reports, of which he kept the labels of 40 and changed 10, and wrote the note of each. The rules added in codebook version 2 came from this check. 34 of the 50 remain in the corpus (25 kept, 9 changed); the other 16, AWS and Cloudflare reports, were withdrawn in release 0.2.0.
- Coded the blind agreement sample: 45 reports drawn at random, coded without seeing the proposed labels, of which 43 remain in the corpus. The agreement the study reports is Cohen's kappa between his coding and the proposed labels (`data/README.md` gives the figures).
- Checked the codebook's 20 mapping lines against his own reading of the Chaos Mesh and LitmusChaos catalogs and changed four, which makes codebook version 3: F3, F8 and F16 from direct to approximation and F19 from approximation to direct. Those four changes moved the study's headline figure from 240 to 199 of the 429 in-scope reports that state their primary fault.
- Checked every figure against the scripts that produce it.
- For the GitHub Action as changed in release 0.3.0, decided what the badge says and counts, when the step fails, and what the Action must never do: run an experiment, contact a cluster, read a secret or a token, send anything from the reports anywhere, or add any file to the checkout but the badge.
- For the Krkn output of release 0.4.0, wrote the 20 Krkn lines after reading Krkn's scenarios and documentation, checked each against Krkn, and revised two, F13 and F16.
- For the experiments in `examples/public-reports/`, labelled two reports outside the corpus himself, Red Hat's of Apr 21, 2026 and IBM Cloud's of Jun 2 and Jun 4, 2025, and gave the sentence of the report behind each label.
- Requested a pod clock fault for expiry tests in LitmusChaos ([issue 5734](https://github.com/litmuschaos/litmus/issues/5734)), and proposed to Krkn that each scenario template link to the public incident behind it ([issue 1168](https://github.com/krkn-chaos/krkn/issues/1168)).
- For the benchmark gap table in `benchmark_gap/`, asked in his own words the question the table answers, wrote the matching rule, changed one line of the codebook (version 4: pod-failure from F2 to F1), labelled all 294 benchmark rows himself without seeing a proposed label for any row, set the scope and the reference versions of a check against the code, read 21 rows there and changed 17 labels, which raised the published lists from 15 to 16 of the 20 classes, and wrote the reading of the results, with network saturation as the first scenario to add.

**AI use.** Under the author's direction, Claude, a large language model from Anthropic, proposed the ranked list of candidate topics from which he chose the question, drafted codebook version 1 and the first mapping, proposed the labels of every report (497 at first; 437 remain) and wrote the short notes of the reports outside the pilot, whose labels were not revised afterwards. It wrote the teaching lab, drafted the code, the tests and this documentation, and reviewed and corrected them and the data files from release to release, the withdrawal of the AWS and Cloudflare reports in release 0.2.0 included; it also questioned the two Krkn lines that the author then revised, checked the revised lines against Krkn, and suggested the two questions to LitmusChaos and Krkn and drafted their text. A model from another company, OpenAI, labelled the reports again as a check (branch `gpt-label-check`); it is a model check, not human validation. The benchmark gap table and the experiments in `examples/public-reports/` have their own statements in their folders. The models are not authors.


## License

The code is under the Apache License 2.0 (`LICENSE`). The LitmusChaos experiment templates in `src/incident2chaos/templates/litmus/` come from the LitmusChaos project under the same license (`NOTICE`). The data files and the codebook are under the Creative Commons Attribution 4.0 International license (`data/LICENSE`).
