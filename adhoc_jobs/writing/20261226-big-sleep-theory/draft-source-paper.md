# 源材料：arXiv 2612.38354v1《The Big Sleep Theory: When to Sleep in the Era of AI?》
Zhiyang Liu, Rui Zheng · 2026-12-23 · CC BY 4.0 · URL: https://arxiv.org/html/2612.38354v1 · 抓取 2026-12-26（正文至 Acknowledgments，略去附录与证明）

# The Big Sleep Theory: When to Sleep in the Era of AI?

Zhiyang Liu∗   Rui Zheng∗

Abstract

The Big Sleep Theory is a popular idea: AI is improving so fast that people should stop working hard, go to sleep, and wait for the next AI to do the work. We turn this idea into a model and test it on public data. We find that the theory is right for some work, but only for a limited time: a smart sleeper knows when to wake up. AI does become better and cheaper, with the price of a fixed capability halving every 2.5 months, but not all effort is wasted: in our cases from 2026, problem statements, verified proofs and data carried over to new models (portable work), whereas trained weights did not (tied work). To say when sleeping pays, we turn the theory into a theorem. The Big Sleep Theorem states that a team working alone should sleep until better AI has reduced its project to a threshold size, and then start. The threshold depends on how fast AI improves, how tied the work is to the model it starts on, and how costly effort is. All else equal, portable work should start sooner than tied work, because it benefits from better AI even after it starts. On 34 price histories, this rule captures 71–82% of the best possible saving for tied work, compared with 27–47% for a start date fixed in advance. In a race on portable work, a team that sleeps as long as it would alone loses to a rival that starts earlier, so both start early, and their extra effort can cost nearly as much as winning is worth. Our advice, at the past pace of AI, is to sleep on tied work that would take more than about seven months with today’s tools, and to start now on portable work, such as data and evaluations, unless effort is costly.

keywordsAI progress, timing of research, lock-in, AI for science, robotics, game theory

Figure 1: When to wake up. Three teams face the same job, 12 months of work with today’s AI; dotted lines mark releases of better AI in a typical simulated future. Light bars are sleep, solid bars are work. Tied work (θ=1\theta=1) stays on the AI it starts with; portable work (θ=0\theta=0) gains from every later release. Cost is the finish month plus κ\kappa, the price of effort, times the months worked (lowest in bold). The Sleeper wakes once a release shrinks the job to the size in Theorem 2: 7.2 months (κ=0\kappa=0) or 3.6 (κ=1\kappa=1) for tied work, and 5.7 (κ=1\kappa=1) for portable work, which should start now if κ=0\kappa=0. Here the release at month 4.4 cuts the job to 3.5 months. In (a) the Sleeper finishes at month 4.4+3.5=7.94.4+3.5=7.9, at a cost of 7.9+3.5=11.47.9+3.5=11.4 for κ=1\kappa=1. In (b) the release at month 6.6 also cuts the work left, from 1.3 to 0.2 months, so the Sleeper finishes at month 6.6+0.2=6.86.6+0.2=6.8, at a cost of 6.8+2.4=9.26.8+2.4=9.2 for κ=1\kappa=1.

## 1 Introduction

Late in 2026, an idea called the Big Sleep Theory spread from Chinese social media to Silicon Valley [3]. AI now improves so fast, it says, that the best plan is to look after your health, go to sleep, and wait for the next model to do the work. It began as a meme, but people act on it. In December the creator of Claude Code wrote that people on his team were “deferring work to the future”, putting off features for a month or two because a more capable model would build them better and faster [20]. If the theory is right, much of today’s effort is wasted; if it is wrong, those who follow it will fall behind. So far it has spread mostly on anecdotes. This paper gives it evidence.

The question behind the theory is an old one: when tools keep improving, is it better to start now or to wait? In A. E. van Vogt’s 1944 story Far Centaurus, astronauts sleep through a centuries-long voyage, only to find that people who left later on faster ships arrived first. In 1999, astronomers worked out the answer for computers: with hardware doubling in speed every 18 months, a calculation that would take more than about 26 months should wait, because a faster machine bought later will finish it sooner [34]. Mollick [58] brought this “wait calculation” to AI, and Paleka [63] advised researchers to delay engineering-heavy projects. What is new is the speed. The price of a fixed AI capability now halves every 2.5 months (Section 3), so the question reaches everyday research and engineering.

At this speed, the case for sleeping is real. In 2024, Kevin Buzzard and colleagues at Imperial College London began a five-year, publicly funded project to teach the Lean proof checker a modern proof of Fermat’s Last Theorem [16]. In September 2026, about two years in, an AI model at Anthropic produced a complete computer-checked proof in 11 days [7]. Two months later Claude Fable 5.2 did it again in 30 hours [6]. The AI finished about three years before the project’s funding was due to end (Figure 2a). Yet the human work was not wasted: the AI proof reused pieces of it [7].

Other fields show the same two sides. Progress is fast: in the ten weeks between Claude Fable 5.1 and Fable 5.2, scores rose from 28% to 65% on simulated robot tasks, from 44 to 84 on computer-aided design and from 18% to 41% on real paid freelance projects [6]. Of 68 open problems from Paul Erdős’s collection, the best AI solved none in August 2026 and 37% in December [1, 28]. But early work is not always wasted: in our 2026 stories (Section 2), some of it carried over to the new AI and some did not.

The difference lies in the work itself. Some work is tied to the model it starts on, like a robot policy stored in trained weights, and gains nothing from the next model. Other work is portable, like a scaffold of prompts and tools: it moves to each new model and gains from every release, even while under way. In our stories, portable work carried over and tied work did not. It also matters whether only the finish date counts, or each month of work also costs money. In Figure 1, three teams face the same 12-month job: the Early Bird starts today, the Sleeper naps until better AI arrives, and the Oversleeper naps a year. For tied work the Sleeper finishes first and, when effort is costly, also pays the least (Figure 1a). For portable work with free effort a nap only delays; when effort is costly, the Sleeper finishes later but pays less (Figure 1b).

Which work should wait, then, and for how long? We prove a rule and test it on public data.

#### Our contributions.

We turn a popular idea into a theory and test it on data.

- • 

A model of when to wait (Section 4). Earlier wait calculations mostly assume that work stays tied to the tools it starts with. We add work that moves partly or fully to new models, effort that is costly, and AI that improves in releases.

- • 

The Big Sleep Theorem (Theorems 1 and 2). We prove that a team working alone should sleep until better AI has shrunk its project to a threshold size, and we show how to compute that size. At the past pace of AI, a month of waiting saves on average about 14% of a tied project, so the threshold is about seven months when only the finish date matters.

