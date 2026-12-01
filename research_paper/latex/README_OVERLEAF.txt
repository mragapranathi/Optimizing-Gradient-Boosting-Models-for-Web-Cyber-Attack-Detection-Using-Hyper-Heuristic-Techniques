Overleaf & Local LaTeX Compilation Guide
=========================================

Files in this Overleaf-compatible package:
1. main.tex        - Complete IEEEtran two-column conference manuscript
2. references.bib  - Verified BibTeX bibliography (17 peer-reviewed entries with DOIs)
3. ../figures/     - Vector PDF and 300-DPI PNG figures (fig1_system_architecture.pdf .. fig7_feature_importance.pdf)

How to compile on Overleaf:
1. Upload the contents of `research_paper/overleaf_ieee_paper.zip` (which places `main.tex`, `references.bib`, and `figures/*.pdf` together in the root Overleaf project directory).
2. In Overleaf Menu -> Compiler, select `pdfLaTeX`.
3. Click "Recompile". Overleaf automatically runs `pdflatex` + `bibtex` + `pdflatex` using the built-in `IEEEtran` document class and bibliography style.
4. Before submission, replace the placeholder author names, department, institution, city/country, and email addresses in `\author{...}` inside `main.tex`.
