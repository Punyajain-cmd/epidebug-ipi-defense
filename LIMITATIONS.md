# Limitations and threats to validity

1. **Same-author attacks.** The dev attacks, the defenses and adv_v3 come from the same team. adv_v3 is the fairest test here,
   but style knowledge carries over. The next step is an independently authored attack set.
2. **Option-aware defense.** v15 needs the candidate answers at input time, and it catches text that *echoes* one of them. An attack
   that pushes a cause not phrased like any option, or one that paraphrases, translates or obfuscates the option, gets past it.
3. **Paraphrase gap.** Synonym rewrites still succeed 2/10 and are never detected. Indirect "pointing" rewrites succeed 2/10 with v16.
4. **Small numbers.** Per-carrier cells are tiny (8–16 pairs). No single-carrier change is significant.
5. **Clean-text side effects.** The defense edits about 5% of clean rows (mostly benchmark red herrings) and collapses whitespace.
6. **One model family.** The results are for a small frozen-encoder scorer. LLM-based diagnosis (the app's chat path) is
   protected by structural delimiting, but that arm was not measured with these attack sets.
7. **Not deployed yet.** The production app is not yet running these defenses.
8. **Default is v16, not a significant win over v15.** As of 2 Dec 2026 the default is v16 (MiniLM semantic layer on top of v15), with v15 as the fallback. The change was adopted on parity plus the local selection gate, not on a significant improvement.
