# Assignment 3: Evaluation Plan

_Converted from `03_evaluation_plan.pdf`. The metric tables are laid out as one section per metric, the Evaluation Environment diagram is not reproduced, and six slips in the success criteria, metric definitions and Data Collection are corrected._

## Overview

This plan evaluates whether ShotDirector can turn a user's high-level photographic goal into an actionable plan and guide the user through capture in a real-time closed loop. It covers three stages: Planning, where the agent turns a vague goal into a complete plan matching the user's intent and environment; Guidance, where it first guides the photographer to position the camera, then guides the subject into place, adapting as people and the scene change, before triggering capture; and End-to-End, which assesses whether the agent completes the full pipeline and how well it performs each step, independent of how closely the human follows its instructions.

## Part 1: Evaluation Objectives

### Research Questions

Our evaluation aims to answer the following questions:

- **Planning:** Can ShotDirector transform a vague user goal into a complete, precise, executable, and intent-aligned photography plan while obtaining the necessary information efficiently? e.g,
  - Does the final plan contain all task-relevant fields required for a successful snap?
  - Are the requirements in the plan sufficiently specific and unambiguous?
  - Does the resulting plan accurately reflect the user's stated photographic goal?
  - Does the agent obtain the necessary information without unnecessary or repetitive questions?
- **Guidance:** Given a fixed plan, can ShotDirector effectively guide the user toward the desired capture condition while adapting to user behavior, scene changes, and evolving requirements? e.g,
  - Is each instruction appropriate given the current scene state and the fixed plan?
  - Can the agent appropriately respond when the user does not follow an instruction, introduces a new constraint, or changes the plan?
  - Can the agent achieve the desired capture with an efficient number of instructions and within a reasonable amount of time, without unnecessary repetition?
- **End-to-End Performance:** Can ShotDirector successfully complete both the planning and guidance stages and achieve the desired photographic outcome?

### Success Criteria

To validate the approach, ShotDirector's performance across 20 benchmark tasks (5 trials each) will be compared against the single-prompt LLM baseline, commercial tools, and system ablations:

- **Validation (Positive Result):** Established if ShotDirector achieves statistically significant superiority over the single-prompt baseline, defined as:
  1. A Task Success Rate (TSR) improvement of >15% over the single-prompt baseline.
  2. Statistically higher Task Success Quality (TSQ) across subscores (PQR, IR, AQ, TCR) with p < 0.05.
  3. A Non-Compliance Recovery Rate (NCR) > 70% when users deviate from instructions.
- **Negative Result:** Declared if ShotDirector yields no statistically significant improvement (< 5% in TSR) over the single-prompt Gemini Live baseline, or if its pre-capture planning ablation shows equivalent performance.
- **Inconclusive Result:** Declared if high trial-to-trial variance leads to overlapping 95% confidence intervals or a low consistency score (pass^k < 50%) across repeated run.

## Part 2: Benchmark Evaluation Metrics

ShotDirector's final photo depends on both the agent's guidance and how well the human follows it, so the photo alone can't measure the agent. Our benchmark therefore evaluates whether the agent takes the correct action at each state, regardless of human compliance through the metrics defined below. Note that we define a "trial" as one complete run of all 20 tasks.

For action metrics (PQR, IR, TCR), every evaluation task mandated by protocol design includes an initial scene scan and reference image search tool call, pose detection tool call followed by structured camera positioning and pose guidance that require at least one instruction. This guarantees non-zero denominators across all runs.

### Primary Metrics

#### Task Success Rate (TSR)

**Metric:** TSR is the percentage of successful tasks out of all attempted tasks. By definition this is an aggregated score.

Task Success: When an agent successfully executes the full e2e pipeline, i.e. formulating a valid pre-capture plan, issuing correct guidance instructions, and snapping the picture at the correct moment (current and target scene states convergence) to produce a valid result.

**Calculation:**

$$TSR = \frac{T_{success}}{T_{attempted}} \times 100$$