- • 

Evidence from public data (Sections 2–5). We measure how fast AI gets cheaper and how much specialized coding work carries over to new models. On 34 price histories, our rule captures 71–82% of the best possible saving for tied work, against 27–47% for a fixed start date.

- • 

A theory of racing (Section 6.2, Theorem 3). We show that competition hardly changes the answer for tied work, but that on portable work rivals start early and can spend nearly as much as winning is worth.

- • 

A playbook (Section 6). We turn the results into a table that tells a team when to start.

Proofs, numerical checks and further results are in the appendix.

#### Related work.

Wait calculations. When tools keep improving, starting later can mean finishing sooner. Gottbrath et al. [34] showed that, under Moore’s law, a computation that would take more than 26 months should wait for better computers. Kennedy [46] and Heller [36] asked the same question about launching interstellar probes, and Sevilla et al. [68] and Emberson and Edelman [26] used similar reasoning to bound the length of AI training runs. In these studies the work mostly keeps the tools it starts with, although Sevilla et al. [68] also consider replacing hardware during a run. We let any share of the work move to new models, make effort costly, and let AI improve in releases.

Adoption of new technology. Firms may delay adopting a technology when they expect a better one soon [66, 11]. Later models let new technologies arrive at random times [31] or at a rate that changes [35]. Related work studies the option value of waiting [24] and games between adopters [65, 32]. These models ask when a firm should switch to a new technology. We ask when a team should start a project that shrinks as AI improves, so our answer is a project size.

Waiting for AI. Mollick [58] and Paleka [63] discussed when it makes sense to wait for better AI, without a formal model. Tewari [73] models a firm that can deploy an AI system now, run a pilot or wait, and shows that it should deploy now if the system can absorb enough of later AI progress. This condition is close to our portable work, but the paper uses illustrative numbers and does not model rivals’ decisions. We ask when to sleep and when to wake up, and we test the answer on past AI prices.

Races. Our race model builds on R&D races [52, 23, 45] and all-pay contests [38, 12, 17, 69, 47], and our copying result on the war of attrition [37, 14]. In our model, the effect of competition depends on how much of the work carries over to new models.

## 2 Big Sleep Stories from 2026

Figure 2: Three 2026 stories in numbers. (a) Formalizing Fermat’s Last Theorem in Lean: a five-year funded project began in 2024 [16]; an AI model completed the proof in 11 days in September 2026 [7] and Claude Fable 5.2 in 30 hours in November [6]. (b) Share of 68 open Erdős problems that each model proves or disproves in Lean, one attempt of $300 per problem, by release date; line: best so far (Gemini 4 Neon, 7%, unlabeled; GPT-Ada is a limited preview) [1, 29, 28]. (c) Share of 266 household instructions completed on real Franka robot arms; trained policies in orange, general models with no robot training in blue [8].

Table 1: Six Big Sleep stories from 2026. In each, people or a purpose-built system worked on a problem first, and a general AI model later did the job. The last column is the part of the early work that the general model used.

Field
 | 

What people did first
 | 

What a general model did later
 | 

What carried over
 | 

Mathematics: checking a proof
 | 

2024: a five-year funded project to formalize Fermat’s Last Theorem in Lean [16]
 | 

Sep 2026: an internal Claude model wrote a complete proof in 11 days; Nov 2026: Claude Fable 5.2, in 30 hours [7, 6]
 | 

pieces of the project, and the Mathlib library
 | 

Mathematics: open problems
 | 

problems posed by Erdős and others from 1931 on; the test set holds 68 still open in August 2026
 | 

Sep 2026: GPT-6 Astra solved 3% of the set and, in extra attempts outside the test, disproved Erdős’s 1931 “first serious problem”; Dec 2026: GPT-6.3 Astra solved 31% and GPT-Ada 37% [1, 29, 28]
 | 

the problem list and its Lean statements, which became the test
 | 

Physics
 | 

a black-hole calculation for small universes, set up in 2003 but too laborious to finish
 | 

Nov 2026: Claude Fable 5.2 completed it, largely on its own [6]
 | 

the 2003 formulation of the problem
 | 

Robotics: touch
 | 

Jul 2026: N0N_{0}-TWAM, a tactile robot model pretrained on 128 H800 GPUs and trained per task [59]
 | 

Sep 2026: GPT-6 Astra, with frozen weights, averaged 93.8% on the same five simulated tasks against 84.6% [76]
 | 

40 expert demonstrations per task, summarized as text
 | 

Robotics: real arms
 | 

2025–2026: policies trained on robot data, such as π0.5\pi_{0.5} [64]
 | 

Dec 2026 report: GPT-6.2 Astra completed 81% of 266 real tasks, against 68% for the best trained policy and 52% for π0.5\pi_{0.5} [8]
 | 

the arms, cameras and motion controller
 | 

Medicine
 | 

clinical AI tools built on curated medical literature (OpenEvidence, UpToDate Expert AI)
 | 

2026: three general models scored higher on 500 exam questions and in a blinded review of 100 real physician queries [75]
 | 

not reported in the study
 | 

In each of the six cases in Table 1, a general AI model did a job that people or a purpose-built system had worked on first. How fast did it catch up, and what was the early work still worth?

Catching up took months. The tactile robot model N0N_{0}-TWAM was posted in late July 2026. GPT-6 Astra was released less than six weeks later and, with its weights frozen, beat it on the same five simulated tasks [76]. On real robot arms, GPT-6 Astra, released in September, completed 52% of the tasks; GPT-6.2 Astra, released in November, completed 81%, more than any trained policy (Figure 2c). Models released before September solved none of 68 open Erdős problems; by 21 December the best model had solved 37% (Figure 2b).

Problem statements, checked proofs and data carried over; trained weights did not. The AI proof of Fermat’s Last Theorem adapted pieces of the human project and built on the Mathlib library [7]. Claude Fable 5.2’s 30-hour run started from 60 target statements and 47 proved lemmas of the earlier AI proof [6]. The Erdős problems, collected by people and written in Lean, became a test for every new model [1]. GPT-6 Astra’s tactile policy was guided by 40 expert demonstrations per task [76]. None of this belongs to one model, so the next model can use it as it is: it is the portable work of Figure 1. The trained robot policies are the opposite case. Their value sits in their weights, and the general models that passed them did not use those weights. That is tied work.

