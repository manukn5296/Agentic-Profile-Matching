"""Generate a deterministic corpus of 100 realistic resumes and 3 job descriptions."""

from __future__ import annotations

import json
import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESUMES_DIR = DATA_DIR / "resumes"
JD_DIR = DATA_DIR / "job_descriptions"

SKILL_TRACKS = {
    "frontend": {
        "titles": [
            "Frontend Engineer",
            "Senior Frontend Developer",
            "UI Engineer",
            "React Developer",
            "Staff Frontend Engineer",
        ],
        "core": ["React", "TypeScript", "JavaScript", "HTML", "CSS"],
        "extra": [
            "Next.js", "Redux", "GraphQL", "Tailwind CSS", "Jest", "Cypress",
            "Webpack", "Vite", "Storybook", "Accessibility", "Web Performance",
            "Node.js", "REST APIs", "AWS", "Docker", "CI/CD",
        ],
    },
    "fullstack": {
        "titles": [
            "Full Stack Engineer",
            "Senior Full Stack Developer",
            "Software Engineer",
            "Web Application Engineer",
        ],
        "core": ["React", "Python", "JavaScript", "SQL", "REST APIs"],
        "extra": [
            "TypeScript", "Node.js", "FastAPI", "Django", "PostgreSQL", "MongoDB",
            "GraphQL", "Docker", "Kubernetes", "AWS", "Redis", "CI/CD",
            "Next.js", "Git", "Terraform",
        ],
    },
    "backend": {
        "titles": [
            "Backend Engineer",
            "Senior Backend Developer",
            "Platform Engineer",
            "API Engineer",
        ],
        "core": ["Python", "SQL", "PostgreSQL", "REST APIs", "Docker"],
        "extra": [
            "Go", "Java", "FastAPI", "Django", "Microservices", "Kafka",
            "Redis", "Kubernetes", "AWS", "GCP", "Terraform", "CI/CD",
            "GraphQL", "Distributed Systems", "System Design",
        ],
    },
    "ml": {
        "titles": [
            "Machine Learning Engineer",
            "Senior Data Scientist",
            "AI Engineer",
            "Applied Scientist",
        ],
        "core": ["Python", "PyTorch", "Machine Learning", "SQL", "Statistics"],
        "extra": [
            "TensorFlow", "Scikit-learn", "LLMs", "RAG", "LangChain", "LangGraph",
            "NLP", "MLOps", "Docker", "Kubernetes", "AWS", "Spark",
            "Vector Databases", "FastAPI", "Evaluation",
        ],
    },
}

FIRST_NAMES = [
    "Aarav", "Priya", "Liam", "Sophia", "Noah", "Maya", "Ethan", "Ananya",
    "Lucas", "Chloe", "Rohan", "Zoe", "Oliver", "Nisha", "Daniel", "Hannah",
    "Vikram", "Grace", "Mateo", "Elena", "Arjun", "Claire", "Kabir", "Natalie",
    "Henry", "Ishita", "Leo", "Ruby", "Samir", "Audrey", "Owen", "Meera",
    "Caleb", "Leah", "Dev", "Nora", "Julian", "Kavya", "Isaac", "Stella",
    "Aditya", "Ava", "Gabriel", "Riya", "Nathan", "Mia", "Siddharth", "Eva",
]

LAST_NAMES = [
    "Sharma", "Patel", "Carter", "Nguyen", "Brooks", "Kim", "Reddy", "Foster",
    "Singh", "Rivera", "Hayes", "Gupta", "Bennett", "Mehta", "Park", "Collins",
    "Verma", "Diaz", "Price", "Iyer", "Turner", "Kapoor", "Bell", "Joshi",
    "Reed", "Nair", "Cooper", "Malhotra", "Ward", "Desai", "Morris", "Rao",
    "Morgan", "Bhat", "Perry", "Menon", "Sanders", "Kulkarni", "Powell", "Das",
]

COMPANIES = [
    "Nimbus Cloud", "Veridian Labs", "PulsePay", "Atlas Analytics", "CoreStack",
    "BrightPath Health", "Solstice Commerce", "Northstar Systems", "Gridline AI",
    "FinEdge", "Harbor Logistics", "Kinetic Studio", "Vanguard Digital",
    "Loomis Software", "Clearview Data", "Crestline Tech",
]

LOCATIONS = [
    "San Francisco, CA", "New York, NY", "Austin, TX", "Seattle, WA",
    "Bengaluru, India", "Remote (US)", "Boston, MA", "Chicago, IL", "Denver, CO",
]

DEGREES = [
    "B.S. in Computer Science",
    "M.S. in Computer Science",
    "B.Tech in Software Engineering",
    "B.S. in Electrical Engineering",
    "M.S. in Data Science",
    "B.S. in Information Systems",
]

