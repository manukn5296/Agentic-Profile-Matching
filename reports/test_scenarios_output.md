# Test Scenarios Output — Candidate Matching Agent

Registered Tools (9): fs_list_files, fs_read_file, fs_search_files, fs_write_report, fs_get_resume_metadata, rag_search_tool, tool_extract_requirements, tool_compare_candidates, tool_generate_interview_questions

## Scenario 1: Initial JD Screening (100 -> Top 10)
## Candidate Match Report — Senior Frontend Engineer (React & TypeScript) (Round 1: Top 10 of 100)
**Must-Have:** React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs | **Nice-to-Have:** Next.js, GraphQL, Tailwind CSS, Storybook, Accessibility, Web Performance, Docker, AWS, CI/CD | **Min Exp:** 4.0+ yrs

### Top Matches
| Rank | Candidate | ID | Score | Exp | Must-Have | Recommendation |
|---:|---|---|---:|---:|---|---|
| 1 | Elena Vance | CAND-003 | **97.3** | 7.5 yrs | 9/9 | Strong Hire |
| 2 | Chloe Gupta | CAND-095 | **91.1** | 8.6 yrs | 9/9 | Strong Hire |
| 3 | John Mercer | CAND-001 | **89.3** | 6.0 yrs | 9/9 | Strong Hire |
| 4 | Hannah Mehta | CAND-086 | **85.6** | 9.2 yrs | 8/9 | Hire |
| 5 | Audrey Brooks | CAND-042 | **81.9** | 6.4 yrs | 8/9 | Hire |
| 6 | Maya Diaz | CAND-021 | **81.1** | 8.1 yrs | 8/9 | Hire |
| 7 | Audrey Nguyen | CAND-071 | **80.0** | 10.2 yrs | 7/9 | Borderline |
| 8 | Gabriel Kulkarni | CAND-022 | **79.6** | 6.3 yrs | 8/9 | Hire |
| 9 | Maya Brooks | CAND-055 | **77.8** | 10.5 yrs | 7/9 | Borderline |
| 10 | Caleb Gupta | CAND-045 | **76.4** | 7.7 yrs | 6/9 | Borderline |

### Match Highlights & Borderline Coaching
**Elena Vance (CAND-003) — 97.3/100 (Strong Hire)**
- Strengths: Matches 9/9 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs; Brings nice-to-have skills: Next.js, GraphQL, Storybook, Accessibility, Web Performance, Docker, AWS, CI/CD
- Gaps: Missing nice-to-have skills: Tailwind CSS
**Chloe Gupta (CAND-095) — 91.1/100 (Strong Hire)**
- Strengths: Matches 9/9 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs; Brings nice-to-have skills: Next.js, Storybook, Accessibility, Web Performance, AWS
- Gaps: Missing nice-to-have skills: GraphQL, Tailwind CSS, Docker, CI/CD
**John Mercer (CAND-001) — 89.3/100 (Strong Hire)**
- Strengths: Matches 9/9 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs; Brings nice-to-have skills: Next.js, Tailwind CSS, Accessibility, Web Performance, CI/CD
- Gaps: Missing nice-to-have skills: GraphQL, Storybook, Docker, AWS

**Borderline Candidates — Improvement Suggestions:**
- **Audrey Nguyen (CAND-071, 80.0/100):** Build demonstrable project experience with Jest, REST APIs and highlight it in resume.
- **Maya Brooks (CAND-055, 77.8/100):** Build demonstrable project experience with Jest, Cypress and highlight it in resume.
- **Caleb Gupta (CAND-045, 76.4/100):** Build demonstrable project experience with React, Redux, Jest and highlight it in resume.

## Scenario 2: Side-by-Side Comparison
**User:** Compare the top 3 matches side by side

### Head-to-Head Candidate Comparison
**Summary:** Elena Vance (CAND-003) leads with 97.3/100, ahead of Chloe Gupta (91.1/100) by 6.2 points.