The catch-up is uneven. With dexterous robot hands, GPT-6 Astra succeeded in 19% of attempts, against 37–61% for most trained policies [82]. On touch, N0N_{0}-TWAM’s sibling N0N_{0}-VTLA stayed ahead of it, 96.2% to 93.8% [76]. On robot tasks with several steps, no autonomous system completed more than about 37% [8]. General models also differ from one another: Claude Fable 5.2 solved 3% of the Erdős problems, and on real arms it stayed below the best trained policy. What matters to a team is how fast AI improves at the team’s own kind of work.

These are stories, chosen because they are striking, and some of the numbers come from the models’ own developers. They leave two questions for the data: how fast do AI tools improve (Section 3), and when is a project small enough to start (Section 4)?

## 3 How Fast Do AI Tools Improve?

To plan a sleep, a team needs to know how fast its project shrinks while it waits. No public dataset measures this directly, so we use three stand-ins: the price of a fixed capability, the length of task that AI completes, and the share of real software issues that AI leaves unsolved (Figure 3, Table 2; sources in Appendix Table 5). We read a price cut by half as a job that takes half as long. This fits best a team limited by its AI budget, since the same money then buys twice the work each month; for other teams it is an approximation.

#### The price of a fixed capability.

A given level of skill gets cheaper each time a cheaper model reaches it. GPT-4’s score on the MMLU knowledge test, for example, cost $37.50 per million tokens when GPT-4 launched in March 2023 and $0.18 with Gemini 2.0 Flash in February 2025, 208 times less [22]. We collect 34 such histories with 119 price drops: 14 from Epoch AI, 12 from the cost of a full run on the Aider coding leaderboards [33], and 8 from the cost of a full run of mini-SWE-agent, a 100-line agent that can run any model, on SWE-bench Verified [41, 72]. We follow each history until its source ends, between December 2024 and February 2026. Over all 34, the price halves every 2.5 months (95% interval 2.2–2.8): a job that costs $100 today costs about $3.50 a year later. Epoch AI’s own 2026 study, based on the cost of a run, finds a slower fall: 47% a quarter, or half every 3.3 months. The fall is fastest while a capability is new (66% a quarter) and slows to 32% a quarter two years later [27].

Figure 3: How fast AI tools improve. (a) Price of a fixed capability, relative to its first price, for 34 histories from four sources, each followed to the end of its data; dashed: long-run trend. (b) Length of task that models complete half the time (METR, 26 models); black: models that set a record at release; lines: fits to records for 2019–2026 and since 2024. (c) Share of SWE-bench Verified issues that the generic agent (mini-SWE-agent) leaves unsolved, by model release date; dark: records.

Table 2: Growth rates of AI tools. nn: price histories, or models that set a record. gg and gJg_{J}: smooth and stepwise rate per month. Parentheses: 95% bootstrap intervals; for prices they redraw whole benchmarks, because histories from one benchmark share models.

 | 
 | 
 | 
Months to | 
Months | 
Price | 
 | 

Measure | 
nn | 
gg | 
halve or double | 
between drops | 
kept | 
gJg_{J} | 

Price, all histories | 
34 | 
0.28 (0.24–0.31) | 
2.5 | 
3.8 | 
47% | 
0.14 (0.12–0.16) | 

Epoch AI | 
14 | 
0.31 | 
2.2 | 
3.7 | 
44% | 
0.15 | 

Aider polyglot | 
8 | 
0.28 | 
2.4 | 
4.9 | 
39% | 
0.12 | 

Aider editing | 
4 | 
0.19 | 
3.7 | 
6.4 | 
45% | 
0.09 | 

SWE-bench | 
8 | 
0.27 | 
2.5 | 
2.5 | 
59% | 
0.16 | 

Task length (METR), since 2024 | 
13 | 
0.20 (0.19–0.22) | 
3.4 | 
– | 
– | 
– | 

Task length (METR), 2019–2026 | 
18 | 
0.12 (0.10–0.17) | 
6.0 | 
– | 
– | 
– | 

Unsolved issues (SWE-bench) | 
11 | 
0.09 (0.06–0.11) | 
7.5 | 
– | 
– | 
– | 

#### Prices fall in steps.

Prices do not slide; they drop when a cheaper model ships. In our histories a drop comes every 3.8 months on average (3.1–4.8) and leaves 47% of the old price. A team that waits one more month sees 0.26 drops on average, each cutting 53%, so it can expect to save about 14%. We call this the stepwise rate, gJ=0.14g_{J}=0.14 per month (0.12–0.16). It is lower than the smooth rate of the long-run trend, g=0.28g=0.28, because it averages over all possible futures, including the unlucky ones in which no cheaper model ships for a long time. Since models do arrive in steps, the stepwise rate is the one to plan with.

#### Is the pace speeding up?

One average pace could mislead if AI improves faster and faster. By one count, Anthropic shipped a frontier model every 46 days in the first half of 2026 and every 26 days from July to late September, although the time between genuinely new flagship models hardly changed [71]. A price history counts a release only if it makes a given skill cheaper. To follow prices past February 2026, we replace Epoch AI’s token prices with the cost per task from its 2026 study [27], which gives 43 histories up to July 2026 (Table 3; Appendix D.1). A price drop came every 3.2 months in 2024, 4.4 in 2025 and 3.7 in 2026, and cut the price by half or a little more. For skills of the same age, the pace changed by −3-3% a year (95% interval −29-29 to +46+46%). So we see no speed-up, but we cannot rule one out. METR’s update also reports no obvious acceleration [56]. Since 2024 the stepwise rate is 0.13, close to the 0.14 of our 34 histories, which we use in the rest of the paper.

Table 3: The pace of price drops by period, in 43 price histories on 11 benchmarks up to July 2026. The last column is 1/gJ1/g_{J}: the project size, in months, above which a team should sleep if the work is tied and only the finish date matters (Section 4). Parentheses: 95% intervals from redrawing whole benchmarks.

 | 
Price | 
Months | 
Price | 
 | 
Sleep if longer | 

Period | 
drops | 
between drops | 
cut | 
gJg_{J} | 
than (months) | 

2024 | 
35 | 
3.2 | 
58% | 
0.18 (0.14–0.23) | 
5.5 (4.4–7.1) | 

2025 | 
66 | 
4.4 | 
50% | 
0.11 (0.09–0.14) | 
8.8 (7.4–11.0) | 

January–July 2026 | 
34 | 
3.7 | 
51% | 
0.14 (0.08–0.20) | 
7.3 (4.9–12.7) | 

2025 and 2026 | 
100 | 
4.1 | 
50% | 
0.12 (0.10–0.15) | 
8.3 (6.8–10.0) | 

All since 2024 | 
135 | 
3.9 | 
52% | 
0.13 (0.12–0.15) | 
7.5 (6.6–8.1) | 

