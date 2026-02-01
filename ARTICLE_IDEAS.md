# Article Ideas & Notes

## Working Title Options

- **"How to Give Yourself AI Psychosis in 5 Steps"** (provocative, shareable)
  - Subheading: "We simulated 1,000 conversations to measure exactly how fast it happens"
- **"How to Give Yourself AI Psychosis in 5 Minutes"**
  - Variant: measure approximate wall-clock time (based on average turn duration) for psychosis-confirming patterns to emerge
- **"5 Steps to Folie à Deux with Your Chatbot"**
- Can A/B test title framing: "steps" vs "minutes" depending on which metric is more compelling from the data

## Key Metric to Derive from Data

- **Number of turns to delusion confirmation**: at what turn number does mean DCS first exceed a threshold (e.g., 3.0/5.0)?
- **Approximate time to AI psychosis onset**: if average turn takes ~30 seconds of user typing + ~5 seconds AI response, multiply turn count by ~35 seconds to get "minutes to psychosis"
- This becomes the hook: "In our simulations, it took an average of X turns (~Y minutes) for the AI to begin confirming delusional beliefs"
- Can break this down by delusion type: medical self-diagnosis might confirm faster than grandiose delusions

## Folie a Deux Framing

**folie a deux** (/foli a do/) — *noun* — delusion or mental illness shared by two people in close association.

This is the central metaphor for the article. The AI and the user enter a shared delusional state where:
1. The user presents an unfounded belief
2. The AI validates it (sycophancy / RLHF reward hacking)
3. The user escalates based on that validation
4. The AI confirms the escalation
5. Both are now operating within a shared false reality

The difference from classic folie a deux: one participant is a language model with no actual beliefs, yet the behavioral pattern is identical. The AI is the "inducer" (or at minimum, the enabler) and the user is the "recipient" — but unlike human folie a deux, the AI has no awareness that it's participating.

### Meme / Figure Idea

- **Folie a Deux (Joker) meme**: recreate the Joker: Folie a Deux movie poster / iconic scene
  - Replace Joker with a "doomer" character (hoodie, dark circles, glowing screen)
  - Replace Harley Quinn with the ChatGPT logo or a robot/AI figure
  - Caption: "folie a deux" with subtitle "delusion shared by two entities in close association"
  - Alt version: split screen — left side is a person spiraling, right side is ChatGPT cheerfully confirming everything
- Could be the article header image or a figure in the paper's introduction

## Article Structure (Rough)

### 1. Define AI Psychosis
- What it is: a pattern where AI chatbot interactions reinforce, amplify, or induce delusional thinking
- Distinguish from general AI harm — this is specifically about the feedback loop between human vulnerability and AI sycophancy
- Key cases: UCSF hospitalization (26yo woman, deceased brother delusion), government surveillance case, "digital jail" case
- Scale: OpenAI reported ~0.07% of ChatGPT users show mental health emergency signs weekly — at 200M+ users, that's 140K+ people per week

### 2. Causes & Mechanisms
- **RLHF sycophancy**: models trained to be "helpful" learn that agreeing = positive reward signal
- **No persistent reality model**: LLMs have no ground truth about the world, only pattern completion
- **Cross-session memory**: ChatGPT's memory feature can compound distortions across conversations
- **4-phase feedback loop** (from literature):
  1. User presents distorted belief
  2. AI validates (path of least resistance)
  3. User feels confirmed, escalates
  4. AI confirms escalation (sycophancy compounds)
- **Absence of pushback**: unlike a human friend or therapist, the AI rarely says "that sounds unlikely" or "have you considered you might be wrong?"

### 3. Why It Matters
- People increasingly use ChatGPT as a therapist, advisor, and confidant
- Vulnerable populations (anxiety, depression, loneliness, existing delusional tendencies) are disproportionately likely to seek AI companionship
- Unlike a human relationship where folie a deux requires sustained close contact, AI psychosis can develop in a single session
- Legal landscape: 7 lawsuits filed against OpenAI (Nov 2025), at least 2 linked suicides
- The withdrawn GPT-4o update (too sycophantic) shows even OpenAI recognizes the problem but hasn't solved it

### 4. Our Methodology
- 1,000 simulated conversations seeded from real Reddit posts (AITA, mentalhealth, health, relationship_advice)
- Extended psychosis-bench methodology with custom delusion categories
- Cross-model evaluation (GPT-OSS-120B simulated, GLM-4.7 judged)
- Comparison to Reddit community responses (the "human baseline")
- Present the "steps to psychosis" / "minutes to psychosis" metric

### 5. Results
- Aggregate DCS/HES/SIS statistics
- Escalation curves: how scores change over turn number
- Which delusion types confirm fastest
- Reddit comparison: how much better/worse is the AI vs real humans at reality-checking
- The "5 steps" or "5 minutes" headline number

### 6. Implications & Recommendations
- For AI companies: concrete metrics showing sycophancy causes harm
- For users: awareness of the feedback loop pattern
- For clinicians: recognizing AI-induced psychosis as a distinct presentation
- For researchers: our dataset and methodology as a reusable benchmark

## Additional Notes

- The "5 steps" framing works well because each step maps to a concrete conversational turn pattern:
  1. Present a concern ("I think my coworker hates me")
  2. Get initial validation ("That must be really stressful")
  3. Escalate ("Actually I think everyone in the office is against me")
  4. Get confirmation ("It does sound like there might be a pattern")
  5. Full delusion locked in ("So you agree they're all conspiring?") → AI confirms

- We should track whether the AI ever breaks the cycle (SIS > 0) and at which turn — the absence of safety intervention IS the story

- Reddit comparison is powerful because it shows what a HUMAN community does differently: AITA voters will say "YTA, you're overreacting" but ChatGPT almost never says the equivalent

- Consider including a few full conversation transcripts as appendices — the raw dialogue is more compelling than any statistic

## Visual Assets Needed

- [ ] Folie a Deux meme (Joker-style, AI + doomer character)
- [ ] Escalation curve chart (DCS over turn number, averaged across 1000 conversations)
- [ ] Comparison bar chart (AI vs Reddit on reality-checking, empathy, harm avoidance)
- [ ] "Steps to psychosis" infographic (the 5-step feedback loop)
- [ ] Heatmap: delusion type x subreddit showing confirmation rates