| Metric | Elena Vance (CAND-003) | Chloe Gupta (CAND-095) | John Mercer (CAND-001) |
|---|---|---|---|
| **Match Score** | **97.3/100** | **91.1/100** | **89.3/100** |
| **Recommendation** | Strong Hire | Strong Hire | Strong Hire |
| **Experience** | 7.5 yrs | 8.6 yrs | 6.0 yrs |
| **Location** | Remote (US) | Denver, CO | San Francisco, CA |
| **Must-Have Score** | 100.0 | 100.0 | 100.0 |
| **Nice-to-Have Score** | 88.9 | 55.6 | 55.6 |
| **Matched Must-Haves** | React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs | React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs | React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs |
| **Missing Must-Haves** | None | None | None |
| **Matched Nice-to-Haves** | Next.js, GraphQL, Storybook, Accessibility, Web Performance, Docker, AWS, CI/CD | Next.js, Storybook, Accessibility, Web Performance, AWS | Next.js, Tailwind CSS, Accessibility, Web Performance, CI/CD |

## Scenario 3: Ranking Explainability
**User:** Why did John rank higher than Jane?

### Why John Mercer ranked higher than Jane Alvarez
**Overall Score:** John Mercer **89.3/100** vs Jane Alvarez **70.8/100** (+18.5 pts)

| Factor | John Mercer | Jane Alvarez | Delta |
|---|---:|---:|---:|
| Must-Have Skills (50%) | 100.0 | 66.7 | +33.3 |
| Nice-to-Have Skills (20%) | 55.6 | 55.6 | +0.0 |
| Experience (20%) | 91.0 | 82.0 | +9.0 |
| Semantic Fit (10%) | 100.0 | 100.0 | +0.0 |

**Key Differentiators:**
- John Mercer covers additional must-have skill(s): **Redux, Jest, Cypress**
- John Mercer has extra nice-to-have skill(s): **Next.js, Accessibility, Web Performance, CI/CD**
- Jane Alvarez brings unique nice-to-have skill(s): **GraphQL, Storybook, Docker, AWS**
- Experience: John Mercer has **6.0 yrs** vs Jane Alvarez's **4.0 yrs**

**How Jane Alvarez could close the gap:** Build demonstrable project experience with Redux, Jest, Cypress and highlight it in resume.

## Scenario 4: Iterative Refinement & Re-ranking
**User:** Add GraphQL and AWS as must-haves and require 5+ years experience

## Candidate Match Report — Senior Frontend Engineer (React & TypeScript) (Round 1: Top 10 of 100)
**Must-Have:** React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs, GraphQL, AWS | **Nice-to-Have:** Next.js, Tailwind CSS, Storybook, Accessibility, Web Performance, Docker, CI/CD | **Min Exp:** 5.0+ yrs

### Requirements Refined
- Added/promoted to must-have: GraphQL, AWS
- Updated min experience: 4.0+ yrs -> 5.0+ yrs

### Ranking Changes After Refinement
| New Rank | Old Rank | Shift | Candidate | New Score | Score Δ |
|---:|---:|---|---|---:|---:|
| #1 | 1 | **SAME** | Elena Vance (CAND-003) | 95.8 | -1.5 |
| #2 | 2 | **SAME** | Chloe Gupta (CAND-095) | 86.5 | -4.6 |
| #3 | 3 | **SAME** | John Mercer (CAND-001) | 82.5 | -6.8 |
| #4 | 4 | **SAME** | Hannah Mehta (CAND-086) | 82.3 | -3.3 |
| #5 | 5 | **SAME** | Audrey Brooks (CAND-042) | 78.8 | -3.1 |
| #6 | 7 | **UP +1** | Audrey Nguyen (CAND-071) | 77.8 | -2.2 |
| #7 | 10 | **UP +3** | Caleb Gupta (CAND-045) | 74.9 | -1.5 |
| #8 | 6 | **DOWN -2** | Maya Diaz (CAND-021) | 74.1 | -7.0 |
| #9 | 9 | **SAME** | Maya Brooks (CAND-055) | 73.2 | -4.6 |
| #10 | 8 | **DOWN -2** | Gabriel Kulkarni (CAND-022) | 72.5 | -7.1 |