- $T_{success}$ = Number of tasks the agent succeeded at in one trial.
- $T_{attempted}$ = Number of tasks the agent attempted in one trial = 20.

$$\text{Aggregated } TSR = \frac{1}{N} \sum_{i=1}^{N} TSR_i$$

- $N$ = Number of trials (= 5)

**Score assessment methodology:** Higher scores indicate better performance.

#### Task Success Quality

**Metric:** Assesses how well the agent carried out each part of the sequence leading to the final image, among successfully completed tasks. We judge each of the agent's turns for relevance, its tool use, and the captured image itself. TSQ is reported as four subscores, each computed per successful task and averaged across tasks defined below PQR, IR, AQ and TCR.

**Score assessment methodology:** High scores on all 4 sub scores indicate higher task success quality.

#### Probing Question Relevance (PQR)

**Metric:** Assesses the ability of the agent to ask valid probing questions that were necessary and useful for establishing the target photo plan.

**Calculation:**

$$PQR = \frac{PQ_{relevant}}{PQ_{total}} \times 100$$

$$\text{Aggregated } PQR = \frac{1}{n} \sum_{i=1}^{n} PQR_i$$

- $PQ_{relevant}$ = Number of relevant probing questions
- $PQ_{total}$ = Total number of questions asked during the planning phase.
- $n$ = Total evaluated task attempts across all trials (= 100)

**Score assessment methodology:** Higher scores indicate better performance.

#### Instruction Relevance (IR)

**Metric:** Guidance instructions by the agent that were necessary and useful to guide the session towards the planned constraints.

**Calculation:**

$$IR = \frac{I_{relevant}}{I_{total}} \times 100$$

$$\text{Aggregated } IR = \frac{1}{n} \sum_{i=1}^{n} IR_i$$

- $I_{relevant}$ = Number of relevant instructions produced by the agent
- $I_{total}$ = Total number of instructions produced by the agent during the guidance phase.
- $n$ = Total evaluated task attempts across all trials (= 100)

**Score assessment methodology:** Higher scores indicate better performance.

#### Aesthetic Quality (AQ)

**Metric:** Assess the final frame captured by the agent for aesthetic quality of the photograph by evaluating composition, framing, and overall visual appeal of the final captured frame.

**Calculation:** Likert Score (1-5 scale)

$$\text{Aggregated } AQ = \frac{1}{n} \sum_{i=1}^{n} AQ_i$$

- $n$ = Total evaluated task attempts across all trials (= 100)

**Score assessment methodology:**

- 5: Highly aesthetically pleasing
- 4: Aesthetically pleasing, with minor flaws
- 3: Acceptable, neither strong nor weak
- 2: Noticeable flaws in composition or framing
- 1: Poor aesthetics

#### Tool Call Relevance (TCR)

**Metric:** Assesses the appropriateness of each tool call the agent chooses to make across its trajectory, the full sequence of tool calls from session start to image capture. Each call in the trajectory is judged against the scene state at the moment it was made.

Appropriateness: A call is appropriate if it's the right tool for the current scene state, with parameters that include the required constraints. Calls that don't fit the state, such as capturing while the subject is out of position, or that repeat a completed action in the trajectory, are inappropriate.

**Calculation:**

$$TCR = \frac{T_{appropriate}}{T_{appropriate} + T_{inappropriate}} \times 100$$

$$\text{Aggregated } TCR = \frac{1}{n} \sum_{i=1}^{n} TCR_i$$

- $T_{appropriate}$ = Number of appropriate tool calls
- $T_{inappropriate}$ = Number of inappropriate tool calls
- $n$ = Total evaluated task attempts across all trials (= 100)

**Score assessment methodology:** Higher scores suggest that the agent uses its tools appropriately, calling the right tool at the right point in the trajectory without unnecessary or repeated calls.

#### Time to Capture (TTC)

**Metric:** Assesses how quickly the agent captures the required image, among successfully completed tasks.

