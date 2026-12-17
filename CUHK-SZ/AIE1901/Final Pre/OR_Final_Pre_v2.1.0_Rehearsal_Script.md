# Course Schedule Optimizer v2.1.0
## AIE1901 Final Presentation — Expanded English Rehearsal Script

**One case runs through the whole presentation.** A student has chosen six courses worth 15 credits. They want fewer 8:30 a.m. classes and fewer Friday classes. Which sections should they take?

The **spoken script** is the starting point for timed rehearsals. The **expanded rehearsal notes** explain the reasoning and give you material for the five-minute Q&A. Bracketed cues describe what to show or do on screen.

| Speaker | Live target | On screen |
| --- | ---: | --- |
| 1. The scheduling problem | 2:00 | The student's dilemma, one course example, system overview |
| 2. The mathematical model | 3:00 | Seven formula panels, with three equations and the 95-point example explained aloud |
| 3. The search algorithm | 3:00 | Search tree, backtracking, upper bound |
| 4. LLM assistance and validation | 2:45 | One evidenced LLM example, a rejected timetable, test evidence |
| 5. Live demo and results | 3:45 | Three tied plans, the 45-to-15 comparison, the hard-ban test |

The speaking targets total **14:30**, leaving **30 seconds** within the 15-minute presentation for handoffs and the website switch. The official **five-minute Q&A** follows separately. On the title slide, list the project name, all group members, and the group leader.

---

## Speaker 1 — The 8:30 Problem

### Spoken script

*[Show the title, then the six-course case.]*

Imagine you've already picked your six courses for next semester. You're at 15 credits, and you have one simple request. “Please give me as few 8:30 classes as possible.”

Then you open the section list.

One tutorial clashes with another course. The next one works, but now you're on campus on Friday. You finally find a timetable that fits. Before you close the tab, there's one question left. **How many early mornings did you just agree to?**

*[Pause. Show MAT1001 with a lecture and a tutorial.]*

That's the problem our Course Schedule Optimizer tackles. Take MAT1001. You need one lecture section and one tutorial section. Each choice has to fit with the rest of your timetable. You can pick a good-looking section for every course individually and still end up with a clash when you put them together.

Our system starts with the courses the student has already selected. It chooses one section for each required teaching component, respects the student's unavailable times, and recommends up to three feasible timetables ranked by their preferences. The student can compare the plans, see where they differ, and edit a section if they want to.

*[Reveal the system overview.]*

The data comes from a saved SIS snapshot. The Streamlit website collects the student's courses and preferences. A Python optimizer searches for section combinations. A separate Python checker then checks the recommended or manually edited timetable before the website shows it as valid.

That leaves us with two questions. Which timetables can you actually attend? And among those, which ones would you want to attend? **[Speaker 2] will turn those two questions into the model.**

### Expanded rehearsal notes

- Keep the first screen simple. Show six courses, 15 credits, and the 8:30 preference. Save “45 versus 15” for Speaker 5. Let the audience hear the question before seeing the answer.
- Use these terms consistently. MAT1001 is a **course**. Its lecture and tutorial are **components**. L02 and T03 are **sections**. Each section has one or more scheduled **meetings**.
- On the architecture slide, identify the two paths into the checker. The optimizer supplies a recommended combination. Manual edits supply a user-selected combination. Both are checked against the same request and data.
- Delivery cue. Read the imagined student's line conversationally, then pause before “How many early mornings…?” The story gives the audience a reason to care about the model that follows.

---

## Speaker 2 — The Complete Mathematical Model

### Spoken script for the three-minute presentation

*[Advance through all seven formula panels. Explain the highlighted formulas and give the audience a moment to see the supporting equations.]*

Our decision is which section to take for every required component. For example, the MAT1001 lecture and tutorial are two separate groups. In each group, a binary variable tells us whether a section is selected. The sum of these variables must equal one, so the timetable includes exactly one section per required component.

*[Point to the eligibility and conflict equations.]*

Feasibility has two layers. First, remove any section that meets on an unavailable day, overlaps a blocked period, violates an explicit 8:30 ban, or contains a clash within the section itself. Then check pairs of sections. If two sections have meetings that share an actual teaching date and overlap in time, the sum of their selection variables can be at most one. The credit rule applies to the six courses the student has already chosen. We can check the total before any section search begins.