UNIVERSITIES = [
    "UC Berkeley", "Georgia Tech", "University of Washington", "UT Austin",
    "IIT Bombay", "Carnegie Mellon University", "UIUC", "NYU", "BITS Pilani",
    "University of Michigan",
]

CERTIFICATIONS = [
    "AWS Certified Solutions Architect",
    "AWS Certified Developer - Associate",
    "Google Cloud Professional Developer",
    "Meta Front-End Developer Certificate",
    "Certified Kubernetes Application Developer",
    "DeepLearning.AI Generative AI Specialist",
]

JOB_DESCRIPTIONS = {
    "senior_frontend_react.txt": """Title: Senior Frontend Engineer (React & TypeScript)
Location: Remote (US) or San Francisco, CA
Experience: 4+ years

About the Role:
We are looking for a Senior Frontend Engineer to lead the development of our customer-facing analytics platform. You will partner closely with design and backend teams to ship fast, accessible, maintainable web applications.

Must-Have Requirements:
- 4+ years of professional software engineering experience
- Strong proficiency in React, TypeScript, and JavaScript
- Solid experience with HTML, CSS, and modern state management (Redux or equivalent)
- Experience building and consuming REST APIs
- Experience with automated testing (Jest or Cypress)

Nice-to-Have:
- Experience with Next.js and server-side rendering
- GraphQL client architecture experience
- Cloud deployment exposure (AWS, Docker, CI/CD)
- Strong focus on Web Performance and Accessibility
- Tailwind CSS or design-system experience (Storybook)
""",
    "fullstack_python_react.txt": """Title: Senior Full Stack Engineer (Python / React)
Location: New York, NY (Hybrid) or Remote (US)
Experience: 4+ years

About the Role:
Join our platform team to design APIs, build responsive React interfaces, and scale data-intensive customer workflows.

Must-Have Requirements:
- 4+ years of full stack engineering experience
- Proficiency in Python and React
- Strong SQL and PostgreSQL knowledge
- Experience with REST APIs and FastAPI or Django
- Familiarity with Docker and Git

Nice-to-Have:
- TypeScript and Next.js
- GraphQL APIs
- AWS and Kubernetes
- Redis caching and CI/CD pipelines
""",
    "ml_engineer.txt": """Title: Machine Learning Engineer (GenAI / RAG)
Location: San Francisco, CA or Seattle, WA
Experience: 3+ years

About the Role:
Build production LLM applications, hybrid retrieval pipelines, and evaluation harnesses for enterprise workflows.

Must-Have Requirements:
- 3+ years of experience in Machine Learning or AI engineering
- Strong Python and PyTorch experience
- Hands-on experience with RAG, LLMs, and NLP
- SQL and data analysis skills

Nice-to-Have:
- LangGraph or LangChain agent orchestration
- Vector Databases and Evaluation frameworks
- MLOps, Docker, Kubernetes, and AWS
- FastAPI service deployment
""",
}


def format_resume(profile: dict) -> str:
    lines = [
        f"Candidate ID: {profile['candidate_id']}",
        f"Name: {profile['name']}",
        f"Email: {profile['email']}",
        f"Title: {profile['title']}",
        f"Location: {profile['location']}",
        f"Total Experience: {profile['years_experience']} years",
        f"Primary Track: {profile['track']}",
        f"Education: {profile['education']}",
        "",
        "SUMMARY",
        profile["summary"],
        "",
        "SKILLS",
        ", ".join(profile["skills"]),
        "",
        "EXPERIENCE",
    ]
    for exp in profile["experience"]:
        lines.append(f"- {exp['role']} at {exp['company']} ({exp['period']})")
        for bullet in exp["highlights"]:
            lines.append(f"  * {bullet}")
    lines.append("")
    lines.append("PROJECTS")
    for proj in profile["projects"]:
        lines.append(f"- {proj}")
    if profile["certifications"]:
        lines.append("")
        lines.append("CERTIFICATIONS")
        for cert in profile["certifications"]:
            lines.append(f"- {cert}")
    return "\n".join(lines) + "\n"


def _make_experience(rng: random.Random, title: str, years: float, skills: list[str]) -> list[dict]:
    current_year = 2026
    remaining = max(1, int(round(years)))
    roles = []
    idx = 0
    while remaining > 0 and idx < 3:
        dur = remaining if idx == 2 or remaining <= 2 else rng.randint(1, min(4, remaining))
        start_y = current_year - dur
        end_label = "Present" if idx == 0 else str(current_year)
        company = rng.choice(COMPANIES)
        s_pick = rng.sample(skills, k=min(3, len(skills)))
        role_title = title if idx == 0 else title.replace("Senior ", "").replace("Staff ", "")
        highlights = [
            f"Architected and delivered production features using {', '.join(s_pick)}.",
            f"Improved core workflow latency and reliability by {rng.randint(18, 52)}% across high-traffic services.",
            f"Collaborated with product, design, and QA peers in agile sprints and mentored {rng.randint(1, 5)} engineers.",
        ]
        roles.append(
            {
                "role": role_title,
                "company": company,
                "period": f"{start_y} - {end_label}",
                "highlights": highlights,
            }
        )
        current_year = start_y
        remaining -= dur
        idx += 1
    return roles


