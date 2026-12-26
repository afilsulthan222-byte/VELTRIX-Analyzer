# Planned Database Schema (SQLite via SQLAlchemy)

Implemented in Phase 4+. Every user-owned table includes `user_id` (or joins via a user-owned parent) and enforces ownership checks in backend queries.

- **`users`**: `id`, `email` (unique), `password_hash`, `full_name`, `consent_given`, `consent_timestamp`, `created_at`
- **`profiles`**: `id`, `user_id` (FK → `users.id`), `headline`, `college`, `branch`, `year`, `target_role`, `bio`
- **`resumes`**: `id`, `user_id` (FK), `source` (`builder` | `upload`), `title`, `structured_json`, `raw_text`, `filename`, `completion_pct`, `updated_at`
- **`job_analyses`**: `id`, `user_id` (FK), `resume_id` (FK), `job_title`, `raw_description`, `required_skills_json`, `preferred_skills_json`, `score_breakdown_json`, `compatibility_score` (nullable float)
- **`skill_gaps`**: `id`, `job_analysis_id` (FK → `job_analyses.id`), `skill_name`, `skill_group` (`required` | `preferred`), `status` (`Found` | `Unverified` | `Missing`), `evidence_text`, `reason`, `next_step`, `priority`
- **`learning_resources`**: `id`, `skill_topic`, `title`, `provider`, `level`, `url`, `url_verified` (boolean, default `false`)
- **`learning_progress`**: `id`, `user_id` (FK), `resource_id` (FK), `status` (`not_started` | `in_progress` | `completed`), `updated_at`
- **`vela_sessions`**: `id`, `user_id` (FK), `current_state`, `collected_data_json`, `updated_at`