*[Point to the early-class and weekday formulas, then show the instructor formula.]*

Among feasible timetables, we score three things: early classes, weekdays, and instructors. For a time preference, we count actual meetings over the term. We divide that count by a fixed reference calculated from the eligible sections. A rating of zero rewards fewer meetings. A rating of five rewards more. A rating of 2.5 gives a neutral score for that item. For instructors, we average the supplied ratings that match a section's instructors. When a section in a participating component has no matching rating, it gets the neutral value of 2.5.

*[Show the aggregate objective and numerical example.]*

For this student, the early-class count is 15 against a reference count of 150. With “Avoid where possible,” that's 90 points for early classes. The timetable has no Friday meetings, so it gets 100 on the weekday category. There are no instructor ratings in this request. Averaging the two active categories gives 95.

Within a request, all denominators and category weights are fixed. That means the overall objective is a constant plus a sum of section contributions. The application ranks distinct feasible timetables by this single score and returns up to three. **[Speaker 3] will show how the additive form gives us a safe bound during search.**

### Formula Panel 1 — Sets, inputs, and data

| Symbol | Meaning |
| --- | --- |
| $\mathcal C_{\mathrm{cat}}$, $\boldsymbol c$, $\mathcal C$ | Courses in the term catalog, the input list of course codes, and the set of selected courses |
| $c$, $u_c$ | A selected course and its fixed credit value |
| $k$, $R_c$, $O_c$ | A teaching component, the required components of course $c$, and its offered components among catalog-admitted sections |
| $g=(c,k)$, $c(g)$, $\mathcal G$ | A course–component group, its course, and the groups in this request |
| $s$, $S_g^0$, $S_g$ | A section, the group's sections admitted by the catalog, and the eligible subset after hard filtering |
| $\mathcal M_s$, $m,n$ | Meeting records for section $s$, and indices for individual meetings |
| $d_m$, $a_m$, $b_m$ | Meeting weekday and start/end minutes after midnight |
| $f_m$, $\ell_m$ | First and last calendar dates in the meeting record |
| $D_m$, $n_m$ | Actual dates of meeting $m$ and its term-long occurrence count |
| $\mathcal W=\{1,\ldots,7\}$, $\operatorname{wd}(t)$ | Weekday index set, with Monday as 1, and the weekday of calendar date $t$ |
| $H$, $\mathcal B$ | Entire weekdays blocked by the user and recurring blocked periods $(d,p,q)$ |
| $h_E$, $e$ | Hard early-class ban indicator in $\{0,1\}$ and the exact early start time $e=510$ minutes, meaning exactly 08:30 |
| $r_E$, $\mathcal W_r$, $r_d$ | Optional early-class rating, set of rated weekdays, and rating for day $d$ |
| $T_s$, $\mathcal T_c^{\mathrm{cat}}$ | Instructors listed for section $s$, and instructors available to rate for course $c$ in the catalog |
| $P_c$, $r_{c,j}$ | Instructor names rated for course $c$, and the supplied rating for instructor $j$ |
| $r_0=2.5$, $\eta$ | Neutral instructor fallback and the optional Python/CLI missing-component override flag |
| $x_{gs}$ | The binary selection variable for candidate section $s$ in group $g$ |
| $\mathbf 1[\cdot]$, $\lvert\cdot\rvert$ | Indicator equal to 1 when its condition is true, and set cardinality |

For example, $g=(\mathrm{MAT1001},\mathrm{TUT})$. Section T03 is one possible $s$ in that group. The only optimization decision is the section assignment vector $x$. All ratings, calendar inputs, and course choices are supplied before search.

### Formula Panel 2 — Request validity and required groups

The fixed request must satisfy the following conditions.

