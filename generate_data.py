"""Generate 100 fake companies and save to companies.json"""
import json
import random

INDUSTRIES = [
    "SaaS", "FinTech", "HealthTech", "E-Commerce", "Cybersecurity",
    "EdTech", "PropTech", "LogiTech", "CleanTech", "AdTech",
]

CITIES = [
    "New York", "San Francisco", "Austin", "Chicago", "Seattle",
    "Boston", "Los Angeles", "Denver", "Atlanta", "Miami",
    "London", "Toronto", "Berlin", "Singapore", "Sydney",
]

ADJECTIVES = ["Apex", "Nova", "Flux", "Zen", "Arc", "Peak", "Core", "Bolt", "Drift", "Spark"]
NOUNS = ["Labs", "Works", "Systems", "Cloud", "Hub", "IO", "Tech", "AI", "Ventures", "Digital"]

random.seed(42)

companies = []
for i in range(1, 101):
    name = f"{random.choice(ADJECTIVES)}{random.choice(NOUNS)}"
    if random.random() > 0.5:
        name += f" {random.choice(['Inc', 'Corp', 'Ltd', 'Group'])}"
    companies.append({
        "id": i,
        "name": name,
        "industry": random.choice(INDUSTRIES),
        "annual_revenue_usd": round(random.uniform(500_000, 500_000_000), 2),
        "employees": random.randint(5, 5000),
        "hq_city": random.choice(CITIES),
    })

with open("companies.json", "w") as f:
    json.dump(companies, f, indent=2)

print(f"Generated {len(companies)} companies → companies.json")
