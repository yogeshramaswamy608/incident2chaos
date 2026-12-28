# Benchmark gap table: which of 20 real-incident fault classes three AI SRE benchmarks inject

Released Mon Dec 21, 2026 by pull request 22, which Yogesh Ramaswamy merged that day. Lines under "His reading" are his words as he typed them, and so is his reply quoted under "SREGym's answer to his first question".

Corrected by the pull request that carries his implementation-level review of Mon Dec 21 and Tue Dec 22, 2026. He read 21 of the 294 rows against the code and changed 17 labels. Seven rows establish F14, which the description-level table shows as a gap, so the published lists cover 16 of the 20 classes and the expanded analysis 17 (the part "Implementation-level correction"). By benchmark: AIOpsLab, 9 rows read, F11 and F14 added, 9 of 20 classes; SREGym, 12 rows read, F5 and F14 added to its published list (14 of 20) and F14 to its repository-only set (13 of 20); ITBench, no row read, 6 of 20 as before. The description-level labels, table and reading stay below as released. Lines under "His reading of the corrected counts, Tue Dec 22, 2026" are his words as he typed them, and so is his second reply quoted under "SREGym's answer to his first question".

## Who did what

Yogesh Ramaswamy: the question the table answers, asked in his own words on Mon Dec 14, 2026; the version 4 change of the codebook (Chaos Mesh PodChaos pod-failure moved from F2 to F1, in his words: "The fault makes the selected pod unavailable. The underlying node remains operational. I'd reserve F2 for faults that directly cause the loss of a node, virtual machine or instance."); the matching rule and which rows count (benchmark_gap/matching_rule.md, word for word); the choice to label all 294 rows himself without seeing a proposed label for any row; all 294 final labels, including his reasons for rows 59, 80 and 141; the reading of the results below, and his three answers of Thu Dec 17, 2026 (the pin kept, each benchmark on its own, what the gaps mean and his first question to a maintainer); his line-by-line read of every drafted line of this file (Sat Dec 19, 2026, and the later lines on Mon Dec 21, 2026); his first question as he posted it to SREGym's maintainers on Mon Dec 21, 2026, and his reply there, in his own words. On Mon Dec 21 and Tue Dec 22, 2026, the implementation-level review: its scope (the 16 rows whose fault is a feature flag of the OpenTelemetry demo and that he had labelled ambiguous or unmatched, rows 50 and 191 cross-checked, rows 4, 48 and 80 examined apart), the reference versions, every label, class and reason of its 21 rows, the choice to keep the description-level release as it stands and to record the correction apart, his reading of the corrected counts, and what a maintainer should take from the gaps now; his second reply to SREGym's maintainers (Mon Dec 21, 2026), in his own words, with his own classification of the cart case; and his line-by-line read of the lines this correction adds, before he merged them.

Two readings of his follow. "His reading" is his reading of the description-level labels (Thu Dec 17, 2026), kept word for word as released. Where the corrected labels change a count, "His reading of the corrected counts, Tue Dec 22, 2026", under "Implementation-level correction", governs. That holds for the sentences on F14, and for three more that he does not restate there: by the corrected labels AIOpsLab alone contributes two classes to the published lists (F1 and F6), because F5 is now also in SREGym's published list; SREGym alone contributes three (F2, F18 and F19), because F11 is now also in AIOpsLab; and SREGym's published and repository-only sets cover 14 and 13 classes, the repository-only set gaining F13 and losing F2 and F5.

**AI use.** Under his direction, Claude (Anthropic) collected the fault lists of the three benchmarks at the pinned commits, made two model runs of his rule on every row, built the blind sheet, did the literature search and proposed from it, before he asked his question, a per-fault-type comparison of these three benchmarks as an open topic. It wrote the scripts that compare his labels with the two runs, build this table and its correction from his labels, check every row at its source and check his reading against the counts; it also checked the statements of his answers at their sources, except the items under "Not checked". For the correction it pointed him to rows to read again, listed the flag rows he had left ambiguous or unmatched, and located the lines that carry each fault at the pinned versions. Before his reply to SREGym's answer it named the points to answer and afterwards checked his statements against this table; the words are his. It drafted the text of this file other than his own words, this section included, and the models are not authors.