$$
\begin{aligned}
&\varnothing\ne\mathcal C\subseteq\mathcal C_{\mathrm{cat}},
&&\operatorname{len}(\boldsymbol c)=|\mathcal C|,\\
&12\le\sum_{c\in\mathcal C}u_c\le18,
&&H,\mathcal W_r\subseteq\mathcal W,\\
&(d,p,q)\in\mathcal B\ \Longrightarrow\ d\in\mathcal W,\quad
0\le p<q\le1440,\\
&r_E\in[0,5]\ \text{if supplied},
&&r_d\in[0,5]\quad(d\in\mathcal W_r),\\
&P_c\subseteq\mathcal T_c^{\mathrm{cat}},
&&r_{c,j}\in[0,5]\quad(c\in\mathcal C,\ j\in P_c).
\end{aligned}
$$

All supplied ratings are finite real numbers, and instructor ratings apply only to requested courses. In the Streamlit interface, weekday and instructor sliders use half-point steps, rated weekdays exclude the blocked whole weekdays, and the early-class mode sets $(r_E,h_E)$ to one of the following pairs.

$$
(\varnothing,0)\ \text{No preference},\quad
(0,0)\ \text{Avoid},\quad
(5,0)\ \text{Prefer},\quad
(\varnothing,1)\ \text{Prohibit}.
$$

Here $\varnothing$ represents an unset score input. Catalog prerequisites and section-pairing information absent from the dataset cannot be enforced. The required groups supported by the implementation are

$$
\begin{aligned}
&\eta=0\ \Longrightarrow\ R_c\subseteq O_c
   &&(c\in\mathcal C),\\
&\mathcal G=\{(c,k):c\in\mathcal C,\ k\in R_c\cap O_c\},\\
&S_{(c,k)}^0=\{s:\ s\text{ is a catalog-admitted section of course }c
                     \text{ with component }k\}.
\end{aligned}
$$

The website uses $\eta=0$. Its $R_c\subseteq O_c$ gate requires every required component to be offered before time filtering. An explicit Python/CLI override $\eta=1$ can waive a required component absent from the catalog. A component that is offered but loses every candidate to hard time restrictions is still infeasible.

### Formula Panel 3 — Dates, overlaps, and hard eligibility

For each usable meeting record, $0\le a_m<b_m<1440$ and $f_m\le\ell_m$. The catalog excludes sections with incomplete required meeting times or date ranges, sections without usable meeting records, and sections for which all records produce zero dates. The date-aware quantities used by the model are

$$
\begin{aligned}
D_m&=\{t:f_m\le t\le\ell_m,\ \operatorname{wd}(t)=d_m\},&
n_m&=|D_m|,\\
C_{mn}&=\mathbf 1\!\left[
D_m\cap D_n\ne\varnothing\ \land\max(a_m,a_n)<\min(b_m,b_n)
\right].
\end{aligned}
$$

The same overlap predicate handles both a pair of meetings within one section and meetings from two different sections. The calendar expansion above is equivalent to the optimizer's weekday/date-range overlap test. The checker implements the date expansion independently. The strict inequality allows one meeting to end exactly when the next starts.

| Hard rule | Algebraic condition for eligible section $s$ |
| --- | --- |
| No meetings on unavailable weekdays | $\mathbf 1[d_m\in H]=0$ for every $m\in\mathcal M_s$ with $n_m>0$ |
| No overlap with recurring blocked periods | For every $(d,p,q)\in\mathcal B$ and $m\in\mathcal M_s$ with $n_m>0$ and $d_m=d$, require $b_m\le p\ \lor\ q\le a_m$ |
| No 08:30 starts when prohibited | $h_E\,\mathbf 1[a_m=e]=0$ for every $m\in\mathcal M_s$ with $n_m>0$ |
| No clash within one section | $C_{mn}=0$ for every distinct pair $m,n\in\mathcal M_s$ |

Collect the sections satisfying all four rows in $S_g\subseteq S_g^0$. The solver requires $|S_g|\ge1$ for every $g\in\mathcal G$. Equivalently, if displaying variables for all catalog-admitted candidates, each failing candidate is subject to $x_{gs}=0$ for $s\in S_g^0\setminus S_g$.

### Formula Panel 4 — Section-assignment constraints

Define the section-pair conflict set for distinct groups as

$$
\mathcal E=
\{((g,s),(h,t)):g\ne h,\ s\in S_g,\ t\in S_h,\exists m\in\mathcal M_s,\ n\in\mathcal M_t\text{ with }C_{mn}=1\}.
$$

