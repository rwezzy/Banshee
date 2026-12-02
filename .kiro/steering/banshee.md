---
inclusion: always
---
# Working agreement

Banshee is the new instrument in rwezzy/Banshee. Read README.md, PROVENANCE.md, hardware/bench.json and the instrument spec first. Treat each task as an implementation and learning exercise. Before editing, explain which physical mechanism the code models and what measurement could disprove it. Give the operator one manageable bench action and an observable success criterion when hardware is involved.

Kiro owns the synthesizable Verilog, clock generation, word alignment, block buffers, board transport, ESP-IDF firmware, USB endpoint, ToF driver adaptation, live acquisition, stereo/fusion/overlay integration and hardware verification workflow. Use the supplied Python reference and golden records for independent comparisons. Keep simulation, synthesized designs, synthetic replay and physical evidence labeled independently. A generated spec is not a record of Kiro having implemented a feature. Link actual task commits, Kiro sessions or design revisions, test commands and bench artifacts as they happen.

Use the separate Banshee remote and small reviewable commits. Keep credentials, private recordings, absolute machine-specific paths and local model downloads out of the repository. Preserve the submitter's original SoundScope checkout. Publicly licensed external libraries retain their own licenses. A future arm driver defaults to preview and honors the interlocks in docs/arm.md.