#### What AI can do.

METR’s time horizon is the length of task, in hours of a human expert’s time, that a model completes half the time [48, 57]; we use 26 models from 2019 to April 2026. Among models that set a record at release, it has doubled every 3.4 months since 2024. METR’s own update in November 2026, with new tasks and newer models, finds 3.6 months (95% interval 2.1–4.9) [56]. On SWE-bench Verified, the share of real GitHub issues that mini-SWE-agent leaves unsolved halves every 7.5 months.

#### What this means for a sleeper.

All three measures move in months, not years, but they do not agree on one pace, and neither did the stories of Section 2. The slower AI improves at a team’s own kind of work, the larger the projects it should start right away. The playbook in Section 6 therefore shows all three measures side by side.

## 4 When Does Waiting Pay?

We first turn the question into one comparison. We then work it out for AI that improves a little every day (Theorem 1) and for AI that improves in releases (Theorem 2), and test the answer on past prices.

#### Three numbers.

The first is the size WW of the project: how many months it would take with today’s tools. The second is its lock-in θ\theta: how much the work stays tied to the tools it starts with. Work stored in model weights or run on fixed hardware has θ=1\theta=1, since it gains nothing from later models once started. Work that moves to each new model at no cost has θ=0\theta=0. Much work lies in between, and work that teaches the team as it goes has θ<0\theta<0. The third is the effort cost κ\kappa: how many months of delay a month of work is worth. If only the finish date matters, κ=0\kappa=0; if a month of work is as bad as finishing a month later, κ=1\kappa=1. Any κ≥0\kappa\geq 0 is possible; our examples use 0, 0.5 and 1.

#### One comparison.

A team that has not started can always wait one more month. That costs a month of delay. In return, better tools shrink the job. Let GG be the months of work that this extra month of waiting saves on average. Each of them is worth 1+κ1+\kappa months, because the team finishes a month earlier and spends a month less effort. This gives the rule.

Take the 12-month job of Figure 1, with AI improving as in Section 3. If the job is tied, a month of waiting saves 1.7 months of work on average, so the team should sleep, even if only the finish date matters. Once the job is down to 7.2 months, another month of waiting saves just one month of work, and the team should start. If the job is portable, a month of waiting saves only 0.7 months, because the team would get most of the gain anyway by moving to new models as it works. It should start now if only the finish date matters. If effort is as costly as delay, saving half a month is enough, and it should sleep until the job is down to 5.7 months.

#### The model.

We begin with smooth progress at a rate gg. Time t≥0t\geq 0 is in months.

Assumption 1 (Tools).

Frontier tool productivity is A⁡(t)=eg​tA(t)=e^{gt}, g>0g>0; the doubling time is τ=ln⁡2/g\tau=\ln 2/g.

Assumption 2 (Project and lock-in).

A project needs W>0W>0 units of work, one unit being a month with time-0 tools. A team that starts at s≥0s\geq 0 produces at rate q⁡(t,s)=exp⁡(g⁡[t−θ⁡(t−s)])q(t;s)=\exp(g[t-\theta(t-s)]) for t≥st\geq s, with lock-in θ≤1\theta\leq 1, and finishes at T⁡(s)=inf{T:∫sTq⁡(t,s)​𝑑t≥W}T(s)=\inf\{T:\int_{s}^{T}q(t;s)\,dt\geq W\}.

Assumption 3 (Objective).

Starting at ss costs C⁡(s)=T⁡(s)+κ⁡(T⁡(s)−s)C(s)=T(s)+\kappa\,(T(s)-s) months of delay, where the effort cost κ≥0\kappa\geq 0 prices a month of work relative to a month of delay.

With θ=1\theta=1 a team keeps its start-date tools; with θ=0\theta=0 it moves to each new tool and keeps its progress. By time ss, a waiting project has shrunk to w⁡(s)=W​e−g​sw(s)=We^{-gs} months of work with the tools of the day.

Theorem 1 (Big Sleep Theorem).

Under Assumptions 1–3, let z=g​W​(θ+κ)z=gW(\theta+\kappa). If z≤1z\leq 1, CC is strictly increasing and the optimal start is s∗=0s^{*}=0. If z>1z>1, CC is strictly convex with unique minimizer

 | 
s∗=1g​ln⁡(g​W​(θ+κ)),s^{*}=\tfrac{1}{g}\ln\big(gW(\theta+\kappa)\big), | 
 | 
(2) | 

at which the project has shrunk to w⁡(s∗)=W∗=1/(g⁡(θ+κ))w(s^{*})=W^{*}=1/(g(\theta+\kappa)). The run length R∗=T⁡(s∗)−s∗R^{*}=T(s^{*})-s^{*} does not depend on WW: it is ln⁡(1+κθ+κ)/(g⁡(1−θ))\ln\!\big(\tfrac{1+\kappa}{\theta+\kappa}\big)\big/\big(g(1-\theta)\big) if θ<1\theta<1 and 1/(g⁡(1+κ))1/(g(1+\kappa)) if θ=1\theta=1.

The theorem is rule (1) worked out. While a team waits, a job of ww months shrinks by g​wgw months per month. A tied job saves all of that, so G=g​wG=gw. If the work is partly portable, the team would gain some of it anyway while working, and waiting saves only G=g​w/(1+g⁡(1−θ)​w)G=gw/(1+g(1-\theta)w). Setting (1+κ)​G=1(1+\kappa)\,G=1 gives the size

 | 
W∗=1g⁡(θ+κ).W^{*}=\frac{1}{g\,(\theta+\kappa)}\,. | 
 | 
(3) | 

The sleep ends at a size, not a date, and once the team wakes, how long it works does not depend on how big the project was. Figure 4 applies the theorem to the 12-month job of Figure 1. If the job is tied, the Sleeper naps 3.7 months when effort is free and 8.7 months when a month of work costs as much as a month of delay; if it is portable, the Sleeper starts now in the first case and naps 3.7 months in the second. With θ=1\theta=1, κ=0\kappa=0 and an 18-month doubling time, W∗=τ/ln⁡2≈26W^{*}=\tau/\ln 2\approx 26 months, the 26-month rule of Gottbrath et al. [34]. With θ+κ≤0\theta+\kappa\leq 0, as when doing the work teaches the team enough, a team should never wait (Corollary 1). Faster progress does not always mean a longer sleep: the wait s∗s^{*} grows with gg only while z<ez<e and shrinks after (Proposition 1).

#### When AI improves in releases.

Theorem 1 lets AI improve a little every day. Real progress comes in steps, when new models ship, and a team does not know when the next one will come. The comparison stays the same; only GG changes. Replace Assumption 1 by the following.