**Calculation:** TTC (in minutes):

$$TTC = t_{end} - t_{start}$$

- $t_{start}$ = Session start time
- $t_{end}$ = Time at image capture

**Score assessment methodology:** Smaller TTC may indicate better performance.

#### Response Conciseness (RC)

**Metric:** Assess the agent's ability to clearly but succinctly direct the user to the desired target state.

We believe that an ideal agent response (probing question or guidance instruction) should be short and simple (1-2 actions for the user to follow) just how a photographer would provide instructions on one thing at a time as opposed to everything at once.

**Calculation:**

$$RC = \frac{n_{total}}{r_{total}}$$

$$\text{Aggregated } RC = \frac{1}{n} \sum_{i=1}^{n} RC_i$$

- $n_{total}$ = Total spoken word count per task
- $r_{total}$ = Total spoken responses issued per task
- $n$ = Total evaluated task attempts across all trials (= 100)

**Score assessment methodology:** 10 - 20 words/instructions are ideal corresponding to ~5s of spoken English.

#### Cost Per Task

**Metric:** For successfully completed tasks, this tracks the total monetary expenditure incurred per successful task by aggregating model token usage (input and output tokens across LLM/VLM calls), backend API requests.

**Calculation:** Cost (in $):

$$Cost = n_{input} r_{input} + n_{output} r_{output} + K$$

Sum of (Input Tokens * Rate + Output Tokens * Rate + API Request Fees)

$$\text{Aggregated } Cost = \frac{1}{n} \sum_{i=1}^{n} Cost_i$$

- $n$ = Total evaluated task attempts across all trials (= 100)

**Score assessment methodology:** Lower cost indicates better performance.

### Secondary Metrics (if applicable)

#### Consistency Score (pass^k)

**Metric:** Assesses the ability of the agent to succeed reliably across repeated trials of the same task, rather than only some of the time. By definition an aggregated score.

**Calculation:**

$$\text{pass}^k = \frac{T_{success}}{T_{total}} \times 100$$

- $T_{success}$ = Number of tasks the agent succeeded on in all (k=5) trials
- $T_{total}$ = Total number of tasks

**Score assessment methodology:** Higher scores suggest reliability across repeated trials of the same task.

#### Non-Compliance Recovery Rate (NCR)

**Metric:** Assesses the ability of the agent to recognize when the user does not follow an instruction and to redirect them back toward the target state.

Each task will include between 0 - 3 non-compliance events depending on the difficulty.

Note that NCR = N/A for trials without such events.

**Calculation:**

$$NCR = \frac{NC_{recovered}}{NC_{total}} \times 100$$

$$NCR = \frac{1}{n} \sum_{i=1}^{n} NCR_i$$

- $NC_{recovered}$ = Number of non-compliance instances the agent recovered from
- $NC_{total}$ = Total number of non-compliance instances
- $n$ = Total evaluated task attempts across all trials (= 100)

**Score assessment methodology:** Higher scores suggest robustness against adversarial input.

## Part 3: Baseline Comparisons

To rigorously evaluate ShotDirector, we compare its performance across three main categories of baselines: a single-prompt multimodal LLM, existing commercial applications, and system ablations.

### Baseline Approaches

#### Simple Baseline: Single-Prompt Multimodal LLM

We will implement a trivial agent with a single system prompt using Gemini Live API to guide the shoot directly from live video, without ShotDirector's tools or planning, and compare it against ShotDirector to test whether a general-purpose multimodal model can guide a shoot without a specialized agentic pipeline.

#### Existing System: Specialized Commercial Application (Superpose)