A feasible final assignment is any $x\in\mathcal X$ satisfying

$$
\begin{array}{rll}
x_{gs}\in\{0,1\} && g\in\mathcal G,\ s\in S_g,\\[3pt]
\displaystyle\sum_{s\in S_g}x_{gs}=1 && g\in\mathcal G,\\[6pt]
x_{gs}+x_{ht}\le1 && ((g,s),(h,t))\in\mathcal E.
\end{array}
$$

The exact-one constraint also rules out duplicate section selections within a group. The group and eligible-set indices restrict selections to the requested courses, supported required components, and available section codes. The credit and required-group gates on Panel 2 and the eligibility conditions on Panel 3 are prerequisites to this assignment model.

### Formula Panel 5 — Early-class and weekday objectives

Let $L$ be the time-score items that the user rates. It includes the early-class item $E$ if $r_E$ is set, and one item for every $d\in\mathcal W_r$. Define the term-long count $n_{\lambda,gs}$ contributed by a section to an item $\lambda\in L$.

$$
n_{E,gs}=\sum_{m\in\mathcal M_s} n_m\,\mathbf 1[a_m=e],
\qquad
n_{d,gs}=\sum_{m\in\mathcal M_s} n_m\,\mathbf 1[d_m=d].
$$

For each rated item, $N_\lambda(x)$ is the selected count and $M_\lambda$ is the fixed reference from the eligible sections. Use $q_\lambda=0$ when no eligible section contributes to that item.

$$
\begin{aligned}
N_\lambda(x)&=\sum_{g\in\mathcal G}\sum_{s\in S_g}n_{\lambda,gs}x_{gs},&
M_\lambda&=\sum_{g\in\mathcal G}\max_{s\in S_g} n_{\lambda,gs},\\
q_\lambda(x)&=
\begin{cases}
N_\lambda(x)/M_\lambda,&M_\lambda>0,\\
0,&M_\lambda=0.
\end{cases}
\end{aligned}
$$

Define the time-item utility $U_\lambda$, then the early-class and weekday category scores when active.

$$
\begin{aligned}
U_\lambda(x)&=20(5-r_\lambda)+20(2r_\lambda-5)q_\lambda(x),\\
F_E(x)&=U_E(x) &&(r_E\text{ is supplied}),\\
F_D(x)&=\frac{1}{|\mathcal W_r|}\sum_{d\in\mathcal W_r}U_d(x)
&&(|\mathcal W_r|>0).
\end{aligned}
$$

The endpoint behaviors are $U_\lambda=100(1-q_\lambda)$ at rating 0, $50$ at rating 2.5, and $100q_\lambda$ at rating 5. Each rated weekday is an item inside the weekday category. Rating multiple weekdays does not increase the overall weight of the weekday category. The reference $M_\lambda$ uses per-group maxima independently, so its count may exceed what any feasible timetable can attain.

### Formula Panel 6 — Instructor objective and active category weights

Let $A_{gs}$ be the set of instructors of section $s$ whose names the student rated for its course. The instructor-participating groups are $\mathcal G_I$. The effective section rating is $\rho_{gs}$.

$$
\begin{aligned}
A_{gs}&=T_s\cap P_{c(g)},&
\mathcal G_I&=\{g\in\mathcal G:\exists s\in S_g, |A_{gs}|>0\},\\
\rho_{gs}&=
\begin{cases}
\dfrac{1}{|A_{gs}|}\displaystyle\sum_{j\in A_{gs}}r_{c(g),j},&|A_{gs}|>0,\\
r_0,&|A_{gs}|=0.
\end{cases}
\end{aligned}
$$

When $|\mathcal G_I|>0$, the instructor category score is

$$
F_I(x)=\frac{20}{|\mathcal G_I|}
\sum_{g\in\mathcal G_I}\sum_{s\in S_g}\rho_{gs}x_{gs}.
$$

A group qualifies based on its **eligible candidates**. If the chosen candidate in a qualifying group has no matching rating, it still contributes the neutral rating. Each participating component supplies one section rating to the average.

$$
\alpha_E=\mathbf 1[r_E\text{ is supplied}],\quad
\alpha_D=\mathbf 1[|\mathcal W_r|>0],\quad
\alpha_I=\mathbf 1[|\mathcal G_I|>0],\quad
A=\alpha_E+\alpha_D+\alpha_I.
$$