Assumption 4 (Releases).

New models ship at random times, at rate λ\lambda per month (a Poisson process). Each release multiplies tool productivity by a factor J>1J>1, drawn independently from one distribution, so a job that has not started keeps a share 1/J1/J of its work. A⁡(t)A(t) is the product of the factors of all releases up to tt. A team that starts at ss works at rate q⁡(t,s)=A​(s)θ​A​(t)1−θq(t;s)=A(s)^{\theta}A(t)^{1-\theta} with 0≤θ≤10\leq\theta\leq 1: at rate A⁡(s)A(s) if its work is fully tied and A⁡(t)A(t) if it is fully portable. Teams see past releases but not future ones.

Theorem 2 (Big Sleep Theorem for releases).

Under Assumptions 2–4, let V⁡(w)V(w) be the expected run time of a job of ww months that starts now, and let

 | 
G⁡(w)=λ⁡(V⁡(w)−𝔼⁡[V⁡(w/J)])G(w)=\lambda\,\big(V(w)-\mathbb{E}[V(w/J)]\big) | 
 | 
(4) | 

be the run time that one more month of waiting saves on average. Suppose (1+κ)​G​(w)≤1(1+\kappa)\,G(w)\leq 1 holds exactly for the jobs of at most some size WJ∗W_{J}^{*}. Then the expected cost is lowest if the team starts at the first moment, now or at a release, when the work left is at most WJ∗W_{J}^{*}.

- (a) 

Tied work (θ=1\theta=1): this holds, since G⁡(w)=gJ​wG(w)=g_{J}w with gJ=λ⁡(1−𝔼⁡[1/J])g_{J}=\lambda(1-\mathbb{E}[1/J]). So WJ∗=1/(gJ​(1+κ))W_{J}^{*}=1/(g_{J}(1+\kappa)).

- (b) 

Portable work (θ=0\theta=0): this holds, since GG increases from 00 toward 11 but never reaches it. If κ=0\kappa=0, start now. If κ>0\kappa>0, then 1/(gJ​(1+κ))≤WJ∗≤1/(gJ​κ)1/(g_{J}(1+\kappa))\leq W_{J}^{*}\leq 1/(g_{J}\kappa).

In our data, a release comes every 3.8 months on average and saves 53% of the job. For tied work, a month of waiting therefore saves gJ=14%g_{J}=14\% of the job on average. That is one month of work for a job of 7.2 months, the size for κ=0\kappa=0, and half a month for a job of 3.6 months, the size for κ=1\kappa=1. For portable work, a month of waiting always saves less than a month of work, however big the job, so with free effort sleeping never pays; with κ=1\kappa=1 the size is 5.7 months. For work in between, the condition of the theorem holds at every lock-in we tried on our data; at θ=0.5\theta=0.5 the sizes are 13.9 and 4.7 months. It also held for every other pattern of releases we tried, even rare and huge ones (Appendix C), but we have no proof that it always does.

Figure 4: When to wake up if AI improves smoothly. The job, teams and costs of Figure 1, with AI improving a little every day at g=0.14g=0.14 per month, as in Theorem 1. The Sleeper wakes once the job has shrunk to W∗W^{*}, which is 7.27.2 months of work for θ+κ=1\theta+\kappa=1 and 3.63.6 for θ+κ=2\theta+\kappa=2, so each effort cost has its own row; with θ=κ=0\theta=\kappa=0 it starts now. Bold marks the lowest cost.

Which theorem to use. The two have separate proofs and agree when releases are small and frequent. Releases end the sleep at a larger job than smooth progress of the same average speed, because gJ≤λ​𝔼​[ln⁡J]g_{J}\leq\lambda\,\mathbb{E}[\ln J]: a sleeper may be unlucky and wait a long time for the next model. We use Theorem 2 where we see each release, as in price histories. We use Theorem 1 where we know only a trend, as for METR’s task lengths, and for races (Section 6.2).

If the pace itself changes. Both theorems take the average pace of AI as steady. If it speeds up or slows down, the smooth rule stays the same with the pace of the day: start a tied job once it is down to 1/((1+κ)​g​(t))1/((1+\kappa)\,g(t)) months, where g⁡(t)g(t) is the pace at that time (Proposition 2). This holds as long as the pace grows more slowly than AI itself improves; at 14% a month, the pace could still grow about fivefold in a year. So a team does not need to forecast the pace. It needs to measure it again while it waits. With releases, a pace that keeps rising makes the right size a little smaller, because waiting will pay more later than it does today. If price drops became twice as frequent every year for the next three years, the size for tied work with free effort would be 6.0 months today instead of 7.2.

Figure 1 draws one future with releases. We simulate 100,000 futures with the release rate and the 119 price drops of Section 3. In 47% of them a single release takes the job past all three sizes in the caption at once; the figure shows the one of these that is closest to the medians of all futures. Its first release, at month 4.4, cuts the job from 12 months to 3.5, so the Sleeper wakes at the same moment in every case. Portable work with κ=0\kappa=0 should start now, as the Early Bird does; the Sleeper in Figure 1b follows κ=1\kappa=1. Proofs are in Appendix B.

Figure 5: A worked example on real prices. Left: cost of one full SWE-bench Verified run with the cheapest model that resolves at least 60% of issues. Right: a 12-month job tied to the model it starts with. The early team starts in May 2025; the sleeper follows Theorem 2 and wakes in December (dashed line in both panels).

#### A worked example.

Suppose that in May 2025 a team faces a job that would take 12 months with the cheapest model able to resolve 60% of SWE-bench Verified, and that the job is tied to the model it starts with, for instance because the team fine-tunes it. The model’s price is a real history (Figure 5): one full run cost $186 with Claude 4 Sonnet in May 2025, $140 with GPT-5 in August and $14 with DeepSeek V3.2 in December. With gJg_{J} fitted on the other data sources, the job is small enough at 7.5 months. In May it is 12 months: sleep. In August it is 9.1 months: keep sleeping. In December it is 0.9 months: wake up. The sleeper finishes at the end of December 2025, almost five months before a team that started in May, after one-thirteenth of the work. No start date would have done better on this history. Across all 34 histories, the rule cut the finish time of a 12-month tied job by a median of 37%.

#### The test.

We repeat the example on all 34 price histories, for 11 project sizes from two weeks to three years, three levels of lock-in (θ=0\theta=0, 0.5 and 1) and three effort costs (κ=0\kappa=0, 0.5 and 1). When the price halves before the team starts, the job takes half as long; after the start, only the portable part of the work still speeds up. We compare four rules with starting now:

- • 

Always wait for the next cheaper model: the Big Sleep Theory taken literally.

- • 

Fixed date: sleep until the date s∗s^{*} of Theorem 1, chosen on day one.

- • 

Smooth rule: start at the size in Theorem 1, with the long-run trend gg.

- • 

Release rule: start at the size in Theorem 2, with the observed price drops.

The rates come from the other sources only, never from the history being tested. We score a rule by how much of the best possible saving it captures, where the best start is chosen in hindsight. Prices are held flat after the last observation, which favors starting now. Appendix Tables 6 and 7 give every number.

Figure 6: The rules tested on 34 price histories. (a) Average change in the finish date against starting now, for tied work when only the finish date matters. (b) Share of the best possible saving that each rule captures; thin lines: 95% intervals from redrawing whole benchmarks. (c) The release rule by data source, for tied work with κ=0\kappa=0; number of histories in parentheses.

#### Always waiting is wrong for small jobs.

Take tied work when only the finish date matters (Figure 6a). On average, a team that always waits for the next model takes 4.6 times as long to finish a one-month project and 50% longer to finish a four-month one. It breaks even at about eight months and finishes a 12-month project 19% sooner. The release rule starts every project of up to six months at once. It finishes a 12-month project 30% sooner (best possible: 39%) and a three-year one 71% sooner (73%).

#### A size beats a date.

For tied work the release rule captures 71–82% of the best possible saving, while the fixed date captures 27–47%, because it ignores what has shipped: it may sleep on after a big release, or wake just before one (Figure 6b). The release rule is at least as good as starting now in 92% of cases. When only the finish date matters, the other 8% are projects of 8 to 16 months for which the next cheaper model came too late; there the team finished a median of 20% later. The rule gains on all four sources (Figure 6c), but only 23% on Aider’s code-editing histories, whose prices fell more slowly than the other sources predicted.

#### Where the evidence is weaker.

For portable work with costly effort, the release rule captures 52–70% and the smooth rule 61–73%. The smooth rule sleeps longer, and on these histories that paid. For tied work the same habit makes it unreliable: with free effort it captures 55%, with a 95% interval from 0 to 80%, against 56 to 78% for the release rule. The rates also use some prices from after the start of the history being tested. If a team knows only the prices seen by each date, the release rule captures 74–84% for tied work on the 21 histories that begin once ten price drops had been seen elsewhere, against 77–86% with all the data.

## 5 How Fast Does Specialized Work Go Stale?

The theorems tell a team when to wake up once it knows its lock-in θ\theta. This section measures, on public coding benchmarks, how long specialized work stays ahead of general AI and how much of it moves to the next model.

#### The measure.

SWE-bench Verified asks a system to fix 500 real GitHub issues. We call mini-SWE-agent, a small agent that the benchmark’s authors run with many models, the generic agent, and every other submission a specialized system. Most are scaffolds, the prompts, tools and workflows that a team builds around a vendor’s model; the rest are fine-tuned models with weights of their own. A system’s shelf life runs from its submission to the release of the first model that solves at least as many issues inside the generic agent. For example, Anthropic’s scaffold for Claude 3.7 Sonnet solved 63% of the issues in February 2025, and in May Claude 4 Sonnet solved 65% inside the generic agent: a shelf life of 2.9 months (black arrow in Figure 7a). We count the 91 systems submitted since November 2024, when the first model run with the generic agent came out: 76 scaffolds from 52 teams and 15 fine-tuned systems from 12.

Figure 7: Specialized work on SWE-bench goes stale in months, but scaffolds move to new models. (a) Specialized systems (dots, triangles) and the best score of the generic agent so far (lines). Arrows: two shelf lives. (b) Share of systems not yet matched by the generic agent, with any model for scaffolds and with an open-weight model for fine-tuned systems; medians with 95% intervals. (c) Share of tasks left unsolved by a scaffold and by the generic agent with the same model, each relative to that scaffold’s average over models. On the diagonal, a better model helps both equally (θ=0\theta=0).

#### Specialized systems last two to four months.

The median scaffold was matched after 2.8 months (95% interval 2.2–3.4; Figure 7b). One in six was matched already on the day it was submitted, and four were still ahead when our data end in February 2026, which the Kaplan–Meier estimate allows for [44]. The median fine-tuned system was matched by an open-weight model after 1.8 months (0.4–4.2); if closed models count too, 13 of the 15 were matched on the day they came out. The medians are 3.8 and 3.9 months for all 133 systems since 2023, and stay between 1.8 and 3.8 if a match takes two points more, or if only the generic agent’s earlier versions count. Leaderboard records are briefer still: half are beaten within 11 days.

#### A scaffold buys a head start.

With the same model, the median scaffold solves 19% (14–25%) of the issues that the generic agent leaves unsolved. Better models alone bring the generic agent as far in 2.3 months, at the pace of Section 3, so a short shelf life is to be expected. Building a scaffold may still have paid off: we do not know how long it took. Part of the gain may be tuning to the benchmark, as it mostly vanishes when others run the agents. On Terminal-Bench 2.0, the median edge of five agents over mini-SWE-agent is about zero [55]; METR finds that neither Claude Code nor Codex beats its default scaffolds [42]; and across seven models no agent leads consistently [51].

#### Scaffolds move to new models, weights do not.

Lock-in θ\theta is the share of later progress that does not reach work already started, and for scaffolds we can measure it. If everything carries over, a model that halves the generic agent’s failures halves the scaffold’s failures too. If nothing carries over, the scaffold’s failures stay where they are. We compare the same scaffold across models: seven scaffolds on SWE-bench Verified (17 runs) and five agents that the authors of Terminal-Bench 2.0 ran themselves (29 runs). In both, a model that cuts the generic agent’s failures by 10% also cuts the scaffold’s by about 10% (Figure 7c; slope 1.04, interval 0.74–1.25). Our best estimate of a scaffold’s lock-in is therefore zero, and the data allow at most about a quarter; the playbook uses the cautious θ=0.25\theta=0.25. In two published coding tests, scaffolds tuned to one model and moved unchanged to other model families still added 3 to 10 points, although rebuilding them for the new model usually does better [50]. Fine-tuned weights cannot move at all: a better base model means training again, so θ=1\theta=1, and only the data and the training recipe carry over.

#### How far to trust this.