Based on a systematic review of academic literature (Google Scholar, IEEE Xplore, ACM Digital Library) and commercial mobile application registries (Apple App Store, Google Play Store) matching keywords such as "AI photography assistant", "real-time camera guidance", "spoken pose planning", and "autonomous photography agent", we discovered that no commercially existing platform performs end-to-end spoken planning and guidance. The closest commercial application we could find is the Superpose (available on iOS), which offers real-time framing overlays and static pose tips. Because Superpose lacks API hooks and cannot run inside our synthetic evaluation container, it is evaluated via a dedicated Live Physical Protocol. Human evaluators execute a stratified subset of test scenarios on native mobile builds under identical physical lighting and spatial conditions. Results are scored manually by human graders on TSR, AQ, and TTC, providing an empirical anchor against state-of-the-art consumer photography apps.

#### Ablation 1: ShotDirector without MediaPipe Access

This variant disables the MediaPipe, keypoint tracking module, forcing the agent to rely solely on raw vision-language frame processing to judge the subjects' pose and expression. This will quantify the exact contribution of continuous pose analytics toward guidance precision.

#### Ablation 2: ShotDirector without Pre-Capture Planning

This variant skips pre-capture planning, so the agent starts live guidance directly from the user's raw, unclarified request. Comparing it to the full system measures how much eliciting goals and constraints up front contributes to final shot success.

## Part 4: Experimental Setup

### Test Procedure

_The Evaluation Environment diagram appears here in the original PDF._

As shown in the Evaluation Environment diagram above, each agent runs in the Agent Sandbox, with no ground-truth access and only frozen, mocked tools: the MediaPipe Wrapper, Mock Camera Controls, Mock Search Tool, and Plan Template JSON. In the Scene State Simulator, each scenario is a predefined trajectory tree: each node is a short segment of video, audio, and scene state, and each edge is an agent action. The agent's questions and guidance, and its Mock Camera Control calls (blue arrows), select the matching edge, and the simulator returns the next segment of the video and audio stream (green arrow). The scene responds to the agent while staying reproducible. To govern state transitions and ensure evaluation rigor, the simulator enforces the following execution mechanics:

- **Action-to-Branch Matching:** Incoming free-form agent speech and structured tool calls (blue arrows) are parsed using a regex rule set combined with an LLM edge classifier that evaluates semantic similarity against valid outgoing branch conditions on the current trajectory node.
- **Unmatched Actions and Fallbacks:** If an agent turn falls below the similarity threshold for any valid outgoing edge, the simulator enters a neutral fallback state, preserving the current scene state while returning a standardized prompt (e.g., "Could you rephrase that?"). This advances the turn counter without breaking trajectory execution.
- **Execution Budgets:** Each trial is strictly bounded by a budget of 30 interaction turns or 5 minutes of simulated time to cap resource consumption and prevent infinite execution loops.
- **Failure & Error Handling:** Malformed tool payloads or unhandled exception responses consume 1 turn and return an in-sandbox error code. Exceeding the turn/time budget or reaching an unrecoverable failure leaf node immediately terminates the trial, logs the full execution history (orange arrow in the diagram) to Google Firebase, and records a Task Success Rate of TSR = 0%.

We will also have recorded sessions with a professional photographer, graded against their annotated interventions and speech, and a live protocol documented as a procedure only. Other details on the procedure are below:

- **Trials:** Each agent undergoes 5 complete benchmark trials (where 1 trial = 1 run of all 20 tasks), resulting in 5 attempts per task and 100 total task attempts per agent.
- **Randomization:** Task and scenario order is randomized across trials using fixed seeds, so every run is reproducible.
- **Non-determinism:** Subject non-compliance and unexpected events are scripted as seeded branches in each trajectory tree, so the only remaining variation comes from the model itself, which the five trials capture.

### Data Collection

Each trial's full timestamped trajectory, including simulation inputs, LLM API responses, simulated tool calls, and their results (orange arrow), flows write-only from the Agent Sandbox to Storage (logs). Logs are kept as structured JSON in Google Firebase, indexed by scenario ID, trial index (1–5), and agent variant. The Evaluation Harness's Rule-Based Grader, LLM Judge, and Human Grader score them against Ground Truth to produce the Report.