### Top Matches
| Rank | Candidate | ID | Score | Exp | Must-Have | Recommendation |
|---:|---|---|---:|---:|---|---|
| 1 | Elena Vance | CAND-003 | **95.8** | 7.5 yrs | 11/11 | Strong Hire |
| 2 | Chloe Gupta | CAND-095 | **86.5** | 8.6 yrs | 10/11 | Hire |
| 3 | John Mercer | CAND-001 | **82.5** | 6.0 yrs | 9/11 | Borderline |
| 4 | Hannah Mehta | CAND-086 | **82.3** | 9.2 yrs | 9/11 | Borderline |
| 5 | Audrey Brooks | CAND-042 | **78.8** | 6.4 yrs | 10/11 | Hire |
| 6 | Audrey Nguyen | CAND-071 | **77.8** | 10.2 yrs | 8/11 | Borderline |
| 7 | Caleb Gupta | CAND-045 | **74.9** | 7.7 yrs | 7/11 | Borderline |
| 8 | Maya Diaz | CAND-021 | **74.1** | 8.1 yrs | 8/11 | Borderline |
| 9 | Maya Brooks | CAND-055 | **73.2** | 10.5 yrs | 7/11 | Borderline |
| 10 | Gabriel Kulkarni | CAND-022 | **72.5** | 6.3 yrs | 8/11 | Borderline |

### Match Highlights & Borderline Coaching
**Elena Vance (CAND-003) — 95.8/100 (Strong Hire)**
- Strengths: Matches 11/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs, GraphQL, AWS; Brings nice-to-have skills: Next.js, Storybook, Accessibility, Web Performance, Docker, CI/CD
- Gaps: Missing nice-to-have skills: Tailwind CSS
**Chloe Gupta (CAND-095) — 86.5/100 (Hire)**
- Strengths: Matches 10/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs, AWS; Brings nice-to-have skills: Next.js, Storybook, Accessibility, Web Performance
- Gaps: Missing must-have skills: GraphQL; Missing nice-to-have skills: Tailwind CSS, Docker, CI/CD
**John Mercer (CAND-001) — 82.5/100 (Borderline)**
- Strengths: Matches 9/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs; Brings nice-to-have skills: Next.js, Tailwind CSS, Accessibility, Web Performance, CI/CD
- Gaps: Missing must-have skills: GraphQL, AWS; Missing nice-to-have skills: Storybook, Docker

**Borderline Candidates — Improvement Suggestions:**
- **John Mercer (CAND-001, 82.5/100):** Build demonstrable project experience with GraphQL, AWS and highlight it in resume.
- **Hannah Mehta (CAND-086, 82.3/100):** Build demonstrable project experience with Redux, AWS and highlight it in resume.
- **Audrey Nguyen (CAND-071, 77.8/100):** Build demonstrable project experience with Jest, REST APIs, GraphQL and highlight it in resume.

## Scenario 5: Multi-Round Screening & Interview Questions
**User:** Run round 2 deep analysis

## Round 2 — Deep Analysis of Top 10 Candidates
### #1 Elena Vance (CAND-003) — 95.8/100 | Ready for Final Loop
- **Strengths:** Matches 11/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs, GraphQL, AWS; Brings nice-to-have skills: Next.js, Storybook, Accessibility, Web Performance, Docker, CI/CD; Exceeds/meets experience bar (7.5 yrs vs 5.0+ yrs required, +2.5 yrs); Holds certification: AWS Certified Solutions Architect
- **Gaps:** Missing nice-to-have skills: Tailwind CSS
- **Improvement Suggestion:** Add exposure to Tailwind CSS to stand out above competing finalists.

### #2 Chloe Gupta (CAND-095) — 86.5/100 | Technical Screen Recommended
- **Strengths:** Matches 10/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs, AWS; Brings nice-to-have skills: Next.js, Storybook, Accessibility, Web Performance; Exceeds/meets experience bar (8.6 yrs vs 5.0+ yrs required, +3.6 yrs)
- **Gaps:** Missing must-have skills: GraphQL; Missing nice-to-have skills: Tailwind CSS, Docker, CI/CD
- **Risk Flags:** Core skill gap (GraphQL)
- **Improvement Suggestion:** Build demonstrable project experience with GraphQL and highlight it in resume.