For $A>0$, let $\omega_j=\alpha_j/A$ for $j\in\{E,D,I\}$. Set an inactive $F_j$ to zero in the aggregate. Each active category has equal weight.

### Formula Panel 7 — Overall objective, additive form, and Top 3

The optimizer maximizes one aggregate score. The early-class, weekday, and instructor functions are the three component objectives combined into it.

$$
F(x)=
\begin{cases}
\displaystyle\sum_{j\in\{E,D,I\}}\omega_jF_j(x),&A>0,\\
50,&A=0,
\end{cases}
\qquad
\max_{x\in\mathcal X}F(x).
$$

For each rated time item, define its constant and per-section contribution.

$$
B_\lambda=20(5-r_\lambda),\qquad
V_{\lambda,gs}=
\begin{cases}
20(2r_\lambda-5)\, n_{\lambda,gs}/M_\lambda,& M_\lambda>0,\\
0,&M_\lambda=0.
\end{cases}
$$

For $A>0$, include only the terms of the active categories in these two expressions:

$$
\begin{aligned}
K={}&\omega_E B_E
 +\frac{\omega_D}{|\mathcal W_r|}\sum_{d\in\mathcal W_r}B_d,\\
w_{gs}={}&\omega_E V_{E,gs}
 +\frac{\omega_D}{|\mathcal W_r|}\sum_{d\in\mathcal W_r}V_{d,gs}
 +\frac{20\omega_I}{|\mathcal G_I|}
   \mathbf 1[g\in\mathcal G_I]\rho_{gs}.
\end{aligned}
$$

The instructor category has zero constant term. For $A=0$, use $K=50$ and $w_{gs}=0$ for all candidates. The additive objective handed to the search is

$$
\max_{x\in\mathcal X}\left(K+\sum_{g\in\mathcal G}\sum_{s\in S_g}w_{gs}x_{gs}\right).
$$

The website reports up to three distinct feasible assignments in descending order of this same objective, allowing ties. A mathematical description for rank $j\in\{1,2,3\}$ is

$$
x^{(j)}\in\arg\max\{F(x):x\in\mathcal X,\ 
                       x\notin\{x^{(1)},\ldots,x^{(j-1)}\}\}.
$$

If this set of remaining feasible assignments is empty, the list stops. This defines the ranking. The implementation keeps up to three solutions in one branch-and-bound search, with a configurable time limit. The website uses a fixed output cap of three and a time limit of 1–120 seconds (default 15). Both are search settings.

**Case displayed on the same panel.** With $r_E=r_{\mathrm{Fri}}=0$ and no active instructor category,

$$
N_E=15,\quad M_E=150,\quad N_{\mathrm{Fri}}=0
\quad\Longrightarrow\quad
F_E=90,\quad F_D=100,\qquad F=\tfrac{90+100}{2}=95.
$$

### Rehearsal priorities

- Speak to the binary decision, exact-one rule, and date-aware conflict inequality. Let the audience read the remaining feasibility equations on Panels 2–4.
- Highlight the early-class formula, then advance through the weekday and instructor formulas. Full coverage on screen takes priority over reading each symbol aloud.
- Spend the last part on the 95-point example and the additive objective. Point to $K$ and $w_{gs}$ when handing off to Speaker 3.
- The deployment has no encoded constraints for seat capacity, prerequisites, travel buffers, or SIS section pairings absent from the data. Keep that scope statement with the formula panels so the model's feasibility claim is clear.

---

## Speaker 3 — Backtracking and Branch and Bound

### Spoken script

We solve the model as a search over section choices. Each level corresponds to one required course component. Each edge chooses one section. A path from the root to a leaf specifies a complete timetable.

*[Highlight the first rejected branch.]*

The search is depth-first. When a candidate section conflicts with any section already on the path, we skip it immediately. Every completion of that path would retain the conflict. When the candidates for one component are exhausted, we return to the previous choice and try another one. That's backtracking.

We also choose the order of exploration. Groups with fewer eligible sections go first. Within a group, higher-scoring sections go first. Those two heuristics help the program confront tight choices early and can help it find strong complete plans sooner. The rules that discard branches are feasibility checks and score bounds.

