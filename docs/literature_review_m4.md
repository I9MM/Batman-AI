# Member 4 Literature Review: Effective Features of Algorithm Visualizations

**Student:** Member 4, Mariam Mohamed Kamal Younis  (GUI & Visualisation Lead)  
**Assigned Topic:** Interactive algorithm visualisation and user-interface design  
**Paper Reviewed:**  
P. Saraiya, C. A. Shaffer, D. S. McCrickard and C. North, "Effective Features of Algorithm Visualizations," in *Proceedings of the 35th SIGCSE Technical Symposium on Computer Science Education (SIGCSE '04)*, Norfolk, VA, USA, Mar. 2004.

---

### 1. Problem Addressed
Many algorithm visualisations (AVs) exist, but little is known about which of their features actually help a user understand the algorithm. The authors note that only about half of the experimental studies on AVs show a significant effect, and that a lack of improvement is often explained by the AV not actively engaging the user. They set out to identify which features of an AV have a measurable effect on learning.

### 2. Methodology & Key Findings
1. **Candidate features (Section 2):** a three-instructor expert panel reviewed five heapsort AVs from the Internet and proposed a list of key features: ease of use, appropriate feedback, clearly defined state changes, window management, multiple views, user control of pacing, canned examples and user data input, and a pseudocode view. They note that these features are about *how the AV is used* rather than how it looks.
2. **Experiment 1 (Section 3):** the authors built their own heapsort AV in which features could be switched on or off (own data input, a given example, pseudocode display, a "back" button, and a question guide), and compared five versions with 66 students (64 analysed) using a 19-question post-test. There was no significant difference in total score. On procedural questions the *simplest* version (a given example, "next" button only) significantly outperformed the versions with more features (p = .002 over all five versions).
3. **Experiment 2 (Section 4):** four versions with 44 students (11 per version) tested two factors: control over the pace, and a good example data set. Total scores differed significantly (p = .0002). Versions 1–3, where the user steps through the algorithm, all significantly outperformed Version 4, which animated at a fixed rate the user could only change or halt. The version with a given example and a back button beat the one where students had to enter their own data on procedural questions (p = .008). Users of the version with pseudocode and a guide spent almost twice as long with the AV without performing better.
4. **Conclusions (Section 5):** (a) letting the user step through the algorithm significantly improves pedagogical value compared with only controlling the animation rate; (b) giving a good example data set that covers the important cases significantly improves learning; (c) pseudocode display, a back/history mechanism, user-entered data and a question guide did not give a significant benefit on procedural understanding. An AV with a minimum of distracting features, focused on the logical steps of the algorithm, worked best.

### 3. Relevance to Our Project
The paper gives evidence for the design of our interface in `src/gui/`:
- **Step-by-step control.** Our player has **Pause**, **Step** and **Reset** buttons (`_toggle_pause`, `_step_once`, `_reset_animation`), so the user can advance the knight one move at a time. This is the single feature the paper found most important. Our speed slider (`_on_speed_change`) adds rate control on top, which the paper found weaker on its own than stepping, so stepping should be the default way we demonstrate the tour during the discussion.
- **Focus on the logical steps.** `BoardCanvas` draws only the board, the move numbers and the path as it grows, without extra panels on the board itself, in line with the paper's finding that a minimal AV focused on the algorithm's steps gave the best procedural understanding.
- **Good examples.** The paper found that a well-chosen example matters more than free data entry. Our input `validator.py` rejects board/start combinations with no tour (for example n = 2–4, or a start square of the wrong colour on 5×5), so every run the user starts is a meaningful case. We should also prepare a few recommended examples (e.g. 5×5 from a corner, 8×8, a large board for Warnsdorff) for the demo.
- **Comparing algorithms.** The paper studies one algorithm only. Our **Compare All** tab (`compare_panel.py`) and **Convergence Plot** tab (`convergence_plot.py`) go further by showing Backtracking, GA and MA side by side and the GA/MA fitness per generation. Following the paper's advice, these are kept in separate tabs so they do not distract from the board view.

### 4. Citation (IEEE Style)
[1] P. Saraiya, C. A. Shaffer, D. S. McCrickard and C. North, "Effective features of algorithm visualizations," in *Proc. 35th SIGCSE Technical Symposium on Computer Science Education (SIGCSE '04)*, Norfolk, VA, USA, 2004, doi: 10.1145/971300.971432.