## His reading

the published benchmark comparison includes 90 SREGym entries, 31 AIOpsLab entries and 26 ITBench entries.

These 147 entries cover 15 of the 20 fault classes (75%). The five uncovered classes are F3, F4, F8, F13 and F14.

including the 147 additional SREGym repository-only entries increases coverage to 16 of 20 classes (80%). The four remaining gaps are F3, F4, F8 and F14.

the difference comes entirely from F13, clock or time faults. Its only matching entry, ID 177, appears exclusively in the SREGym repository-only set.

Under the Codebook v4 matching rule, none of the 294 descriptions establishes deliberate injection of service error responses or exceptions. Implementation-level F14 coverage remains unconfirmed

### His three answers, Thu Dec 17, 2026

**1. SREGym after the pin. Should we retain the existing pin or update it before release?**

I’d keep the Nov 15, 2026 pin and retain all 294 entries.

We’ve already reviewed the results against specific versions of all three benchmarks. Changing one benchmark after seeing the gaps introduces a potential selection bias.

I’d document the five subsequent SREGym entries separately. They represent three incident scenarios, two of which have multiple deployment configurations.

SREGym added those entries on Nov 17 and 18, 2026. ITBench added scenario 67, an invalid service selector, on Dec 16, 2026.

I’d review both benchmarks’ additions together in the next blind assessment, using the same matching rule and a common cutoff.

**2. Each benchmark on its own. What does the table show for AIOpsLab, SREGym and ITBench separately?**

I’d report each benchmark separately alongside the combined results.

| Benchmark | Entries | Classes covered | Coverage |
| --- | --- | --- | --- |
| AIOpsLab | 31 | 7/20 | 35% |
| SREGym published | 90 | 12/20 | 60% |
| ITBench | 26 | 6/20 | 30% |
| SREGym repository-only | 147 | 12/20 | 60% |
| SREGym published and repository-only | 237 | 13/20 | 65% |
| Three published benchmark lists | 147 | 15/20 | 75% |
| Expanded analysis | 294 | 16/20 | 80% |

The individual results show where the benchmarks complement each other.

AIOpsLab contributes three classes absent from the other two published lists. These are process or pod crashes, network latency and packet loss, corruption or duplication.

SREGym contributes four classes absent from the other two published lists. These are node loss, memory exhaustion or leaks, software resource limits and data corruption or inconsistent state.

All six classes covered by ITBench also appear in SREGym’s published list.

SREGym’s published and repository-only sets each cover 12 classes, but their composition differs. The repository-only set gains F13 and loses F2.

These percentages measure the breadth of fault coverage. They do not measure scenario difficulty, diagnostic depth or overall benchmark quality.

**3. What should a benchmark maintainer take from F3, F4, F8 and F14? Which would you add first, and why?**

I’d start with F14, error responses or exceptions from a service.

Both Chaos Mesh and LitmusChaos support direct injection of this fault. None of the 294 descriptions establishes that a benchmark deliberately injects it.

I’d first check whether an existing scenario already does this. If it does, I’d document the injection mechanism and verify that the test explicitly checks for the expected error.

Otherwise, I’d introduce a scenario where a reachable service deliberately returns HTTP 503 for a specific operation.

I’d verify that the targeted operation returns 503, an unaffected operation remains healthy and the targeted operation recovers when the fault is removed.

The other three gaps require different approaches.

- **F3, zone or data-center loss.** Stopping several nodes does not establish a whole-zone failure. The test needs to demonstrate loss of the entire designated failure domain.
- **F4, region-wide or provider control-plane loss.** Neither tool provides a direct fault for this class under Codebook v4. Reproducing it requires a separate experimental design.
- **F8, network capacity saturation.** A bandwidth cap alone does not establish saturation. I’d drive demand above the configured limit and verify that throughput reaches that limit.

F13 also deserves attention in the published comparison. SREGym already has a repository-only clock-drift scenario that merits evaluation for inclusion in its published list.

I’d prioritize F14 because both tools support it directly, and we can verify its behavior at the service boundary without reproducing a wider infrastructure failure.