def build_featured_profiles() -> list[dict]:
    """Create named benchmark candidates (including John and Jane) for explainable demos."""
    john = {
        "candidate_id": "CAND-001",
        "name": "John Mercer",
        "email": "john.mercer@example.com",
        "title": "Senior Frontend Engineer",
        "location": "San Francisco, CA",
        "years_experience": 6.0,
        "track": "frontend",
        "education": "B.S. in Computer Science, UC Berkeley",
        "skills": [
            "React", "TypeScript", "JavaScript", "HTML", "CSS", "Redux",
            "Next.js", "REST APIs", "Jest", "Cypress", "Tailwind CSS",
            "Web Performance", "Accessibility", "CI/CD", "Git",
        ],
        "summary": (
            "Senior Frontend Engineer with 6.0 years of experience building enterprise "
            "React and TypeScript analytics platforms. Led migration to Next.js and "
            "cut Core Web Vitals LCP by 42% while enforcing Jest/Cypress test coverage."
        ),
        "experience": [
            {
                "role": "Senior Frontend Engineer",
                "company": "Atlas Analytics",
                "period": "2023 - Present",
                "highlights": [
                    "Led frontend architecture for real-time analytics dashboards using React, TypeScript, Redux, and Next.js.",
                    "Improved page load performance by 42% and achieved WCAG AA accessibility compliance.",
                    "Established automated testing pipeline with Jest and Cypress, reaching 91% critical-path coverage.",
                ],
            },
            {
                "role": "Frontend Engineer",
                "company": "Nimbus Cloud",
                "period": "2020 - 2023",
                "highlights": [
                    "Built reusable component library with React, Tailwind CSS, and REST APIs serving 120k daily users.",
                    "Set up CI/CD preview deployments and mentored 3 junior frontend engineers.",
                ],
            },
        ],
        "projects": [
            "Open-source React + TypeScript virtualized data grid with accessibility keyboard navigation.",
            "Next.js executive metrics portal integrated with REST APIs and automated Cypress regression suites.",
        ],
        "certifications": ["Meta Front-End Developer Certificate"],
    }

    jane = {
        "candidate_id": "CAND-002",
        "name": "Jane Alvarez",
        "email": "jane.alvarez@example.com",
        "title": "Frontend Engineer",
        "location": "Remote (US)",
        "years_experience": 4.0,
        "track": "frontend",
        "education": "B.S. in Information Systems, UT Austin",
        "skills": [
            "React", "TypeScript", "JavaScript", "HTML", "CSS", "GraphQL",
            "AWS", "Docker", "REST APIs", "Storybook", "Vite", "Tailwind CSS",
        ],
        "summary": (
            "Product-minded Frontend Engineer with 4.0 years of experience in React, "
            "TypeScript, and GraphQL. Strong cloud deployment background with AWS and "
            "Docker, looking to deepen automated E2E testing ownership."
        ),
        "experience": [
            {
                "role": "Frontend Engineer",
                "company": "PulsePay",
                "period": "2024 - Present",
                "highlights": [
                    "Built customer billing portals using React, TypeScript, GraphQL, and Storybook.",
                    "Containerized frontend apps with Docker and automated deployments on AWS.",
                ],
            },
            {
                "role": "UI Developer",
                "company": "Solstice Commerce",
                "period": "2022 - 2024",
                "highlights": [
                    "Developed responsive checkout flows with React, JavaScript, HTML, CSS, and Tailwind CSS.",
                    "Integrated REST APIs for payment status tracking and order management.",
                ],
            },
        ],
        "projects": [
            "GraphQL-powered design token playground deployed on AWS via Docker.",
            "Storybook component kit adopted across 4 frontend squads.",
        ],
        "certifications": ["AWS Certified Developer - Associate"],
    }

    elena = {
        "candidate_id": "CAND-003",
        "name": "Elena Vance",
        "email": "elena.vance@example.com",
        "title": "Staff Frontend Engineer",
        "location": "Remote (US)",
        "years_experience": 7.5,
        "track": "frontend",
        "education": "M.S. in Computer Science, Carnegie Mellon University",
        "skills": [
            "React", "TypeScript", "JavaScript", "HTML", "CSS", "Redux",
            "Next.js", "GraphQL", "Jest", "Cypress", "REST APIs",
            "AWS", "Docker", "CI/CD", "Web Performance", "Accessibility", "Storybook",
        ],
        "summary": (
            "Staff Frontend Engineer with 7.5 years of experience scaling React, "
            "TypeScript, Next.js, and GraphQL web platforms on AWS with strong "
            "automated testing and performance engineering discipline."
        ),
        "experience": [
            {
                "role": "Staff Frontend Engineer",
                "company": "Veridian Labs",
                "period": "2022 - Present",
                "highlights": [
                    "Owned multi-team frontend platform using React, TypeScript, Next.js, GraphQL, and Redux.",
                    "Reduced bundle size by 38% and scaled CI/CD testing with Jest and Cypress.",
                ],
            },
            {
                "role": "Senior Frontend Engineer",
                "company": "FinEdge",
                "period": "2019 - 2022",
                "highlights": [
                    "Shipped accessible trading dashboards using REST APIs, Web Performance audits, and Storybook.",
                    "Deployed containerized web apps with Docker and AWS.",
                ],
            },
        ],
        "projects": [
            "Enterprise micro-frontend architecture with shared React/TypeScript design system.",
            "Automated Lighthouse & Accessibility CI gate for pull requests.",
        ],
        "certifications": ["AWS Certified Solutions Architect"],
    }

    return [john, jane, elena]


