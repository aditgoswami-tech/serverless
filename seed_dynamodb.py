import json
import os
import sys
import boto3


def main() -> None:
    table_name = os.environ.get("TABLE_NAME", "ResumeApiTable")
    data_path = os.environ.get("RESUME_JSON", "data/resume.json")

    with open(data_path, "r", encoding="utf-8") as f:
        resume = json.load(f)

    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table(table_name)

    items = []

    profile = resume.get("profile", {})
    if profile:
        items.append({"PK": "PROFILE", "SK": "MAIN", "data": profile})

    for idx, exp in enumerate(resume.get("experience", []), start=1):
        items.append({
            "PK": "EXPERIENCE",
            "SK": exp.get("id", f"EXP#{idx:02d}"),
            "data": exp,
        })

    for idx, edu in enumerate(resume.get("education", []), start=1):
        items.append({
            "PK": "EDUCATION",
            "SK": edu.get("id", f"EDU#{idx:02d}"),
            "data": edu,
        })

    for idx, skill in enumerate(resume.get("skills", []), start=1):
        items.append({
            "PK": "SKILLS",
            "SK": skill.get("id", f"SKILL#{idx:02d}"),
            "data": skill,
        })

    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)

    print(f"Seeded {len(items)} items into {table_name}.")


if __name__ == "__main__":
    if not os.path.exists(os.environ.get("RESUME_JSON", "data/resume.json")):
        sys.exit("Resume JSON file not found.")
    main()
