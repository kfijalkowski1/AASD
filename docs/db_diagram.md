```mermaid
erDiagram
    users ||--|| user_contexts : "has persona"
    users ||--o{ sessions : "runs"
    scenarios ||--o{ sessions : "serves as template"
    sessions ||--|{ scenario_steps : "produces"
    scenario_steps ||--o{ actions : "evaluated via"
    sessions ||--o| quizzes : "includes"
    quizzes ||--|{ quiz_questions : "contains"
    users ||--o{ historical_contexts : "accumulates"
    sessions ||--o| historical_contexts : "aggregates into"
    historical_contexts ||--o{ reports : "generates"

    users {
        uuid id PK
        varchar email UK
        varchar display_name
        timestamptz created_at
    }

    user_contexts {
        uuid id PK
        uuid user_id FK "UK - 1:1 with users"
        varchar job_title "na jakim stanowisku"
        varchar department
        text responsibilities "czym sie zajmuje"
        jsonb coworkers "z kim pracuje (name, role, relation)"
        timestamptz updated_at
    }

    scenarios {
        uuid id PK
        varchar slug UK
        varchar title
        varchar attack_category "phishing, pretexting, BEC, etc."
        int difficulty "1..5"
        text template_prompt "template tylko"
        jsonb learning_objectives
        boolean is_active
        timestamptz created_at
    }

    sessions {
        uuid id PK "equals LangGraph thread_id / execution_id"
        uuid user_id FK
        uuid scenario_id FK
        varchar status "IN_PROGRESS | DONE | ABORTED"
        jsonb plan_payload "adapted plan from planner node"
        float total_score "wynik punktowy"
        float max_score
        int current_step_index
        text error_message
        timestamptz started_at
        timestamptz completed_at
    }

    scenario_steps {
        uuid id PK
        uuid session_id FK
        int step_index "0-based logical step in session"
        int attempt_no "scriptwriter retry count (action_try)"
        varchar state "PENDING | VERIFIED | REJECTED"
        varchar channel "EMAIL | CHAT"
        jsonb payload "sender, subject, body, links"
        boolean is_malicious "ground truth for judge"
        boolean is_terminal "action_is_terminal"
        text reject_details "guard feedback when REJECTED"
        timestamptz created_at
    }

    actions {
        uuid id PK "maps to action_id"
        uuid scenario_step_id FK "created only for VERIFIED steps"
        boolean opened "UserReaction.opened"
        boolean clicked "UserReaction.clicked"
        boolean flagged "UserReaction.flagged"
        text user_response "optional chat/email reply"
        float score "ocena (numeric)"
        text judge_feedback "ocena (qualitative feedback)"
        timestamptz reacted_at
    }

    quizzes {
        uuid id PK "maps to quiz_id"
        uuid session_id FK "UK - 1:1 with session"
        float score
        timestamptz created_at
        timestamptz completed_at
    }

    quiz_questions {
        uuid id PK
        uuid quiz_id FK
        int question_order
        text question_text
        jsonb options
        varchar correct_answer
        varchar user_answer
        boolean is_correct
        text explanation
    }

    historical_contexts {
        uuid id PK
        uuid user_id FK
        uuid source_session_id FK "session folded into this snapshot"
        jsonb raw_data "raw digest of session steps and user actions"
        jsonb aggregated_stats "click/flag rates, weak vectors, difficulty"
        timestamptz created_at
    }

    reports {
        uuid id PK "maps to debrief_id / generated_raport"
        uuid historical_context_id FK
        varchar report_type "SESSION_DEBRIEF | PERIODIC_SUMMARY"
        text content_markdown
        jsonb recommendations
        timestamptz acknowledged_at "set on user_debrief ack"
        timestamptz created_at
    }


```