def generate_all(count: int = 100, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    RESUMES_DIR.mkdir(parents=True, exist_ok=True)
    JD_DIR.mkdir(parents=True, exist_ok=True)

    # Write job descriptions
    for filename, content in JOB_DESCRIPTIONS.items():
        (JD_DIR / filename).write_text(content.strip() + "\n", encoding="utf-8")

    # Clear existing resume files cleanly
    for old in RESUMES_DIR.glob("CAND-*.txt"):
        old.unlink()

    profiles = build_featured_profiles()
    used_names = {p["name"] for p in profiles}

    tracks_cycle = (
        ["frontend"] * 32
        + ["fullstack"] * 28
        + ["backend"] * 22
        + ["ml"] * 18
    )
    rng.shuffle(tracks_cycle)

    for i in range(len(profiles) + 1, count + 1):
        cid = f"CAND-{i:03d}"
        track = tracks_cycle[(i - 1) % len(tracks_cycle)]
        cfg = SKILL_TRACKS[track]

        while True:
            first = rng.choice(FIRST_NAMES)
            last = rng.choice(LAST_NAMES)
            full_name = f"{first} {last}"
            if full_name not in used_names:
                used_names.add(full_name)
                break

        email = f"{first.lower()}.{last.lower()}{i}@example.com"
        title = rng.choice(cfg["titles"])
        location = rng.choice(LOCATIONS)
        years = round(rng.uniform(1.0, 10.5), 1)

        core_count = rng.randint(max(3, len(cfg["core"]) - 2), len(cfg["core"]))
        extra_count = rng.randint(4, 9)
        skills = rng.sample(cfg["core"], k=core_count) + rng.sample(cfg["extra"], k=extra_count)
        # Preserve uniqueness
        skills = list(dict.fromkeys(skills))

        degree = rng.choice(DEGREES)
        uni = rng.choice(UNIVERSITIES)
        education = f"{degree}, {uni}"

        certs = rng.sample(CERTIFICATIONS, k=1) if rng.random() < 0.4 else []
        exp = _make_experience(rng, title, years, skills)
        projects = [
            f"Built a scalable {track} application using {', '.join(skills[:3])}.",
            f"Automated monitoring and deployment workflows incorporating {', '.join(skills[-2:])}.",
        ]
        summary = (
            f"{title} with {years} years of experience specializing in {', '.join(skills[:4])}. "
            f"Track record of delivering reliable production software in agile teams."
        )

        profile = {
            "candidate_id": cid,
            "name": full_name,
            "email": email,
            "title": title,
            "location": location,
            "years_experience": years,
            "track": track,
            "education": education,
            "skills": skills,
            "summary": summary,
            "experience": exp,
            "projects": projects,
            "certifications": certs,
        }
        profiles.append(profile)

    for profile in profiles:
        out_path = RESUMES_DIR / f"{profile['candidate_id']}.txt"
        out_path.write_text(format_resume(profile), encoding="utf-8")

    # Save manifest for quick inspection / auditing
    (DATA_DIR / "candidates_manifest.json").write_text(
        json.dumps(
            [
                {
                    "candidate_id": p["candidate_id"],
                    "name": p["name"],
                    "title": p["title"],
                    "track": p["track"],
                    "years_experience": p["years_experience"],
                    "location": p["location"],
                }
                for p in profiles
            ],
            indent=2,
        ),
        encoding="utf-8",
    )

    return profiles


if __name__ == "__main__":
    generated = generate_all(100)
    print(f"Generated {len(generated)} resumes in {RESUMES_DIR}")
    print(f"Generated {len(JOB_DESCRIPTIONS)} job descriptions in {JD_DIR}")
