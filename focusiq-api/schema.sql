-- CalmIn30 / FocusIQ: survey + check-in database
-- Run once in Supabase: Dashboard -> SQL Editor -> New query -> paste -> Run

create table if not exists public.checkins (
    id                bigint generated always as identity primary key,
    created_at        timestamptz not null default now(),
    source            text not null default 'app',   -- 'app' or 'google_form'

    -- lifestyle answers
    stress_level      smallint not null check (stress_level between 1 and 10),
    sleep_hours       real     check (sleep_hours between 0 and 14),
    exercise_days     smallint check (exercise_days between 0 and 7),
    study_hours       real     check (study_hours between 0 and 16),
    caffeine          smallint check (caffeine between 0 and 5),
    phone_before_bed  smallint check (phone_before_bed between 0 and 2),  -- 0 <15min, 1 15-30, 2 30+
    bedtime           smallint check (bedtime between 0 and 3),           -- 0 <10PM ... 3 after 3AM

    -- the 5 focus questions, RAW answers 1-5 (1 = Strongly disagree, 5 = Strongly agree)
    -- (the API requires all 5; a few old Google Form rows have blanks)
    focus_25min       real check (focus_25min    between 1 and 5),
    mind_wandered     real check (mind_wandered  between 1 and 5),
    finished_tasks    real check (finished_tasks between 1 and 5),
    delayed_start     real check (delayed_start  between 1 and 5),
    last_minute       real check (last_minute    between 1 and 5),

    -- computed by the API from the answers above (the training targets)
    focus_score       real not null,   -- 1-5, higher = better focus
    procrastination   real not null,   -- 1-5, higher = more procrastination

    -- what the model predicted at the time (to measure accuracy later)
    predicted_focus   real,
    model_version     text
);

-- Lock the table: no public access. Only the API (service-role key, server-side) can read/write.
alter table public.checkins enable row level security;
grant select, insert on public.checkins to service_role;