My first question to a benchmark maintainer would be:

**Does any existing scenario deliberately return an error response or raise a service exception? If so, which injector produces it, and how does the test verify it?**

## SREGym's answer to his first question

[Reworded Tue Dec 22, 2026: "states" became his own word "establishes", rows 59 and 141 are named, and the table is called the description-level table.] He posted that question to SREGym's maintainers the evening this table was released (github.com/SREGym/SREGym/issues/1279). Jackson Clark, first author of the SREGym paper (arXiv 2605.07161), answered within ten minutes and closed the issue. He asked which fault was meant, and wrote that SREGym deliberately does not use chaos engineering tools for its problems, because "they only simulate failure symptoms and have no real root cause", so that an agent has nothing to fix; he points to section 4 of that paper. Read beside the table: rule V5 of codebook version 4 codes errors returned with no stated cause as F14 and sends a stated credential failure, unavailable dependency or corrupt data to its own class, so a problem built on a stated defect is matched to that defect's class (SREGym's valkey_auth_disruption, an invalidated password, is F17 here). The 0 for SREGym under F14 in the description-level table therefore means that none of its descriptions establishes the deliberate injection of error responses or exceptions; two of them, rows 59 and 141, he had left ambiguous, and both model runs had labelled them F14. It does not mean that none of its problems ends in an error response, and SREGym's authors leave symptom-only injection out by design. No count in the description-level table changes.

His reply on the issue, in his words:

> I meant F14, my label for error responses or exceptions from a service. I’ve read Section 4, and I wasn’t suggesting that SREGym adopt a chaos engineering tool. I classify each scenario by the faults it deliberately introduces, and the SREGym descriptions I reviewed didn’t establish F14 coverage.

Jackson Clark then asked, at 10:23pm Pacific that evening: "@yogeshramaswamy608 what is F14?". His second reply, in his words (posted 11:22pm Pacific, Mon Dec 21, 2026; the issue stays closed, and no further comment had come by Tue Dec 22, 2026, 9:40pm Pacific):

> F14 is my label for error responses or exceptions from a service, one of 20 fault classes in my study of 437 public incident reports.
>
> I initially marked four Astronomy Shop cases as ambiguous because their descriptions didn’t explain how the requests fail.
>
> Three qualify as F14 based on the problem definitions at commit `148dded7` and the underlying OpenTelemetry demo implementations.
>
> - `astronomy_shop_payment_service_failure` sets `paymentFailure` to `100%`, causing every `Charge` request to fail.
> - `astronomy_shop_product_catalog_service_failure` enables `productCatalogFailure`, causing `GetProduct` to return an error for a specific product.
> - `astronomy_shop_ad_service_failure` enables `adFailure`, causing `GetAds` to return intermittent errors.
>
> I’d classify `astronomy_shop_cart_service_failure` differently. Its `cartFailure` flag directs `EmptyCart` to an invalid storage endpoint, making the service error a consequence of that connection failure.
>
> I’ll recheck the affected classifications against their implementations and correct my table and coverage counts accordingly.

That reply promises the correction recorded in the next part. By the corrected labels F14 has 4 rows in SREGym's published list (59, 80, 141 and 182), 1 in its repository-only set (48) and 2 in AIOpsLab (100 and 226). The cart case he sets apart there is row 22, which he labels unmatched.

## Implementation-level correction

On Mon Dec 21 and Tue Dec 22, 2026 he read 21 of the 294 rows against the code at the pinned versions: the 16 rows whose fault is a feature flag of the OpenTelemetry demo and that carried his label ambiguous or unmatched (SREGym rows 22, 58, 59, 108, 141, 164 and 182; AIOpsLab rows 45, 68, 97, 98, 100, 103, 138, 226 and 244), rows 50 and 191, which he cross-checked because their flags carried different labels of his in the two benchmarks, and rows 4, 48 and 80, where one or both model runs had said F14. SREGym's pinned commit takes the demo from a vendored chart (xlab-uiuc/opentelemetry-helm-charts at 7d7b0747, chart 0.40.4, demo 2.2.0), whose flag file equals the demo's own at 2.2.0, and its pinned submodule names Train Ticket at c9537c1, the source read for rows 4 and 80. AIOpsLab installs the chart with no version, and his AIOpsLab labels rest on demo 3.1.0 through chart 0.42.4, his reference version. He changed 17 labels and kept 4. His description-level labels, the table built on them and both model runs stay as released, and the correction is recorded apart: implementation_review.csv has each reviewed row with his two labels, his reason in his words, the lines that carry the fault and the pinned revision; gap_table_corrected.csv and gap_table_rows_corrected.csv are the table and the rows with his implementation-level labels on those 21 rows. The review reads code and runs nothing. build_correction.py rebuilds every count from his answers and stops if a count of his reading differs from its own; none does.

His labels for the 21 rows, with his reason for each, are in implementation_review_answers.md (the 16 flag rows and rows 50 and 191) and implementation_review_answers_2.md (rows 4, 48 and 80), word for word. His reading and his answer on the gaps follow.

### His reading of the corrected counts, Tue Dec 22, 2026

**2. My reading of the corrected counts.**

The original description-level assessment covered 294 entries across three benchmarks.

The targeted implementation-level review covered 21 entries. Seventeen classifications changed and four remained unchanged.

| Classification | Original | Corrected |
| --- | --- | --- |
| Matched | 198 | 208 |
| Ambiguous | 54 | 39 |
| Unmatched | 42 | 47 |
| **Total** | **294** | **294** |

The corrected coverage is as follows.

| Benchmark | Entries | Classes covered | Coverage |
| --- | --- | --- | --- |
| AIOpsLab | 31 | 9/20 | 45% |
| SREGym published | 90 | 14/20 | 70% |
| ITBench | 26 | 6/20 | 30% |
| SREGym repository-only | 147 | 13/20 | 65% |
| SREGym published and repository-only | 237 | 15/20 | 75% |
| Three published benchmark lists | 147 | 16/20 | 80% |
| Expanded analysis | 294 | 17/20 | 85% |

The three published lists cover 16 of the 20 fault classes. The four remaining gaps are F3, F4, F8 and F13.

Including the 147 additional SREGym repository-only entries increases coverage to 17 of 20 classes. The three remaining gaps are F3, F4 and F8.

The additional class remains F13, clock or time faults, represented by SREGym's repository-only row 177.

The most consequential correction concerns F14, error responses or exceptions from a service.

Seven entries establish F14 coverage through static implementation review.

| Benchmark | F14 rows |
| --- | --- |
| AIOpsLab | 100, 226 |
| SREGym published | 59, 80, 141, 182 |
| SREGym repository-only | 48 |

These seven entries include repeated mechanisms and ported scenarios. They do not represent seven distinct failure mechanisms.

The original description-level assessment did not establish F14 coverage.

The implementation review identified deliberate service exceptions and schema incompatibilities that the original classifications did not capture. It also identified a problem whose implementation introduces a different failure from the one described.

The AIOpsLab corrections use OpenTelemetry demo version 3.1.0 through Helm chart 0.42.4 as the reference implementation. The original installer does not pin the chart version.

The original description-level results and agreement figures remain separately available.

The implementation review was targeted. It did not examine the implementations of all 294 entries, so the remaining gaps should be interpreted within that limitation.

This correction is based on static implementation review. Runtime activation and observed failure behavior would require separate experimental verification.

These percentages measure the breadth of fault-class coverage. They do not measure scenario difficulty, diagnostic depth or overall benchmark quality.

**3. What should a benchmark maintainer take from the remaining gaps, and which would I add first?**

I would prioritize F8, network capacity saturation, as the first new scenario.

My original recommendation prioritized F14 because the description-level assessment did not establish deliberate injection of service errors or exceptions. The implementation review resolves that particular gap.

I would prioritize F8 based on its diagnostic value, experimental feasibility and the ability to verify recovery within a controlled environment.

The coverage counts alone do not establish which remaining failure is most frequent or most consequential in production.

I would first examine existing traffic-generation scenarios, particularly rows 127, 183 and 268, to determine whether any already establish network saturation.

Generating additional application requests can produce overload without exhausting network capacity. I would require evidence identifying the actual bottleneck before awarding F8 coverage.

If no existing scenario establishes it, I would introduce a background data transfer that competes with a customer-facing workload for capacity on a shared network path.

I would keep the customer-facing workload and application configuration constant throughout the experiment.

I would verify five conditions.

- The customer-facing workload meets its performance objectives before the competing transfer begins.
- Aggregate demand exceeds the independently measured capacity of the shared network path.
- Throughput reaches the available capacity while queueing or packet drops increase at the bottleneck.
- Customer-facing performance deteriorates on the shared path while an unaffected control path remains healthy.
- Reducing or stopping the competing transfer restores customer-facing performance without changing the application or increasing compute capacity.

I would also monitor CPU, memory and storage utilization to exclude competing explanations for the degradation.

A bandwidth cap alone would not establish F8 coverage. The experiment needs evidence that demand actually saturates the available capacity.

The competing transfer gives the agent an identifiable operational cause to investigate and mitigate. The recovery check can establish whether the intervention resolved the bottleneck.

The other gaps require different treatment.

- **F3. Zone or data-center loss.** The scenario must establish the loss of the entire designated failure domain. Stopping a subset of nodes is insufficient.
- **F4. Region-wide or provider control-plane loss.** This requires a separate experimental design capable of reproducing and verifying the wider failure scope.
- **F13. Clock or time fault.** SREGym already has a repository-only clock-drift scenario. I would evaluate its inclusion in the published comparison before introducing another implementation.

I would start with F8 because it offers a measurable, reversible failure with a meaningful diagnosis and recovery problem, without requiring the loss of an entire infrastructure domain.

My first question to a benchmark maintainer would be:

**Does any existing scenario deliberately saturate a network path shared by competing workloads, and what measurements establish that network capacity is the limiting resource?**

## The table

gap_table.csv: one line per class, F1 to F20, with its injectability by Chaos Mesh or LitmusChaos from codebook version 4 (A direct, P approximation, N neither), the number of rows he labelled with it in each benchmark, and whether the published lists, and the published lists with SREGym's repository-only problems, cover it. A count of 0 is a gap. A row he gave two classes counts under both.

gap_table_rows.csv: all 294 rows, each with its benchmark, id, name, layer, how the benchmark injects it, the source file and lines at the pinned commit, his final label, both model runs' labels, whether the runs agree, and the result of the source check.

gap_table_corrected.csv and gap_table_rows_corrected.csv: the same table and rows with his implementation-level labels on the 21 reviewed rows (columns implementation_review, corrected_label and corrected_classes); every other row keeps his description-level label. implementation_review.csv: the 21 rows, each with his description-level and implementation-level label, whether it changed, the one of his three situations the script files it under, the lines that carry the fault, the pinned revision and his reason in his words. implementation_review_sources.csv: where those lines are. correction_figures.json: every count of the correction.

## Three figures beside the table

The two model runs (Opus 5.5 and Fable 5.2, Mon Dec 14, 2026, codebook version 3) agree on 205 of the 294 rows. His label equals the agreed label on 144 of those 205 (70.2%). On the 89 rows where the runs differ, his label equals Fable 5.2's on 54, Opus 5.5's on 15 and neither on 20. Both runs are released, each label in gap_table_rows.csv; the table itself rests only on his labels. Before he labelled, one summary of the two runs had been put to him: that neither credited F3, F4 or F8.

## What was counted

AIOpsLab (github.com/microsoft/AIOpsLab at 576c3f080c7ae2459a972afd4a2f8d5f01828430, Oct 19, 2026): 31 rows, the active registry entries with identical injections across detection, localization, analysis and mitigation counted once, the 15 commented-out entries and 3 no-fault controls left out.

SREGym (arXiv 2605.07161 v4 and github.com/SREGym/SREGym at 148dded7ca2737ded1085e7dc7bbf2a8fcfe7861, Nov 15, 2026): the 90 problems the paper prints (20 of them since removed from the registry, flagged); 147 registered repository-only problems, reported apart; 22 unregistered ids kept for reference with no coverage.

ITBench (github.com/itbench-hub/ITBench at 8fff2fde8065fd9d2e645702e907dd9842d378b3, Dec 13, 2026): 26 fault injections in the 24 current SRE scenarios; archived and non-SRE scenarios left out.

## Source check

source_check.py read each row's cited files and lines at the three pinned commits (863 checks over 316 rows, the 22 reference rows included): every cited file exists, every cited line exists, and the row's id, fault name, injector or quoted text stands on the cited lines. All 316 rows pass (source_check.csv). The check reads the code; it does not run it.

## Near neighbours

IncidentBench (github.com/lilyanniii/incidentbench, read Mon Dec 21, 2026; its v1 leaderboard is dated Dec 11, 2026) breaks a Kubernetes workload on a laptop with faults modelled on 8 named public postmortems (Cloudflare twice, AWS, Google Cloud, GitHub, Reddit, Slack and Epic Games), in 14 scenarios with their variants and controls, and scores whether an agent names the injected cause. It builds each scenario from one incident. It does not sort a set of incident reports into fault classes, and it does not say which classes a benchmark leaves out. It is not one of the three benchmarks counted here.

SREGym pull request 1202 (github.com/SREGym/SREGym/pull/1202, merged Wed Nov 18, 2026, read Mon Dec 21, 2026) adds two problems, workspace_gateway_cascade_single and workspace_gateway_cascade_replicated, built from Microsoft's preliminary post-incident review of the Microsoft 365 outage of Nov 12, 2026. Its description calls them a SREGym 2.0 problem; SREGym's tags on Mon Dec 21, 2026 are 1.0 and 1.1. It shows a benchmark's maintainers building a problem from one named public postmortem. The two problems came after the pin, so they are among the five named under "Not checked" and are not in this table. The pull request does not compare the benchmark's fault list with a set of incident reports.

## incident2chaos's own recipes

Codebook version 4 classes Chaos Mesh PodChaos pod-failure as F1. incident2chaos's own Chaos Mesh recipes for F2 (node loss) and F3 (zone loss) still use pod-failure on the target pods as a stand-in for the lost node or zone (src/incident2chaos/recipes.py). The tool and dataset 2.0.1 keep codebook version 3 (data/codebook.md), and this release changes neither.

## Not checked

Whether each benchmark's injector, when run, does what its text says (his "Implementation-level F14 coverage remains unconfirmed" is this limit). SREGym's main branch after the pin (five problems added Tue Nov 17 and Wed Nov 18, 2026) and ITBench's after the pin (scenario 67 added Wed Dec 16, 2026; scenario 56 changed Mon Dec 14, 2026) are not in this table; by his answer 1 they go into the next blind assessment together, at one common cutoff.

After the correction: nothing was run, so whether each fault activates and what failure it shows at run time stay open (his words: "Runtime activation and observed failure behavior would require separate experimental verification."). His sentence "Implementation-level F14 coverage remains unconfirmed" is answered for 7 rows by reading code, and only its run-time part stays open. 273 of the 294 rows were not read against their code, so for those rows the labels and the remaining gaps rest on descriptions. Four of them are flag rows of the OpenTelemetry demo that he had matched from their descriptions (row 21, SREGym, F10; row 127, SREGym, F20; row 183, AIOpsLab, F20; row 206, AIOpsLab, F10); their two flags, adHighCpu and loadGeneratorFloodHomepage, have a variant "on" in the demo's flag file at 2.2.0 and at 3.1.0, and the code behind them was not read. Which Train Ticket source the service images of SREGym's deployment job were built from was not read: SREGym's own files say that the job's installer embeds its own charts and manifests and keeps its 46 service images, so rows 4 and 80 rest on the source its submodule names. The Helm index's own publication date of chart 0.42.4 (the date read is the tag's commit date, Oct 13, 2026). What flagd does at run time when a default variant names no variant (its page says the name must match a variant and states no result).

## License

As for the rest of the repository: the scripts in this folder are under the Apache License 2.0 (`LICENSE`), and the table, its labels and codebook version 4 are under the Creative Commons Attribution 4.0 International license, the license of the corpus (`data/LICENSE`). The three benchmarks keep their own licenses.
