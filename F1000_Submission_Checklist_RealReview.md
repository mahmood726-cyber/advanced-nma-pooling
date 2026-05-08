<!-- sentinel:skip-file — this document contains absolute local paths
     as descriptive content (data locations, project layouts, session
     logs, release checklists), not application configuration. Same
     legitimate-paths-as-data pattern as E156/rewrite-workbook.txt. -->
# F1000 Submission Checklist (Real-Review Aligned)

Updated: 2026-03-15
Real review source: `<user-OneDrive>/Desktop/reviewer Report.txt` (local-only)
Package: `advanced-nma-pooling` (this repo)

## Core gates derived from recurring real peer-review concerns
- [x] Full manuscript structure with non-skeleton Abstract, Methods, Results, Discussion, Software availability, and Declarations.
- [x] Explicit statement of the software gap and positioning relative to existing open tools.
- [x] Implemented package scope is distinguished from the narrower set of workflows quantitatively evidenced in the manuscript.
- [x] Public repository URL is present in the manuscript: `https://github.com/mahmood726-cyber/advanced-nma-pooling`
- [x] Public release URL is present in the manuscript: `https://github.com/mahmood726-cyber/advanced-nma-pooling/tree/v0.1.1`
- [x] Public GitHub submission snapshot is identified in the manuscript: `https://github.com/mahmood726-cyber/advanced-nma-pooling/tree/f1000-submission-2026-03-15-r3`
- [x] README, CHANGELOG, LICENSE, release manifest, and release checksums are present in the repository.
- [x] Reproducibility, testing, and validation evidence sections are present.
- [x] Example generated result files named explicitly in the manuscript:
  - `artifacts/publication-suite.json`
  - `artifacts/publication-summary.md`
  - `artifacts/paper1-bundle/manifest.json`
  - `artifacts/paper1-bundle/paper1-executive-summary.md`
- [x] Exact manuscript-result artifacts are prepared for publication in the GitHub submission snapshot.
- [x] Publication-suite artifacts now require and record a git commit for manuscript-facing runs.
- [x] Reviewer-facing support artifacts are aligned to the current manuscript evidence:
  - `f1000_artifacts/validation_summary.md`
  - `f1000_artifacts/tutorial_walkthrough.md`
  - `f1000_artifacts/flowchart_blueprint.md`
  - `f1000_artifacts/Figure_1_reproducibility_workflow.svg`
  - `f1000_artifacts/figure_captions.md`
- [x] Copied release provenance files are included in the submission snapshot:
  - `f1000_artifacts/release-manifest-v0.1.1.json`
  - `f1000_artifacts/SHA256SUMS-v0.1.1.txt`
- [x] Comparator framing is moderated; claims do not assert blanket superiority over existing software.
- [x] Title, abstract, and discussion frame the article as a reproducibility-oriented software-tool paper rather than a comprehensive methods-validation paper.
- [x] Engineering verification evidence is explicitly distinguished from methodological validation and cross-software concordance.
- [x] Limitations section explicitly states current manuscript boundaries, including ML-NMR evidence gap, benchmark evidence gap, and pending artifact archiving.
- [x] Discussion no longer suggests that the only remaining work is publication packaging; it separates the mandatory archival step from future methodological extensions.
- [x] Reviewer-facing walkthrough paths are present for publication-suite and paper-bundle workflows.
- [x] Methods now define key publication-suite endpoints and locked scenario settings.
- [ ] Public DOI-backed archive for source release is still pending.
- [ ] DOI-backed archive for the exact manuscript-result artifacts is still pending.
- [x] Final figure assets and captions are aligned to the current manuscript package.
- [x] DOCX outputs regenerated from the revised markdown files.
- [x] Final grammar and broken-link pass completed on the current GitHub submission snapshot.

## Real-review themes explicitly addressed
- [x] Avoided a skeleton manuscript structure.
- [x] Added clearer reproducibility and validation evidence.
- [x] Added more explicit artifact paths so reported numbers are traceable.
- [x] Moderated conclusions to match demonstrated findings.
- [x] Clarified that reviewer-facing synthetic validation workflows are not the same as applied case-study demonstrations.
- [x] Improved comparison framing against existing non-programming evidence-synthesis tools.
- [x] Preserved explicit limitations rather than hiding them.

## Remaining actions before external submission
1. Create the Zenodo archive for the public submission snapshot and replace the DOI placeholder.
2. Ensure the Zenodo record covers both the source snapshot and the exact manuscript-result artifacts already exposed on GitHub.
3. Replace the DOI placeholder and perform a final submission-format check after Zenodo assigns the archive record.