*[Highlight the second rejected branch.]*

For the score bound, start with the current partial score, including the constant from the scoring model. For each remaining group, add the largest possible contribution in that group. We temporarily ignore conflicts for this estimate. Since any complete timetable can choose only one section per group, none of its remaining contributions can exceed those individual maxima. Their sum gives an upper bound.

Suppose the current partial score is 60, and the remaining groups can add at most 20 points. The best completion of this branch is worth at most 80. If our current third-best complete timetable already scores 85, searching further in this branch cannot improve the top three. We can prune it.

The score-based rule applies once we have three complete plans. When the search finishes, we can report the best available scores under this request's data, constraints, and objective. If the time limit interrupts the search, any returned plans are the best found so far. If the search has yet to find a plan, the timeout leaves feasibility unresolved.

A strong score is only part of a useful recommendation. **[Speaker 4] will show how we checked that the proposed sections can actually be taken together.**

### Expanded rehearsal notes

```mermaid
flowchart TD
    A["Current partial timetable"] --> B["Try section A"]
    A --> C["Try section B"]
    A --> D["Try section C"]
    B --> E["Time conflict: skip"]
    C --> F["Bound below third place: prune"]
    D --> G["Search the next component"]
```

- **Upper-bound argument in one line.** For a remaining group $g$, every allowed choice satisfies $w_{gs}\le\max_{t\in S_g}w_{gt}$. Sum the inequalities and add the partial score $v$. This gives $U=v+\sum_{g\in R}\max_{s\in S_g}w_{gs}$, where $R$ is the set of remaining groups. The argument also holds for negative contributions. The implementation precomputes the remaining-group sums.
- **Equal-score branches.** Once the list is full, a branch that can only tie the third-place score need not be searched to return three best scores. The code uses a small floating-point tolerance in this comparison. A requirement to enumerate every tied optimum would change the pruning rule.
- **What the case's counts measure.** In the rehearsal case, the product of the eight candidate group sizes after filtering is **87,542,532**. This describes full combinations before testing cross-group conflicts. The run counted **103 visited search nodes**, including partial choices. These quantities have different units. A measured speedup would require two comparable runs.
- **Worst case.** The heuristics and bound can reduce search substantially on some requests. The number of candidate combinations can still grow exponentially, and the bound can be loose when individually attractive sections clash.
- **Terminology.** Branching means choosing a section for the next group. Backtracking means returning to an earlier choice. Bounding gives a mathematical reason to stop exploring a branch that could be feasible.

---

## Speaker 4 — Where the LLM Helped and How We Verified the Results

### Spoken script