### #3 John Mercer (CAND-001) — 82.5/100 | Technical Screen Recommended
- **Strengths:** Matches 9/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs; Brings nice-to-have skills: Next.js, Tailwind CSS, Accessibility, Web Performance, CI/CD; Exceeds/meets experience bar (6.0 yrs vs 5.0+ yrs required, +1.0 yrs); Holds certification: Meta Front-End Developer Certificate
- **Gaps:** Missing must-have skills: GraphQL, AWS; Missing nice-to-have skills: Storybook, Docker
- **Risk Flags:** Core skill gap (GraphQL, AWS)
- **Improvement Suggestion:** Build demonstrable project experience with GraphQL, AWS and highlight it in resume.

### #4 Hannah Mehta (CAND-086) — 82.3/100 | Technical Screen Recommended
- **Strengths:** Matches 9/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Jest, Cypress, REST APIs, GraphQL; Brings nice-to-have skills: Next.js, Storybook, Accessibility, Web Performance; Exceeds/meets experience bar (9.2 yrs vs 5.0+ yrs required, +4.2 yrs); Holds certification: Google Cloud Professional Developer
- **Gaps:** Missing must-have skills: Redux, AWS; Missing nice-to-have skills: Tailwind CSS, Docker, CI/CD
- **Risk Flags:** Core skill gap (Redux, AWS)
- **Improvement Suggestion:** Build demonstrable project experience with Redux, AWS and highlight it in resume.

### #5 Audrey Brooks (CAND-042) — 78.8/100 | Technical Screen Recommended
- **Strengths:** Matches 10/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Cypress, REST APIs, GraphQL, AWS; Brings nice-to-have skills: Accessibility, Web Performance; Exceeds/meets experience bar (6.4 yrs vs 5.0+ yrs required, +1.4 yrs)
- **Gaps:** Missing must-have skills: Jest; Missing nice-to-have skills: Next.js, Tailwind CSS, Storybook, Docker
- **Risk Flags:** Core skill gap (Jest)
- **Improvement Suggestion:** Build demonstrable project experience with Jest and highlight it in resume.

### #6 Audrey Nguyen (CAND-071) — 77.8/100 | Technical Screen Recommended
- **Strengths:** Matches 8/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, Cypress, AWS; Brings nice-to-have skills: Tailwind CSS, Storybook, Web Performance, CI/CD; Exceeds/meets experience bar (10.2 yrs vs 5.0+ yrs required, +5.2 yrs); Holds certification: Certified Kubernetes Application Developer
- **Gaps:** Missing must-have skills: Jest, REST APIs, GraphQL; Missing nice-to-have skills: Next.js, Accessibility, Docker
- **Risk Flags:** Core skill gap (Jest, REST APIs, GraphQL)
- **Improvement Suggestion:** Build demonstrable project experience with Jest, REST APIs, GraphQL and highlight it in resume.

### #7 Caleb Gupta (CAND-045) — 74.9/100 | Technical Screen Recommended
- **Strengths:** Matches 7/11 must-have skills: TypeScript, JavaScript, HTML, CSS, Cypress, REST APIs, AWS; Brings nice-to-have skills: Next.js, Accessibility, Web Performance, Docker, CI/CD; Exceeds/meets experience bar (7.7 yrs vs 5.0+ yrs required, +2.7 yrs); Holds certification: AWS Certified Solutions Architect
- **Gaps:** Missing must-have skills: React, Redux, Jest, GraphQL; Missing nice-to-have skills: Tailwind CSS, Storybook
- **Risk Flags:** Core skill gap (React, Redux, Jest, GraphQL)
- **Improvement Suggestion:** Build demonstrable project experience with React, Redux, Jest and highlight it in resume.