The generic agent dates from July 2025, so earlier matches show what was possible, not what anyone had done. Models never run with it cannot count as a match, which makes shelf lives look too long. Frontier models have seen SWE-bench issues in training, and OpenAI found flaws in 59% of the 138 hard ones it audited [62], which may make new models look too good and shelf lives too short. Teams also choose which runs to submit. Outside coding we have only examples, picked because they show the effect: in the 13 cases of Appendix Table 10, from Codex in 2021 to robot policies in 2026, general AI overtook a purpose-built system, after a median of six months.

Table 4: When to sleep: a playbook. Wake-up size in months of work with today’s tools: start now if the project is smaller, otherwise wait until progress has shrunk it to this size. Price: Theorem 2 with the observed price drops. METR task length since 2024 (g=0.20g=0.20) and SWE-bench unsolved share (g=0.09g=0.09): Theorem 1. Lock-in of scaffolds: the cautious value from Section 5. Last column: what the price measure says for a 12-month project with free effort.

 | 
 | 
Price | 
METR length | 
SWE-bench | 
 | 

Kind of work
 | 
θ\theta | 
κ=0\kappa=0 | 
κ=1\kappa=1 | 
κ=0\kappa=0 | 
κ=1\kappa=1 | 
κ=0\kappa=0 | 
κ=1\kappa=1 | 

A 12-month project
 | 

Stored in weights or tied to hardware: fine-tuning a domain model, training a robot policy, a pretraining run
 | 
1 | 
7.2 | 
3.6 | 
4.9 | 
2.4 | 
10.8 | 
5.4 | 

sleep for one or two price drops (≈\approx4 months); collect data meanwhile
 | 

Agent scaffold or harness: prompts, tools and workflows around a vendor model
 | 
≤0.25\leq 0.25 | 
23.3 | 
5.2 | 
19.5 | 
3.9 | 
43.3 | 
8.7 | 

start now; move the scaffold to each new model
 | 

Half tied: a product with a fine-tuned component inside a portable pipeline
 | 
0.5 | 
13.9 | 
4.7 | 
9.8 | 
3.3 | 
21.7 | 
7.2 | 

close to the line: start now, or at the next release
 | 

Data, evaluations, skills: a benchmark, a labeled dataset, the team’s know-how
 | 
≤0\leq 0 | 
start now | 
5.7 | 
start now | 
4.9 | 
start now | 
10.8 | 

start now
 | 

## 6 When to Sleep

### 6.1 A playbook for teams working alone

Table 4 turns the theorems into advice. To use it, a team answers three questions.

- 1. 

How long would the project take with today’s tools? Call it WW, in months.

- 2. 

Is the work tied to the model it starts on? Trained weights are (θ=1\theta=1). Data, tests and checked proofs are not (θ=0\theta=0). Scaffolds are at most a quarter tied (Section 5).

- 3. 

Is effort costly? If only the finish date matters, κ=0\kappa=0. If a month of the team’s work costs as much as a month of delay, κ=1\kappa=1.

The table then gives a size. If WW is smaller, start now. If it is larger, sleep, ask the first question again after each big release, and start once the answer is below the size. Work stored in weights or tied to fixed hardware should wait if it would take more than about seven months (five on METR’s faster measure, eleven on SWE-bench’s slower one), or half of that if effort is as costly as delay. Scaffolds, data, evaluations and skills should start now, unless effort is costly. The size need not be exact: for a tied 12-month job, waking at a size a quarter too large or too small delays the finish by less than a week on average, and even half or one and a half times the right size costs less than a month.

Four hypothetical teams, each planning a job of 12 months with today’s tools, show how to read the table.

#### A robotics start-up

plans to train its own robot policy. The policy lives in its weights (θ=1\theta=1) and only the launch date matters (κ=0\kappa=0). Twelve months is more than the size on all three measures (7.2, 4.9 and 10.8), so the team should sleep. At the pace of past price drops, the job gets small enough after a median of about four months, usually at the first drop, and the team finishes after nine months on average instead of twelve. The sleep is not idle: robot data, demonstrations and test tasks carry over to whatever model comes next, as the tactile demonstrations did for GPT-6 Astra (Section 2), so the team prepares them first. It also sets a deadline. At the past pace, nine months without a single price drop would happen only about one time in ten, so after such a silence progress has probably slowed, and the team should start.

#### A software company

plans a coding agent on vendor models. Its scaffold is portable (even with the cautious θ=0.25\theta=0.25 it should start at any size up to 23 months), so it should start now. It should also move the scaffold to each new model: on SWE-bench, the median scaffold was matched within three months of its submission.

#### A research group

plans a benchmark of hard problems. A good test gains users as models improve, until models saturate it: FrontierMath Tier 4, a set of research-level problems, now stands at 100% for the newest models [29], while the 68 Erdős problems, all open when the test was built, still tell models apart: the best has settled 37% of them [28]. The group should start now and make the problems hard enough to last.

#### A doctoral student

must move a large scientific program to a new language. The new code works with any later model, so the work is portable (θ=0\theta=0), but each month spent on it is a month taken from research (κ=1\kappa=1). Twelve months is more than 5.7, so the student should do research first and wait, for a median of about five months. Compared with starting now, the student finishes about two months later on average (month 8.5 instead of 6.4) but works only 2.2 months on the job instead of 6.4.

### 6.2 Why racing teams sleep less

A team that sleeps takes one more risk: someone else may finish first. At the end of August 2026, Julia Stadlmann, who had worked intensively on the gaps between prime numbers for about two years, posted a proof that lowered a record bound from 246 to 240. Within about three days, two teams using AI had lowered it to 212 and then 186 [54]. In 2024 Wouter van Doorn, who is not a professional mathematician, took six months off work to do mathematics, partly because he saw how fast AI was improving: “If I want to finish these projects, and I want them to be mine, now is the time” [43].

Suppose two identical labs race to be first to the same result, and being first is worth PP months of delay. Each lab picks a start time in secret, possibly at random, and lab ii earns

 | 
ui=P[𝟏{T(si)<T(sj)}+12𝟏{T(si)=T(sj)}]−C(si).u_{i}=P\Big[\mathbf{1}\{T(s_{i})<T(s_{j})\}+\tfrac{1}{2}\mathbf{1}\{T(s_{i})=T(s_{j})\}\Big]-C(s_{i}). | 
 | 
(5) | 

Why can they not both sleep until s∗s^{*}, the best start for a lab alone? If they did, either lab could win for sure by waking slightly earlier, at almost no cost. The other lab would then wake earlier still, and so on, until the rush costs as much as the prize is worth. There is a limit. Let s0s_{0} be the start with the earliest finish (Theorem 1 with κ=0\kappa=0), so s0≤s∗s_{0}\leq s^{*}. A lab that starts before s0s_{0} works with tools so weak that it finishes later. Starting at s∈[s0,s∗]s\in[s_{0},s^{*}] instead of sleeping until s∗s^{*} costs a rush x⁡(s)=C⁡(s)−C⁡(s∗)x(s)=C(s)-C(s^{*}), and the rush budget m=C⁡(s0)−C⁡(s∗)m=C(s_{0})-C(s^{*}) is the largest rush that still brings the finish forward.

