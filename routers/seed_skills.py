"""
Comprehensive skills seed data for the recommendation system.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from models import Skill

SKILLS_DATA = [
    # --- Programming ---
    {
        "name": "Python", "category": "Programming", "subcategory": "General Purpose",
        "description": "A versatile, high-level language widely used in data science, ML, web dev, and automation.",
        "difficulty_level": "Beginner", "avg_time_to_learn_hours": 60,
        "demand_score": 0.97, "salary_impact_pct": 25.0, "trending": True,
        "related_jobs": ["Data Scientist", "ML Engineer", "Backend Developer", "Automation Engineer"],
        "prerequisites": [], "tags": ["backend", "scripting", "data", "automation"],
        "resources": [
            {"type": "course", "name": "Python for Everybody - Coursera", "url": "https://coursera.org/specializations/python"},
            {"type": "docs", "name": "Official Python Docs", "url": "https://docs.python.org/3/"}
        ]
    },
    {
        "name": "JavaScript", "category": "Programming", "subcategory": "Web",
        "description": "The language of the web, essential for frontend and increasingly for backend (Node.js).",
        "difficulty_level": "Beginner", "avg_time_to_learn_hours": 80,
        "demand_score": 0.95, "salary_impact_pct": 20.0, "trending": True,
        "related_jobs": ["Frontend Developer", "Full Stack Developer", "Web Developer"],
        "prerequisites": [], "tags": ["frontend", "web", "nodejs"],
        "resources": [
            {"type": "course", "name": "The Odin Project", "url": "https://theodinproject.com"},
            {"type": "docs", "name": "MDN Web Docs", "url": "https://developer.mozilla.org"}
        ]
    },
    {
        "name": "TypeScript", "category": "Programming", "subcategory": "Web",
        "description": "Typed superset of JavaScript that compiles to plain JS, improving code quality at scale.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 40,
        "demand_score": 0.90, "salary_impact_pct": 18.0, "trending": True,
        "related_jobs": ["Frontend Developer", "Full Stack Developer", "Backend Developer"],
        "prerequisites": ["JavaScript"], "tags": ["frontend", "typed", "scalable"],
        "resources": [{"type": "docs", "name": "TypeScript Handbook", "url": "https://typescriptlang.org/docs/"}]
    },
    {
        "name": "Go", "category": "Programming", "subcategory": "Systems",
        "description": "Google's language designed for simplicity and high performance in distributed systems.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 60,
        "demand_score": 0.82, "salary_impact_pct": 28.0, "trending": True,
        "related_jobs": ["Backend Developer", "DevOps Engineer", "Systems Engineer"],
        "prerequisites": ["Programming basics"], "tags": ["backend", "concurrency", "microservices"],
        "resources": [{"type": "docs", "name": "Go Tour", "url": "https://go.dev/tour"}]
    },
    {
        "name": "Rust", "category": "Programming", "subcategory": "Systems",
        "description": "Systems programming language focused on safety, concurrency, and performance.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 120,
        "demand_score": 0.78, "salary_impact_pct": 32.0, "trending": True,
        "related_jobs": ["Systems Engineer", "Embedded Developer", "Blockchain Developer"],
        "prerequisites": ["C/C++ basics", "Memory management concepts"], "tags": ["systems", "performance", "safety"],
        "resources": [{"type": "book", "name": "The Rust Programming Language", "url": "https://doc.rust-lang.org/book/"}]
    },

    # --- Web Development ---
    {
        "name": "React", "category": "Web Development", "subcategory": "Frontend Framework",
        "description": "Meta's popular UI library for building component-based web applications.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 80,
        "demand_score": 0.94, "salary_impact_pct": 22.0, "trending": True,
        "related_jobs": ["Frontend Developer", "Full Stack Developer"],
        "prerequisites": ["JavaScript", "HTML", "CSS"], "tags": ["frontend", "spa", "components"],
        "resources": [{"type": "docs", "name": "React Docs", "url": "https://react.dev"}]
    },
    {
        "name": "Node.js", "category": "Web Development", "subcategory": "Backend Runtime",
        "description": "JavaScript runtime enabling server-side JavaScript and high-performance I/O.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 60,
        "demand_score": 0.88, "salary_impact_pct": 20.0, "trending": False,
        "related_jobs": ["Backend Developer", "Full Stack Developer"],
        "prerequisites": ["JavaScript"], "tags": ["backend", "api", "runtime"],
        "resources": [{"type": "docs", "name": "Node.js Docs", "url": "https://nodejs.org/docs"}]
    },
    {
        "name": "Next.js", "category": "Web Development", "subcategory": "Full Stack Framework",
        "description": "React framework with SSR, SSG, and API routes for production web applications.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 50,
        "demand_score": 0.91, "salary_impact_pct": 23.0, "trending": True,
        "related_jobs": ["Frontend Developer", "Full Stack Developer"],
        "prerequisites": ["React", "JavaScript"], "tags": ["react", "ssr", "fullstack"],
        "resources": [{"type": "docs", "name": "Next.js Docs", "url": "https://nextjs.org/docs"}]
    },
    {
        "name": "GraphQL", "category": "Web Development", "subcategory": "API",
        "description": "Query language for APIs enabling precise data fetching and schema-driven development.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 40,
        "demand_score": 0.79, "salary_impact_pct": 18.0, "trending": False,
        "related_jobs": ["Backend Developer", "Full Stack Developer", "API Developer"],
        "prerequisites": ["REST APIs", "JavaScript"], "tags": ["api", "schema", "queries"],
        "resources": [{"type": "docs", "name": "GraphQL.org", "url": "https://graphql.org/learn/"}]
    },

    # --- Data Science & AI ---
    {
        "name": "Machine Learning", "category": "AI/ML", "subcategory": "Core ML",
        "description": "Algorithms and models enabling systems to learn from data without explicit programming.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 200,
        "demand_score": 0.96, "salary_impact_pct": 40.0, "trending": True,
        "related_jobs": ["Data Scientist", "ML Engineer", "AI Researcher"],
        "prerequisites": ["Python", "Statistics", "Linear Algebra"], "tags": ["ai", "algorithms", "models"],
        "resources": [{"type": "course", "name": "ML Specialization - Andrew Ng", "url": "https://coursera.org/specializations/machine-learning-introduction"}]
    },
    {
        "name": "Deep Learning", "category": "AI/ML", "subcategory": "Neural Networks",
        "description": "Neural network-based ML for complex tasks like vision, NLP, and speech.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 250,
        "demand_score": 0.94, "salary_impact_pct": 45.0, "trending": True,
        "related_jobs": ["ML Engineer", "AI Researcher", "Computer Vision Engineer"],
        "prerequisites": ["Machine Learning", "Python", "Linear Algebra"], "tags": ["neural-networks", "cnn", "rnn"],
        "resources": [{"type": "course", "name": "Deep Learning Specialization", "url": "https://deeplearning.ai"}]
    },
    {
        "name": "Natural Language Processing", "category": "AI/ML", "subcategory": "NLP",
        "description": "AI techniques for understanding and generating human language.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 180,
        "demand_score": 0.93, "salary_impact_pct": 42.0, "trending": True,
        "related_jobs": ["NLP Engineer", "ML Engineer", "AI Developer"],
        "prerequisites": ["Python", "Machine Learning", "Deep Learning"], "tags": ["llm", "transformers", "text"],
        "resources": [{"type": "course", "name": "Hugging Face NLP Course", "url": "https://huggingface.co/course"}]
    },
    {
        "name": "Data Analysis", "category": "Data Science", "subcategory": "Analytics",
        "description": "Techniques for inspecting, cleaning, transforming, and modeling data.",
        "difficulty_level": "Beginner", "avg_time_to_learn_hours": 80,
        "demand_score": 0.91, "salary_impact_pct": 20.0, "trending": False,
        "related_jobs": ["Data Analyst", "Business Analyst", "Data Scientist"],
        "prerequisites": ["Excel or SQL"], "tags": ["pandas", "statistics", "visualization"],
        "resources": [{"type": "course", "name": "Google Data Analytics Certificate", "url": "https://coursera.org/professional-certificates/google-data-analytics"}]
    },
    {
        "name": "Statistics", "category": "Data Science", "subcategory": "Mathematics",
        "description": "Probability, hypothesis testing, distributions, and inferential statistics.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 120,
        "demand_score": 0.87, "salary_impact_pct": 22.0, "trending": False,
        "related_jobs": ["Data Scientist", "Quantitative Analyst", "Researcher"],
        "prerequisites": ["Basic Math"], "tags": ["probability", "inference", "regression"],
        "resources": [{"type": "book", "name": "Statistics (OpenStax)", "url": "https://openstax.org/books/statistics/pages/1-introduction"}]
    },
    {
        "name": "Data Visualization", "category": "Data Science", "subcategory": "Visualization",
        "description": "Creating clear and compelling visual representations of data insights.",
        "difficulty_level": "Beginner", "avg_time_to_learn_hours": 40,
        "demand_score": 0.84, "salary_impact_pct": 15.0, "trending": False,
        "related_jobs": ["Data Analyst", "Business Intelligence Analyst"],
        "prerequisites": ["Data Analysis basics"], "tags": ["tableau", "powerbi", "charts"],
        "resources": [{"type": "docs", "name": "Tableau Training", "url": "https://www.tableau.com/learn/training"}]
    },
    {
        "name": "MLOps", "category": "AI/ML", "subcategory": "Operations",
        "description": "Practices for deploying, monitoring, and maintaining ML models in production.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 150,
        "demand_score": 0.90, "salary_impact_pct": 38.0, "trending": True,
        "related_jobs": ["ML Engineer", "AI Platform Engineer", "Data Engineer"],
        "prerequisites": ["Machine Learning", "Docker", "Cloud"], "tags": ["deployment", "monitoring", "pipelines"],
        "resources": [{"type": "course", "name": "MLOps Specialization - deeplearning.ai", "url": "https://deeplearning.ai/courses/machine-learning-engineering-for-production-mlops/"}]
    },

    # --- Cloud & DevOps ---
    {
        "name": "AWS", "category": "Cloud Computing", "subcategory": "Cloud Platform",
        "description": "Amazon's cloud platform with 200+ services for compute, storage, ML, and more.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 120,
        "demand_score": 0.95, "salary_impact_pct": 30.0, "trending": True,
        "related_jobs": ["Cloud Architect", "DevOps Engineer", "Solutions Architect"],
        "prerequisites": ["Linux basics", "Networking basics"], "tags": ["cloud", "serverless", "iaas"],
        "resources": [{"type": "docs", "name": "AWS Documentation", "url": "https://docs.aws.amazon.com"}]
    },
    {
        "name": "Azure", "category": "Cloud Computing", "subcategory": "Cloud Platform",
        "description": "Microsoft's cloud platform widely used in enterprise environments.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 100,
        "demand_score": 0.88, "salary_impact_pct": 28.0, "trending": False,
        "related_jobs": ["Cloud Engineer", "Solutions Architect"],
        "prerequisites": ["Networking basics"], "tags": ["cloud", "microsoft", "enterprise"],
        "resources": [{"type": "docs", "name": "Microsoft Learn", "url": "https://learn.microsoft.com"}]
    },
    {
        "name": "Docker", "category": "DevOps", "subcategory": "Containerization",
        "description": "Platform for building, shipping, and running applications in containers.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 40,
        "demand_score": 0.93, "salary_impact_pct": 22.0, "trending": False,
        "related_jobs": ["DevOps Engineer", "Backend Developer", "SRE"],
        "prerequisites": ["Linux basics"], "tags": ["containers", "devops", "microservices"],
        "resources": [{"type": "docs", "name": "Docker Docs", "url": "https://docs.docker.com"}]
    },
    {
        "name": "Kubernetes", "category": "DevOps", "subcategory": "Container Orchestration",
        "description": "Open-source system for automating deployment, scaling, and management of containers.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 100,
        "demand_score": 0.92, "salary_impact_pct": 35.0, "trending": True,
        "related_jobs": ["DevOps Engineer", "Platform Engineer", "SRE"],
        "prerequisites": ["Docker", "Linux", "Networking"], "tags": ["k8s", "orchestration", "devops"],
        "resources": [{"type": "docs", "name": "Kubernetes Docs", "url": "https://kubernetes.io/docs"}]
    },
    {
        "name": "CI/CD", "category": "DevOps", "subcategory": "Automation",
        "description": "Practices and tools for continuous integration and delivery of software.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 50,
        "demand_score": 0.88, "salary_impact_pct": 20.0, "trending": False,
        "related_jobs": ["DevOps Engineer", "Software Engineer"],
        "prerequisites": ["Git", "Linux"], "tags": ["github-actions", "jenkins", "gitlab-ci"],
        "resources": [{"type": "docs", "name": "GitHub Actions Docs", "url": "https://docs.github.com/actions"}]
    },
    {
        "name": "Terraform", "category": "DevOps", "subcategory": "Infrastructure as Code",
        "description": "HashiCorp's IaC tool for defining cloud infrastructure using configuration files.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 60,
        "demand_score": 0.87, "salary_impact_pct": 28.0, "trending": True,
        "related_jobs": ["Cloud Engineer", "DevOps Engineer", "SRE"],
        "prerequisites": ["Cloud basics (AWS/Azure/GCP)"], "tags": ["iac", "devops", "automation"],
        "resources": [{"type": "docs", "name": "Terraform Learn", "url": "https://developer.hashicorp.com/terraform/tutorials"}]
    },
    {
        "name": "Linux", "category": "DevOps", "subcategory": "Operating Systems",
        "description": "Open-source OS fundamental to servers, cloud infrastructure, and development.",
        "difficulty_level": "Beginner", "avg_time_to_learn_hours": 50,
        "demand_score": 0.90, "salary_impact_pct": 15.0, "trending": False,
        "related_jobs": ["DevOps Engineer", "SRE", "Backend Developer"],
        "prerequisites": [], "tags": ["shell", "bash", "sysadmin"],
        "resources": [{"type": "course", "name": "Linux Foundation Training", "url": "https://training.linuxfoundation.org"}]
    },

    # --- Databases ---
    {
        "name": "SQL", "category": "Database", "subcategory": "Relational",
        "description": "Standard language for managing and querying relational databases.",
        "difficulty_level": "Beginner", "avg_time_to_learn_hours": 40,
        "demand_score": 0.95, "salary_impact_pct": 18.0, "trending": False,
        "related_jobs": ["Data Analyst", "Backend Developer", "Data Engineer"],
        "prerequisites": [], "tags": ["database", "queries", "postgresql", "mysql"],
        "resources": [{"type": "course", "name": "Mode SQL Tutorial", "url": "https://mode.com/sql-tutorial/"}]
    },
    {
        "name": "PostgreSQL", "category": "Database", "subcategory": "Relational",
        "description": "Powerful open-source relational database with advanced features.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 50,
        "demand_score": 0.88, "salary_impact_pct": 20.0, "trending": False,
        "related_jobs": ["Backend Developer", "Data Engineer", "DBA"],
        "prerequisites": ["SQL"], "tags": ["database", "open-source", "acid"],
        "resources": [{"type": "docs", "name": "PostgreSQL Docs", "url": "https://www.postgresql.org/docs/"}]
    },
    {
        "name": "MongoDB", "category": "Database", "subcategory": "NoSQL",
        "description": "Document-oriented NoSQL database for flexible, scalable data storage.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 40,
        "demand_score": 0.80, "salary_impact_pct": 15.0, "trending": False,
        "related_jobs": ["Backend Developer", "Full Stack Developer"],
        "prerequisites": ["JSON basics"], "tags": ["nosql", "documents", "flexible-schema"],
        "resources": [{"type": "docs", "name": "MongoDB University", "url": "https://university.mongodb.com"}]
    },

    # --- Cybersecurity ---
    {
        "name": "Network Security", "category": "Cybersecurity", "subcategory": "Infrastructure",
        "description": "Protecting computer networks from attacks, unauthorized access, and misuse.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 100,
        "demand_score": 0.92, "salary_impact_pct": 35.0, "trending": True,
        "related_jobs": ["Security Analyst", "Network Engineer", "SOC Analyst"],
        "prerequisites": ["Networking basics", "Linux"], "tags": ["firewall", "ids", "vpn"],
        "resources": [{"type": "course", "name": "CompTIA Security+", "url": "https://www.comptia.org/certifications/security"}]
    },
    {
        "name": "Penetration Testing", "category": "Cybersecurity", "subcategory": "Offensive Security",
        "description": "Authorized simulated attacks on systems to identify security vulnerabilities.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 200,
        "demand_score": 0.88, "salary_impact_pct": 40.0, "trending": True,
        "related_jobs": ["Penetration Tester", "Security Consultant", "Red Team Engineer"],
        "prerequisites": ["Linux", "Network Security", "Python"], "tags": ["ethical-hacking", "kali", "ctf"],
        "resources": [{"type": "course", "name": "OSCP - Offensive Security", "url": "https://www.offsec.com/courses/pen-200/"}]
    },
    {
        "name": "Cryptography", "category": "Cybersecurity", "subcategory": "Fundamentals",
        "description": "Mathematical techniques for secure communication and data protection.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 80,
        "demand_score": 0.82, "salary_impact_pct": 30.0, "trending": False,
        "related_jobs": ["Security Engineer", "Blockchain Developer", "Cryptographer"],
        "prerequisites": ["Statistics", "Python or C++"], "tags": ["encryption", "hashing", "pki"],
        "resources": [{"type": "course", "name": "Cryptography I - Stanford (Coursera)", "url": "https://coursera.org/learn/crypto"}]
    },

    # --- Mobile ---
    {
        "name": "React Native", "category": "Mobile Development", "subcategory": "Cross-Platform",
        "description": "Build native mobile apps using React for both iOS and Android.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 80,
        "demand_score": 0.83, "salary_impact_pct": 22.0, "trending": False,
        "related_jobs": ["Mobile Developer", "Full Stack Developer"],
        "prerequisites": ["React", "JavaScript"], "tags": ["mobile", "ios", "android", "cross-platform"],
        "resources": [{"type": "docs", "name": "React Native Docs", "url": "https://reactnative.dev/docs/getting-started"}]
    },
    {
        "name": "Flutter", "category": "Mobile Development", "subcategory": "Cross-Platform",
        "description": "Google's UI toolkit for building natively compiled apps from a single codebase.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 90,
        "demand_score": 0.81, "salary_impact_pct": 20.0, "trending": True,
        "related_jobs": ["Mobile Developer"],
        "prerequisites": ["Dart basics"], "tags": ["dart", "mobile", "google"],
        "resources": [{"type": "docs", "name": "Flutter Docs", "url": "https://flutter.dev/docs"}]
    },

    # --- Blockchain ---
    {
        "name": "Solidity", "category": "Blockchain", "subcategory": "Smart Contracts",
        "description": "Programming language for writing smart contracts on the Ethereum blockchain.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 120,
        "demand_score": 0.75, "salary_impact_pct": 45.0, "trending": False,
        "related_jobs": ["Blockchain Developer", "Smart Contract Engineer"],
        "prerequisites": ["JavaScript basics", "Cryptography basics"], "tags": ["ethereum", "defi", "web3"],
        "resources": [{"type": "docs", "name": "Solidity Docs", "url": "https://docs.soliditylang.org"}]
    },

    # --- Soft Skills / Management ---
    {
        "name": "Agile/Scrum", "category": "Project Management", "subcategory": "Methodology",
        "description": "Iterative project management framework for software development teams.",
        "difficulty_level": "Beginner", "avg_time_to_learn_hours": 20,
        "demand_score": 0.88, "salary_impact_pct": 10.0, "trending": False,
        "related_jobs": ["Project Manager", "Scrum Master", "Product Owner"],
        "prerequisites": [], "tags": ["management", "sprints", "retrospectives"],
        "resources": [{"type": "docs", "name": "Scrum Guide", "url": "https://scrumguides.org"}]
    },
    {
        "name": "Product Strategy", "category": "Product Management", "subcategory": "Strategy",
        "description": "Defining product vision, roadmap, and go-to-market strategy.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 100,
        "demand_score": 0.85, "salary_impact_pct": 35.0, "trending": False,
        "related_jobs": ["Product Manager", "VP of Product"],
        "prerequisites": ["Agile/Scrum", "Data Analysis"], "tags": ["product", "roadmap", "okrs"],
        "resources": [{"type": "book", "name": "Inspired by Marty Cagan", "url": "https://svpg.com/inspired-how-to-create-tech-products-customers-love/"}]
    },
    {
        "name": "User Research", "category": "Product Management", "subcategory": "UX",
        "description": "Qualitative and quantitative methods for understanding user needs and behaviors.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 60,
        "demand_score": 0.82, "salary_impact_pct": 20.0, "trending": False,
        "related_jobs": ["UX Researcher", "Product Manager", "Designer"],
        "prerequisites": [], "tags": ["ux", "interviews", "usability-testing"],
        "resources": [{"type": "course", "name": "Google UX Design Certificate", "url": "https://coursera.org/professional-certificates/google-ux-design"}]
    },

    # --- Data Engineering ---
    {
        "name": "Apache Spark", "category": "Data Engineering", "subcategory": "Big Data",
        "description": "Unified analytics engine for large-scale data processing.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 120,
        "demand_score": 0.85, "salary_impact_pct": 30.0, "trending": False,
        "related_jobs": ["Data Engineer", "Big Data Engineer"],
        "prerequisites": ["Python or Scala", "SQL"], "tags": ["big-data", "pyspark", "distributed"],
        "resources": [{"type": "docs", "name": "Apache Spark Docs", "url": "https://spark.apache.org/docs/latest/"}]
    },
    {
        "name": "Apache Kafka", "category": "Data Engineering", "subcategory": "Streaming",
        "description": "Distributed event streaming platform for real-time data pipelines.",
        "difficulty_level": "Advanced", "avg_time_to_learn_hours": 80,
        "demand_score": 0.84, "salary_impact_pct": 28.0, "trending": True,
        "related_jobs": ["Data Engineer", "Backend Developer", "Platform Engineer"],
        "prerequisites": ["Distributed systems basics"], "tags": ["streaming", "event-driven", "real-time"],
        "resources": [{"type": "docs", "name": "Confluent Kafka Tutorials", "url": "https://developer.confluent.io"}]
    },
    {
        "name": "ETL", "category": "Data Engineering", "subcategory": "Pipelines",
        "description": "Extract, Transform, Load processes for moving and transforming data between systems.",
        "difficulty_level": "Intermediate", "avg_time_to_learn_hours": 60,
        "demand_score": 0.83, "salary_impact_pct": 20.0, "trending": False,
        "related_jobs": ["Data Engineer", "BI Developer"],
        "prerequisites": ["SQL", "Python"], "tags": ["airflow", "pipelines", "dbt"],
        "resources": [{"type": "docs", "name": "Apache Airflow Docs", "url": "https://airflow.apache.org/docs/"}]
    },
]


async def seed_skills_if_empty(db: AsyncSession):
    result = await db.execute(select(func.count(Skill.id)))
    count = result.scalar_one()

    if count == 0:
        for skill_data in SKILLS_DATA:
            skill = Skill(**skill_data)
            db.add(skill)
        await db.commit()