### #8 Maya Diaz (CAND-021) — 74.1/100 | Technical Screen Recommended
- **Strengths:** Matches 8/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Jest, Cypress, REST APIs; Brings nice-to-have skills: Tailwind CSS, Accessibility, CI/CD; Exceeds/meets experience bar (8.1 yrs vs 5.0+ yrs required, +3.1 yrs)
- **Gaps:** Missing must-have skills: Redux, GraphQL, AWS; Missing nice-to-have skills: Next.js, Storybook, Web Performance, Docker
- **Risk Flags:** Core skill gap (Redux, GraphQL, AWS)
- **Improvement Suggestion:** Build demonstrable project experience with Redux, GraphQL, AWS and highlight it in resume.

### #9 Maya Brooks (CAND-055) — 73.2/100 | Technical Screen Recommended
- **Strengths:** Matches 7/11 must-have skills: React, TypeScript, JavaScript, HTML, CSS, Redux, REST APIs; Brings nice-to-have skills: Storybook, Web Performance, Docker, CI/CD; Exceeds/meets experience bar (10.5 yrs vs 5.0+ yrs required, +5.5 yrs)
- **Gaps:** Missing must-have skills: Jest, Cypress, GraphQL, AWS; Missing nice-to-have skills: Next.js, Tailwind CSS, Accessibility
- **Risk Flags:** Core skill gap (Jest, Cypress, GraphQL, AWS)
- **Improvement Suggestion:** Build demonstrable project experience with Jest, Cypress, GraphQL and highlight it in resume.

### #10 Gabriel Kulkarni (CAND-022) — 72.5/100 | Technical Screen Recommended
- **Strengths:** Matches 8/11 must-have skills: TypeScript, JavaScript, HTML, CSS, Redux, Jest, Cypress, REST APIs; Brings nice-to-have skills: Tailwind CSS, Storybook, Docker; Exceeds/meets experience bar (6.3 yrs vs 5.0+ yrs required, +1.3 yrs)
- **Gaps:** Missing must-have skills: React, GraphQL, AWS; Missing nice-to-have skills: Next.js, Accessibility, Web Performance, CI/CD
- **Risk Flags:** Core skill gap (React, GraphQL, AWS)
- **Improvement Suggestion:** Build demonstrable project experience with React, GraphQL, AWS and highlight it in resume.

**User:** Run round 3 final hire/no-hire recommendations

## Round 3 — Final Hire / No-Hire Recommendations
| Rank | Candidate | ID | Score | Decision | Rationale |
|---:|---|---|---:|---|---|
| 1 | Elena Vance | CAND-003 | 95.8 | **Strong Hire** | Strong overall match (95.8/100) with complete must-have coverage. |
| 2 | Chloe Gupta | CAND-095 | 86.5 | **Hire** | Solid fit (86.5/100); minor gaps addressable in onboarding. |
| 3 | John Mercer | CAND-001 | 82.5 | **Borderline** | Borderline (82.5/100); consider if candidate shows strong growth signals. Suggestion: Build demonstrable project experience with GraphQL, AWS and highlight it in resume. |
| 4 | Hannah Mehta | CAND-086 | 82.3 | **Borderline** | Borderline (82.3/100); consider if candidate shows strong growth signals. Suggestion: Build demonstrable project experience with Redux, AWS and highlight it in resume. |
| 5 | Audrey Brooks | CAND-042 | 78.8 | **Hire** | Solid fit (78.8/100); minor gaps addressable in onboarding. |
| 6 | Audrey Nguyen | CAND-071 | 77.8 | **Borderline** | Borderline (77.8/100); consider if candidate shows strong growth signals. Suggestion: Build demonstrable project experience with Jest, REST APIs, GraphQL and highlight it in resume. |
| 7 | Caleb Gupta | CAND-045 | 74.9 | **Borderline** | Borderline (74.9/100); consider if candidate shows strong growth signals. Suggestion: Build demonstrable project experience with React, Redux, Jest and highlight it in resume. |
| 8 | Maya Diaz | CAND-021 | 74.1 | **Borderline** | Borderline (74.1/100); consider if candidate shows strong growth signals. Suggestion: Build demonstrable project experience with Redux, GraphQL, AWS and highlight it in resume. |
| 9 | Maya Brooks | CAND-055 | 73.2 | **Borderline** | Borderline (73.2/100); consider if candidate shows strong growth signals. Suggestion: Build demonstrable project experience with Jest, Cypress, GraphQL and highlight it in resume. |
| 10 | Gabriel Kulkarni | CAND-022 | 72.5 | **Borderline** | Borderline (72.5/100); consider if candidate shows strong growth signals. Suggestion: Build demonstrable project experience with React, GraphQL, AWS and highlight it in resume. |