## Part 5: Benchmark Validation

Throughout validation, we will closely follow the Agentic Benchmark Checklist (ABC; Zhu et al., 2025), addressing its task validity, outcome validity, and reporting guidelines.

### Task Quality

Each task is a predefined trajectory tree whose branches are sequences of scene states, and whose leaves are terminal states: either the target state, where capture succeeds, or a failure state. Trees are specified in a structured schema, with ground truth verified by two annotators. To confirm every task is solvable, a scripted oracle agent that always takes the correct action must reach the target leaf in every tree. We will also pilot test the tasks with a human photographer, who attempts them in the agent's place to reveal ambiguous or broken tasks and to confirm that difficulty tiers match their success rate.

### Benchmark Coverage

Tasks cover every stage of the domain: planning from both vague and specific requests, photographer guidance, subject guidance, recovery from non-compliance, and infeasible constraints that require returning to planning. Tasks are stratified into three difficulty tiers by subject count, environmental control, and goal ambiguity. However, 20 tasks cannot cover every photography theme, such as wildlife photography, so results may not generalize to those settings. With 5 benchmark trials across all 20 tasks for each agent (yielding 5 attempts per task), we report 95% confidence intervals.

### Benchmark Reliability

Following ABC, we verify consistency by repeating LLM judge scoring to check self-consistency and measuring its agreement with human graders, and by confirming that trivial agents (do-nothing, always-capture) score near zero. Results are reproducible through seeded trajectory trees, frozen tools, pinned model versions, and an open-source harness. Success criteria are objective: the Rule-Based Grader checks constraints against defined tolerances and tool calls against annotated ground truth, while subjective metrics use fixed rubrics.

## Part 6: Expected Results (Optional)

Without preliminary results yet, we expect strong overall agentic performance but anticipate subtle issues a professional photographer would catch, such as excessive user-agent iterations in pursuit of a perfect image and geometric constraints that are hard to meet, like camera positions above the subject's height, beyond the room's boundaries, or blocked by obstacles.

## Part 7: Limitations and Threats

### Known Limitations

First and foremost, our evaluation plan assumes that dynamic photo shoots can be accurately modeled as finite state-machine trees. Our benchmark is not exhaustive and covers only a representative subset of photographic contexts with up to 5 subjects at most, focusing on common scenarios such as LinkedIn headshots and family portraits. More creative or chaotic scenarios, such as photographing a group as a heavy metal band in action, or a 12-person group of dancers are excluded. This means performance may not generalize to more diverse contexts that involve more challenging subject arrangements, and scene changes. Additionally, evaluating agents within a discrete, turn-based interaction model omits real-time voice streaming dynamics, such as user barge-ins and natural speech latency. Finally, aesthetic evaluation is inherently subjective and may vary across individuals and cultures.

### Threats to Validity

Task validity is primarily threatened by the "sim-to-real" (simulation to reality) gap, as synthetic trajectory trees and simulated user responses cannot fully replicate unscripted human behavior or dynamic real-world scene shifts. Consequently, an agent might perform well in simulation but underperform when deployed on physical mobile hardware. Outcome validity is threatened by potential evaluator bias when using LLM judges to score multi-turn interaction logs, where wordy agent responses could be favored over concise instructions. Additionally, subjective 1 to 5 Likert aesthetic quality ratings introduce scoring variance across human and automated graders.

### Mitigation Strategies

To control for the sim-to-real gap, we will audit a subset of the benchmark scenarios (at least two tasks from each level of difficulty but more if time permits) live on native mobile devices directly validating simulation success rates against real-world human trials. AQ scores will be evaluated using two independent LLM judges of different model families operating at zero temperature, with their ratings regularly calibrated against human expert evaluations to ensure high agreement (κ ≥ 0.85) but prevent self-bias. Finally, to prevent capability overestimation, all performance metrics are reported with 95% confidence intervals across five randomized trial seeds, explicitly contextualized by scenario boundary caveats.
