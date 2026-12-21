# Put the glass dragon benchmark in both paper editions

Use the archived §59 measurements for the table. Compare the two- and
15-interface fields with the same 64-interface reference, using the orientation
specified by `audit/compare_referee.py` and a common display scale. Check the
saved fields against the archived metrics before using them in the figure.

Inspect the archived beauty images for framing, legibility and provenance.
The earlier images mix renderers, display settings and transport models, so
render fresh two- and 15-interface views of the benchmark mesh with one
camera, lighting, exposure and crop. Treat the perspective views as scene
illustrations. Use the measured receiver fields for quantitative comparisons.
Keep the beauty settings fixed between runs and record the settings and
source files in EVIDENCE.

Add the table, figure and cross-reference to the shared manuscript. Preserve
the scope of §59 as a test of geometric transport. Integrate the generator into
`tools/make_all_figures.py`, supply the archived inputs it needs, rebuild both
PDFs and check the figure, caption, references, parity and layout.