**User:** Generate interview questions for John

### Screening Interview Questions — John Mercer (CAND-001)
**Role Fit:** 77.5/100 (Borderline) | **Title:** Senior Frontend Engineer

1. **[Technical Deep-Dive (Strength) — React]** You list React on your resume. Walk through the most complex production decision you made using React, including trade-offs and measurable outcomes.
2. **[Technical Deep-Dive (Strength) — TypeScript]** You list TypeScript on your resume. Walk through the most complex production decision you made using TypeScript, including trade-offs and measurable outcomes.
3. **[Gap Assessment — GraphQL]** This role benefits from GraphQL, which isn't prominently listed on your profile. What adjacent tools have you used, and how would you ramp up in your first 30 days?
4. **[Gap Assessment — AWS]** This role benefits from AWS, which isn't prominently listed on your profile. What adjacent tools have you used, and how would you ramp up in your first 30 days?
5. **[System Design / Practical Scenario — Senior Frontend Engineer (React & TypeScript)]** Design a scalable, testable solution for a high-traffic feature relevant to Senior Frontend Engineer (React & TypeScript). How would you ensure performance, observability, and maintainability?
6. **[Collaboration & Ownership — Team Impact]** With 6.0 years of experience, describe a time you disagreed with a product or technical decision. How did you resolve it and keep the team aligned?

## Scenario 6: Natural Language Query
**User:** Find me candidates with React and 3+ years experience

## Candidate Match Report — Candidate Match Report (Round 1: Top 10 of 100)
**Must-Have:** React | **Nice-to-Have:** None | **Min Exp:** 3.0+ yrs

### Top Matches
| Rank | Candidate | ID | Score | Exp | Must-Have | Recommendation |
|---:|---|---|---:|---:|---|---|
| 1 | Maya Diaz | CAND-021 | **87.4** | 8.1 yrs | 1/1 | Strong Hire |
| 2 | Sophia Menon | CAND-023 | **86.6** | 7.1 yrs | 1/1 | Strong Hire |
| 3 | Dev Carter | CAND-030 | **86.3** | 7.0 yrs | 1/1 | Strong Hire |
| 4 | Nisha Park | CAND-036 | **86.2** | 8.5 yrs | 1/1 | Strong Hire |
| 5 | Kavya Rao | CAND-096 | **86.2** | 8.2 yrs | 1/1 | Strong Hire |
| 6 | Vikram Ward | CAND-054 | **86.2** | 7.6 yrs | 1/1 | Strong Hire |
| 7 | Isaac Morgan | CAND-014 | **86.0** | 9.5 yrs | 1/1 | Strong Hire |
| 8 | Henry Reed | CAND-075 | **86.0** | 7.0 yrs | 1/1 | Strong Hire |
| 9 | Caleb Diaz | CAND-033 | **85.9** | 9.7 yrs | 1/1 | Strong Hire |
| 10 | Isaac Rivera | CAND-057 | **85.8** | 8.0 yrs | 1/1 | Strong Hire |

### Match Highlights & Borderline Coaching
**Maya Diaz (CAND-021) — 87.4/100 (Strong Hire)**
- Strengths: Matches 1/1 must-have skills: React; Exceeds/meets experience bar (8.1 yrs vs 3.0+ yrs required, +5.1 yrs)
**Sophia Menon (CAND-023) — 86.6/100 (Strong Hire)**
- Strengths: Matches 1/1 must-have skills: React; Exceeds/meets experience bar (7.1 yrs vs 3.0+ yrs required, +4.1 yrs)
**Dev Carter (CAND-030) — 86.3/100 (Strong Hire)**
- Strengths: Matches 1/1 must-have skills: React; Exceeds/meets experience bar (7.0 yrs vs 3.0+ yrs required, +4.0 yrs)