*[Show one real development record. Use the passage supported by your group's evidence.]*

**Development example to complete with team evidence.** “While developing this version, we were working on [specific problem]. We gave the LLM [actual code, requirements, or example], and it proposed [actual suggestion]. We tested that suggestion with [specific counterexample, test, or review step]. The review showed [what actually happened], so we [the team's decision or fix]. We then checked the revised behavior using [recorded evidence].”

**Ready-to-read example from presentation preparation.** “During evaluation, we used an LLM to help design a comparison that would isolate the value of preference-based optimization. The comparison keeps the same courses, eligible sections, and scoring rules. The baseline stops at the first feasible timetable, then we score it and compare it with the optimizer's results. We ran the comparison against the local v2.1.0 data and checked the returned combinations with the Python checker. This gave us an auditable example for the presentation. During live use, the Python code performs the search and the verification.”

*[Switch to the two meeting intervals on the same date.]*

To check an output timetable, the checker uses a different conflict calculation from the optimizer. The optimizer tests recurring meetings using their weekday, time intervals, and date ranges. The checker expands each selected meeting to its actual dates and checks overlaps within each date. It also checks the section choices, required components, credit range, and unavailable times.

Here's a concrete failure case. Starting from the first recommended plan, replace AIE1001 T01 with T02. On Tuesday, 8 September, AIE1001 T02 runs from 19:00 to 19:50, and MAT1001 T03 runs from 19:00 to 20:20. The checker rejects that edited timetable and identifies the conflicting sections.

We use a separate test for search quality. On a small fixture, we enumerate all combinations, filter for feasibility, and sort by score. We compare those top scores with the branch-and-bound output across 25 preference configurations. All 20 core tests passed in the local run.

These are two different checks. The timetable checker verifies feasibility. Exhaustive comparison supplies evidence that the search ranks small cases correctly under the implemented objective. For the full demonstration case, the completed search yields the optimal status. **[Speaker 5] will now run that case on the website.**

### Expanded rehearsal notes

- **Choose one LLM passage for the live talk.** The Final Guide explicitly asks how the LLM was used and what errors or limitations came up. Use the development example if you can trace a suggestion and your team's response to it. The ready-to-read comparison above is an evidenced use during evaluation and rehearsal preparation. Describe it as such. If there is a recorded LLM failure, explain the original suggestion, the failing input, the fix, and how you confirmed it. If the record does not establish a specific error, describe the concrete test you used and the scope of what it supports.
- **A version change worth checking against your records.** The v2.1.0 weekday and instructor sliders default to the neutral rating 2.5 on a 0–5 scale. Use this as an LLM case only if your records establish its role. Otherwise, this is an ordinary implementation example that you can explain without attributing it.
- **What “independent” means here.** The checker does not import the optimizer. It implements conflict detection separately. Both use the same course data model and shared request validation, so a missing or incorrect SIS input may affect both.
- **What the 25 configurations establish.** This is a small fixture with varied preferences. The exhaustive comparison uses the same candidate construction and score definition, then checks the paired top scores. It is evidence about search and pruning under that objective. It does not independently validate the scoring model as a representation of every student's preferences. In the fixture, the comparison loop pairs results with `zip`, so avoid claiming that this test also separately asserts the number of returned solutions.
- **Test command.** `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_optimizer -q`. These are core tests. The live website still needs a rehearsal of the actual click sequence.

---

## Speaker 5 — How Many Early Mornings?

### Spoken script and demo cues

*[Open the preloaded v2.1.0 page with the six courses already selected.]*

Let's go back to the question from the beginning. We have six courses, 15 credits, and a student trying to protect their mornings. **How many 8:30 classes did we actually save?**

I’ll select **Avoid where possible** for 8:30 starts, give Friday a rating of zero, and leave the instructor preference blank. Then I’ll click **Generate recommendations**.

*[Click once. Open the comparison and point to ENG1001.]*

We get three plans, all on 95 points. Would it matter which one you picked? Look at ENG1001. L07 meets on Tuesdays and Thursdays from 13:30 to 14:50. L08 meets on those days from 15:30 to 16:50. Under the preferences we entered, the two times are equally good. You still get to decide which fits your afternoon. Here is the weekly view, and here is the confirmation that the timetable passed the independent check.

*[Switch to the results slide. Show the baseline row first if possible.]*

Now let's answer the morning question. With the same six courses and the same eligible sections, a simple search that stops at the first feasible timetable gives us **45 early meetings** over the term. It passes the checker and scores **85**. Our three recommended plans each have **15 early meetings** and score **95**. Both the baseline and the recommendations keep Friday free. This improvement comes from changing the ENG1001 section.

*[Pause on “45 → 15.”]*

That's **30 fewer 8:30 meetings** in this example, with the same courses. So why are there still 15? Look at Tuesday. PED1113 has one eligible section in this request, and it starts at 8:30. Watch what happens if “I'd rather avoid it” becomes “I can't attend at that time.”

*[If rehearsed, change the mode to **Prohibit** and regenerate. Otherwise show the prepared result.]*

The site reports that PED1113 has no eligible section. The six-course request is infeasible under that stricter rule. The earlier plan was useful precisely because the student had expressed a preference that the optimizer could trade off while keeping the course.

Our system can compare the options in a saved SIS snapshot and show why a plan fits the constraints we have modeled. Live seat availability, prerequisites, lecture–tutorial pairings absent from the data, and registration still need to be checked in SIS. For this student, we can give a specific answer to the opening question. **Three feasible plans, 30 fewer early meetings, and an afternoon choice the student can make for themselves.** Thank you.

### Results slide

| Same request | ENG1001 section | 8:30 meetings over the term | Total score | Feasibility check |
| --- | --- | ---: | ---: | --- |
| First-feasible baseline | L01 | 45 | 85 | Passed |
| v2.1.0 recommendations | L07, L08, or L15 | 15 each | 95 each | All passed |

### Expanded rehearsal notes

- **Exact setup.** Use AIE1001, AIE1901, MAT1001, ENG1001, CHI1000, and PED1113. Set the 8:30 priority to **Avoid where possible**. Add Friday under the weekday ratings and set it to **0**. Leave instructor ratings blank. No blocked periods or full-day bans are needed for the main run.
- **What to click through.** Generate once, show the three results in **Compare the recommended plans**, show **Independent validation passed** and the weekly timetable, then switch to the results slide. The weekly view displays one week. The 45 and 15 figures count meeting dates over the entire term.
- **Which follow-up earns the time?** The **Prohibit** demonstration pays off the opening question and distinguishes a hard restriction from a soft preference. Use the clash example from Speaker 4 as a backup if the panel asks what happens after a manual edit.
- **Baseline details.** The comparison was prepared for this presentation using the local v2.1.0 dataset. It orders groups by candidate count, tries sections in section-code order within each group, and stops at the first feasible completion. It applies the same scoring model afterward. The result is a single-case comparison of solution quality. It provides no benchmark for runtime or typical savings across students.
- **Delivery cue.** Give the audience a moment to see 45 and 15 before saying “30 fewer.” Show the PED1113 meeting rather than explaining it from memory. If the live app takes too long, proceed with a screenshot of the comparison and the hard-ban result. Rehearse the actual deployed page before presenting.

---

## Five-Minute Q&A Practice

| Question | Rehearsal answer | Lead speaker |
| --- | --- | --- |
| What does your system decide? | It assigns a section to each required component of the courses the student has already chosen. | 1 |
| Why check 12–18 credits before searching? | Section choices do not change the chosen courses or their credits, so the program can validate the total before exploring combinations. | 2 |
| Why use a fixed reference count? | It makes each section's scoring contribution independent of the rest of the final timetable within one request. That gives us an additive objective and a usable upper bound. | 2 |
| What if two classes touch at a boundary? | An end time equal to the next start time gives no time overlap under the model. Travel between rooms can still matter to the student. | 2 |
| What makes your upper bound safe? | Every completed solution must pick one section per remaining group. Each section's contribution is at most that group's maximum, including when contributions are negative. | 3 |
| What if a fourth plan also scores 95? | The application returns up to three plans. Keeping any three at that score satisfies the top-three score requirement, and the traversal order determines which ties appear. | 3 |
| Does “independent” mean a separate copy of the data? | Both modules use the same catalog. The checker independently implements conflict detection by expanding meetings onto actual dates. | 4 |
| What did the LLM get wrong? | Use the documented example. State the actual suggestion, how the team tested it, and what was changed. If the record establishes a limitation without a confirmed error, say exactly what the review did establish. | 4 |
| Why are there warnings after the checker passes? | Passing covers the modeled constraints. Warnings can identify information that the current data cannot verify, such as missing class-pairing rules. | 4 / 5 |
| Can we compare 95 with another student's score? | The inputs, score weights, and fixed reference counts depend on the request. The scores are useful for comparing plans within the same request. | 5 |
| Is the 30-meeting reduction typical? | It's the result of one reproduced six-course case against a first-feasible baseline. The outcome depends on the available sections and the student's preferences. | 5 |

## References and Verification

- [Final Project Guideline](https://chatgpt.com/library?file_id=libfile_8743451ba1b48191adfdaabf57ddbece&account_id=personal)
- [Five-speaker outline and demonstration setup](https://chatgpt.com/library?file_id=libfile_bb7e6e5df3d4819194733a401901bdf9&account_id=personal)
- v2.1.0 source files. `model.py` loads and validates inputs. `optimizer.py` scores and searches. `checker.py` checks feasibility. `app.py` implements the demonstration flow. `tests/test_optimizer.py` contains the core tests.
- The numerical example and manual conflict were checked against the local v2.1.0 source and data. The on-stage deployment and any development-stage LLM attribution should be confirmed against the actual page and the group's own records.