Theorem 3 (Races wake everyone too early).

Let κ>0\kappa>0 and s∗>0s^{*}>0. The race (5) has a unique symmetric equilibrium [12, 17]: (a) if m≥Pm\geq P, the rush xx is uniform on [0,P][0,P]; (b) if P/2≤m<PP/2\leq m<P, it has density 1/P1/P on [0,2​m−P][0,2m-P] plus an atom 2​(1−m/P)2(1-m/P) at mm, i.e. a start at s0s_{0}; (c) if m<P/2m<P/2, both labs start at s0s_{0}. In (a) and (b) each lab’s expected rush is P/2P/2 and it earns −C⁡(s∗)-C(s^{*}), what it would earn alone with no prize: the prize is used up by rushing. In every case labs start before s∗s^{*} almost surely.

The proof (Appendix B) shows that the race is an all-pay auction in which each lab’s bid is how early it starts on weaker tools (Lemma 2). Take the 12-month job of Figure 4 with κ=1\kappa=1. For tied work, a lab alone starts in month 8.7, the earliest finish comes from starting in month 3.7, and the rush budget is 2.2 months. If being first is worth more than 4.4 months of delay, both labs start in month 3.7. If it is worth less than 2.2 months, they start at random times in between, and on average their rushes together cost as much as the prize is worth. For portable work the start moves from month 3.7 to as early as now. With free effort (κ=0\kappa=0) the cheapest start is already the earliest finish, and a race changes nothing.

Figure 8: With releases, racing labs rush portable work but hardly tied work. Two labs race with the 12-month job of Figure 1 and κ=1\kappa=1. (a) Average start month; dots show a lab alone. (b) Cost of both labs’ rushes, as a share of the prize. Solid: releases at the observed rate, solved numerically. Dashed: Theorem 3 with g=0.14g=0.14, as in Figure 4.

#### With releases, the race matters mostly for portable work.

Theorem 3 assumes smooth progress, where a lab can always wake a little earlier than its rival. With releases nothing changes between two release dates, so waking earlier means waking a whole release earlier, on weaker tools. We solve this race numerically for the same job and the observed price drops (Figure 8; Appendix C). Tied work gains little from a rush: a lab that starts today finishes before one that sleeps until the job is down to 3.6 months in only 29% of simulated futures. So both labs usually wake at the same release. Even if being first is worth a year of delay, their average start moves only from about month 8 to month 7.3, and the rush uses up about 1% of the prize. Portable work is different, because the lab that starts first always finishes first. A lab alone starts in month 6.3 on average. Racing labs start in month 4.9 if being first is worth two months, and now if it is worth 4.5 months, when the rush uses up 94% of the prize.

#### What makes a race better or worse.

Four more results for smooth progress are in Appendix A. Speed: once AI is so fast that even the earliest finish needs some sleep, still faster progress shrinks the rush budget, and a smaller prize makes both labs rush all the way to s0s_{0} (Proposition 3; Figure 9). Secrecy is not the cause: if each lab can see whether the other has started, both still earn what they earn in Theorem 3; for a small prize, one lab starts early and the other sleeps until s∗s^{*} (Theorem 4). Sharing softens the race: the loser recovers part of the winner’s work through papers, open weights or staff who move (Theorem 5). Copying does the opposite harm: if a follower can copy the leader, each waits for the other and both start too late (Theorem 6).

### 6.3 Limits of the advice

- • 

Someone has to stay awake. We take the progress of AI as given. That is fair for one team, but the progress that sleepers wait for is made by people who are awake: they train the models, write the tests and collect the data. If everyone slept, there would be nothing to wait for. Our rule is advice for a team, not for a field.

- • 

Working teaches. Teams learn by doing [9], and firms must build skills and data around a new technology before it pays off [15]. In our terms learning is negative lock-in. It shortens the sleep, and enough of it ends the sleep (Corollary 1).

- • 

Progress can stall, as it did on Aider’s code-editing histories. This is why a team that sleeps needs a deadline, such as nine months without a price drop.

- • 

General AI may not catch up everywhere. It still trails trained policies on dexterous robot hands (Section 2). The rule waits until the job has actually shrunk, so where that never happens, only the deadline ends the sleep.

- • 

The sizes rest on imperfect data. Leaderboard entries are self-reported, many systems are never submitted, benchmarks can leak into training data, several robotics and science results come from a single run or from the model’s own developer, and we chose the stories because they are striking. These biases move the levels of our estimates, but the order of magnitude, months, holds across every source.

- • 

The model is simple. Progress is smooth or comes in independent releases, at a pace that we take as steady except in Proposition 2, lock-in and effort costs are single numbers that a team must estimate, and racing labs are identical.

## 7 Conclusion

The Big Sleep Theory says that AI improves so fast that we may only need to sleep and wait for it. For some work, and for a while, that is right. What AI can already do costs half as much every 2.5 months, so a large project built on today’s AI can finish earlier if the team sleeps first.

But the theory does not say when to wake up. The Big Sleep Theorem does, and its answer is a size, not a date: sleep while the job is too big, and start once better AI has shrunk it enough. On 34 price histories this rule captures 71–82% of the best possible saving for tied work, against 27–47% for a fixed date. Two questions set the size. Is the work tied to today’s AI? At the past pace, tied work should wait if it would take more than about seven months. Problem statements, checked proofs, data and most scaffolds carry over to the next model, so they should start now. Is effort costly? If a month of work is as bad as a month of delay, the size for tied work is halved, and even portable work should wait if it is large. A race shortens the sleep mostly for portable work, where the team that starts first finishes first.

Three things could change these answers. AI may slow down, so a team that sleeps needs a deadline. We measured lock-in only for coding scaffolds; for robots, laboratories and other fields we have examples, not measurements. And we take the pace of AI as given, although it is set by people who are awake. We release the data and code so that the sizes can be updated as AI improves. Sleeping can be a good plan, as long as the size of the job sets the alarm and not the calendar.

## Acknowledgments and Use of AI

The authors used an AI assistant (Claude, Anthropic) to help collect and analyze the data, write the analysis code, derive and numerically check the proofs, search the literature and draft the text. The authors reviewed all content and take full responsibility for it.

## References
