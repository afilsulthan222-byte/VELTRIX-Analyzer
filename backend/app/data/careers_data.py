"""Aggregator and idempotent SQLite seeder for all 20 unique careers & 12-month roadmaps."""

from __future__ import annotations

from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.data.careers_seed_a import CAREERS_A
from app.data.careers_seed_b import CAREERS_B
from app.data.careers_seed_c import CAREERS_C
from app.data.careers_seed_d import CAREERS_D
from app.models.entities import (
    Career,
    CareerMonth,
    CareerProject,
    CareerResource,
    CareerTask,
    CareerTopic,
)

ALL_CAREERS: List[Dict[str, Any]] = [*CAREERS_A, *CAREERS_B, *CAREERS_C, *CAREERS_D]


def seed_careers(db: Session) -> None:
    """Seed all 20 careers with unique 12-month roadmaps idempotently."""
    existing_slugs = {row[0] for row in db.query(Career.slug).all()}

    for spec in ALL_CAREERS:
        if spec["slug"] in existing_slugs:
            continue

        career = Career(
            slug=spec["slug"],
            title=spec["title"],
            category=spec["category"],
            description=spec["description"],
            overview=spec["overview"],
            what_they_do=spec["what_they_do"],
            daily_responsibilities=spec["daily_responsibilities"],
            required_skills=spec["required_skills"],
            programming_languages=spec["programming_languages"],
            tools_technologies=spec["tools_technologies"],
            education_requirements=spec["education_requirements"],
            career_opportunities=spec["career_opportunities"],
            difficulty=spec["difficulty"],
            icon=spec["icon"],
            estimated_duration=spec["estimated_duration"],
        )
        db.add(career)
        db.flush()

        month_id_by_num: Dict[int, int] = {}
        for m in spec["months"]:
            month = CareerMonth(
                career_id=career.id,
                month_number=m["month_number"],
                title=m["title"],
                description=m["description"],
                learning_objectives=m["learning_objectives"],
                skills_developed=m["skills_developed"],
                tools_to_learn=m["tools_to_learn"],
                practical_exercises=m["practical_exercises"],
                assignments=m["assignments"],
                expected_outcomes=m["expected_outcomes"],
            )
            db.add(month)
            db.flush()
            month_id_by_num[m["month_number"]] = month.id

            first_topic_id = None
            for t in m["topics"]:
                topic = CareerTopic(
                    month_id=month.id,
                    topic_name=t["topic_name"],
                    description=t["description"],
                )
                db.add(topic)
                db.flush()
                if first_topic_id is None:
                    first_topic_id = topic.id

            for idx, tk in enumerate(m["tasks"]):
                db.add(
                    CareerTask(
                        month_id=month.id,
                        task_name=tk["task_name"],
                        task_description=tk["task_description"],
                        sort_order=idx,
                    )
                )

            for r in m["resources"]:
                db.add(
                    CareerResource(
                        topic_id=first_topic_id,
                        month_id=month.id,
                        title=r["title"],
                        resource_url=r["resource_url"],
                        resource_type=r["resource_type"],
                        provider=r["provider"],
                    )
                )

        for p in spec["projects"]:
            db.add(
                CareerProject(
                    career_id=career.id,
                    month_id=month_id_by_num.get(p["month_number"]),
                    project_name=p["project_name"],
                    description=p["description"],
                    skills_required=p["skills_required"],
                    technologies=p["technologies"],
                    objectives=p["objectives"],
                    implementation_tasks=p["implementation_tasks"],
                    expected_output=p["expected_output"],
                    difficulty=p["difficulty"],
                    is_major=p.get("is_major", False),
                )
            )

    db.commit()
