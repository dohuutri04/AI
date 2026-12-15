-- =============================================================================
-- EduConnect Database Schema for SQL Server (SSMS 21 / SQL Server 2019+)
-- =============================================================================
IF DB_ID(N'EduConnect') IS NULL
BEGIN
    CREATE DATABASE [EduConnect];
END
GO

USE [EduConnect];
GO

IF OBJECT_ID(N'dbo.users', N'U') IS NULL
CREATE TABLE dbo.users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL,
    email NVARCHAR(255) NOT NULL UNIQUE,
    password NVARCHAR(512) NOT NULL,
    avatar NVARCHAR(500) NULL,
    is_admin INT NOT NULL DEFAULT 0,
    wallet_balance FLOAT NOT NULL DEFAULT 0,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    bank_name NVARCHAR(255) DEFAULT N'',
    bank_account NVARCHAR(100) DEFAULT N'',
    bank_holder NVARCHAR(255) DEFAULT N'',
    student_rank NVARCHAR(50) DEFAULT N'bronze',
    rank_points INT DEFAULT 0,
    bonus_xp INT DEFAULT 0,
    reliability_score FLOAT DEFAULT 80,
    quality_score FLOAT DEFAULT 75,
    is_blocked INT DEFAULT 0,
    blocked_reason NVARCHAR(MAX) DEFAULT N'',
    blocked_at DATETIME2 NULL,
    inactivity_warnings INT DEFAULT 0,
    last_activity_at DATETIME2 NULL,
    last_warning_at DATETIME2 NULL,
    active_program_id INT NULL
);
GO

IF OBJECT_ID(N'dbo.categories', N'U') IS NULL
CREATE TABLE dbo.categories (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL,
    slug NVARCHAR(255) NOT NULL UNIQUE
);
GO

IF OBJECT_ID(N'dbo.courses', N'U') IS NULL
CREATE TABLE dbo.courses (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(255) NOT NULL,
    slug NVARCHAR(255) NOT NULL UNIQUE,
    description NVARCHAR(MAX) NULL,
    price FLOAT NULL DEFAULT 0,
    original_price FLOAT NULL DEFAULT 0,
    image NVARCHAR(500) NULL,
    instructor_id INT NULL REFERENCES dbo.users(id),
    category_id INT NULL REFERENCES dbo.categories(id),
    level NVARCHAR(50) DEFAULT N'beginner',
    duration NVARCHAR(100) DEFAULT N'0 giờ',
    total_lessons INT DEFAULT 0,
    total_students INT DEFAULT 0,
    rating FLOAT DEFAULT 0,
    is_featured INT DEFAULT 0,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    interest_count INT DEFAULT 0,
    is_locked INT DEFAULT 0
);
GO

IF OBJECT_ID(N'dbo.lessons', N'U') IS NULL
CREATE TABLE dbo.lessons (
    id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    title NVARCHAR(255) NOT NULL,
    video_url NVARCHAR(1000) NULL,
    duration_minutes INT DEFAULT 0,
    order_num INT DEFAULT 0,
    is_free INT DEFAULT 0
);
GO

IF OBJECT_ID(N'dbo.lesson_materials', N'U') IS NULL
CREATE TABLE dbo.lesson_materials (
    id INT IDENTITY(1,1) PRIMARY KEY,
    lesson_id INT NOT NULL REFERENCES dbo.lessons(id),
    title NVARCHAR(255) NOT NULL,
    content NVARCHAR(MAX) NULL,
    material_type NVARCHAR(50) DEFAULT N'document',
    order_num INT DEFAULT 0
);
GO

IF OBJECT_ID(N'dbo.lesson_exercises', N'U') IS NULL
CREATE TABLE dbo.lesson_exercises (
    id INT IDENTITY(1,1) PRIMARY KEY,
    lesson_id INT NOT NULL REFERENCES dbo.lessons(id),
    question NVARCHAR(MAX) NOT NULL,
    option_a NVARCHAR(MAX) NULL,
    option_b NVARCHAR(MAX) NULL,
    option_c NVARCHAR(MAX) NULL,
    option_d NVARCHAR(MAX) NULL,
    correct_answer NVARCHAR(10) NULL,
    explanation NVARCHAR(MAX) NULL,
    order_num INT DEFAULT 0
);
GO

IF OBJECT_ID(N'dbo.enrollments', N'U') IS NULL
CREATE TABLE dbo.enrollments (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    enrolled_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    progress INT DEFAULT 0,
    CONSTRAINT UQ_enrollments_user_course UNIQUE(user_id, course_id)
);
GO

IF OBJECT_ID(N'dbo.reviews', N'U') IS NULL
CREATE TABLE dbo.reviews (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    rating INT NOT NULL CHECK(rating BETWEEN 1 AND 5),
    comment NVARCHAR(MAX) NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.contacts', N'U') IS NULL
CREATE TABLE dbo.contacts (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL,
    email NVARCHAR(255) NOT NULL,
    message NVARCHAR(MAX) NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.password_resets', N'U') IS NULL
CREATE TABLE dbo.password_resets (
    id INT IDENTITY(1,1) PRIMARY KEY,
    email NVARCHAR(255) NOT NULL,
    token NVARCHAR(100) NOT NULL,
    expires_at DATETIME2 NOT NULL,
    used INT DEFAULT 0
);
GO

IF OBJECT_ID(N'dbo.wallet_transactions', N'U') IS NULL
CREATE TABLE dbo.wallet_transactions (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    type NVARCHAR(50) NOT NULL CHECK(type IN ('deposit','withdraw','purchase','refund')),
    amount FLOAT NOT NULL,
    description NVARCHAR(MAX) NULL,
    status NVARCHAR(50) DEFAULT N'completed' CHECK(status IN ('pending','completed','failed')),
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.delete_requests', N'U') IS NULL
CREATE TABLE dbo.delete_requests (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    reason NVARCHAR(MAX) NOT NULL,
    status NVARCHAR(50) DEFAULT N'pending',
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.deposit_requests', N'U') IS NULL
CREATE TABLE dbo.deposit_requests (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    amount FLOAT NOT NULL,
    transfer_content NVARCHAR(255) DEFAULT N'',
    bank_name NVARCHAR(255) DEFAULT N'',
    status NVARCHAR(50) DEFAULT N'pending',
    note NVARCHAR(MAX) DEFAULT N'',
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.lesson_progress', N'U') IS NULL
CREATE TABLE dbo.lesson_progress (
    user_id INT NOT NULL,
    lesson_id INT NOT NULL,
    completed_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    PRIMARY KEY (user_id, lesson_id)
);
GO

IF OBJECT_ID(N'dbo.lesson_quiz_attempts', N'U') IS NULL
CREATE TABLE dbo.lesson_quiz_attempts (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    lesson_id INT NOT NULL,
    course_id INT NOT NULL,
    total_questions INT NOT NULL,
    correct_answers INT NOT NULL,
    score_pct INT NOT NULL,
    passed INT DEFAULT 0,
    weak_points NVARCHAR(MAX) NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.lesson_study_plans', N'U') IS NULL
CREATE TABLE dbo.lesson_study_plans (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    lesson_id INT NOT NULL,
    course_id INT NOT NULL,
    score_pct INT NOT NULL,
    plan_json NVARCHAR(MAX) NOT NULL,
    progress_json NVARCHAR(MAX) DEFAULT N'[]',
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.course_files', N'U') IS NULL
CREATE TABLE dbo.course_files (
    id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    title NVARCHAR(255) NOT NULL,
    file_url NVARCHAR(1000) NOT NULL,
    file_name NVARCHAR(255) DEFAULT N'',
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.course_teachers', N'U') IS NULL
CREATE TABLE dbo.course_teachers (
    id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    teacher_id INT NOT NULL REFERENCES dbo.users(id),
    role_in_course NVARCHAR(50) DEFAULT N'teacher',
    status NVARCHAR(50) DEFAULT N'active' CHECK(status IN ('active','inactive')),
    joined_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    CONSTRAINT UQ_course_teachers UNIQUE(course_id, teacher_id)
);
GO

IF OBJECT_ID(N'dbo.course_teacher_invitations', N'U') IS NULL
CREATE TABLE dbo.course_teacher_invitations (
    id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    invited_user_id INT NOT NULL REFERENCES dbo.users(id),
    invited_by INT NOT NULL REFERENCES dbo.users(id),
    message NVARCHAR(MAX) DEFAULT N'',
    status NVARCHAR(50) DEFAULT N'pending' CHECK(status IN ('pending','accepted','rejected')),
    expires_at DATETIME2 NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.teacher_job_posts', N'U') IS NULL
CREATE TABLE dbo.teacher_job_posts (
    id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    title NVARCHAR(255) NOT NULL,
    description NVARCHAR(MAX) NOT NULL,
    requirements NVARCHAR(MAX) DEFAULT N'',
    status NVARCHAR(50) DEFAULT N'open' CHECK(status IN ('open','closed')),
    deadline DATETIME2 NULL,
    created_by INT NOT NULL REFERENCES dbo.users(id),
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.teacher_applications', N'U') IS NULL
CREATE TABLE dbo.teacher_applications (
    id INT IDENTITY(1,1) PRIMARY KEY,
    job_post_id INT NOT NULL REFERENCES dbo.teacher_job_posts(id),
    applicant_id INT NOT NULL REFERENCES dbo.users(id),
    bio NVARCHAR(MAX) NOT NULL,
    experience_summary NVARCHAR(MAX) DEFAULT N'',
    contact_email NVARCHAR(255) NOT NULL,
    contact_phone NVARCHAR(50) DEFAULT N'',
    status NVARCHAR(50) DEFAULT N'pending' CHECK(status IN ('pending','shortlisted','rejected','accepted')),
    review_note NVARCHAR(MAX) DEFAULT N'',
    reviewed_by INT NULL REFERENCES dbo.users(id),
    reviewed_at DATETIME2 NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    CONSTRAINT UQ_teacher_app UNIQUE(job_post_id, applicant_id)
);
GO

IF OBJECT_ID(N'dbo.teacher_application_attachments', N'U') IS NULL
CREATE TABLE dbo.teacher_application_attachments (
    id INT IDENTITY(1,1) PRIMARY KEY,
    application_id INT NOT NULL REFERENCES dbo.teacher_applications(id),
    file_type NVARCHAR(50) DEFAULT N'other' CHECK(file_type IN ('cv','certificate','avatar','other')),
    storage_provider NVARCHAR(100) NOT NULL,
    public_url NVARCHAR(1000) NOT NULL,
    storage_key NVARCHAR(500) NOT NULL,
    mime_type NVARCHAR(150) DEFAULT N'',
    size_bytes INT DEFAULT 0,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.teacher_application_read_states', N'U') IS NULL
CREATE TABLE dbo.teacher_application_read_states (
    user_id INT PRIMARY KEY REFERENCES dbo.users(id),
    last_seen_at DATETIME2 NULL
);
GO

IF OBJECT_ID(N'dbo.student_rank_history', N'U') IS NULL
CREATE TABLE dbo.student_rank_history (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    from_rank NVARCHAR(50) NOT NULL,
    to_rank NVARCHAR(50) NOT NULL,
    xp_at_upgrade INT DEFAULT 0,
    note NVARCHAR(MAX) DEFAULT N'',
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.user_evaluations', N'U') IS NULL
CREATE TABLE dbo.user_evaluations (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    evaluator_id INT NOT NULL REFERENCES dbo.users(id),
    reliability_rating INT NOT NULL CHECK(reliability_rating BETWEEN 0 AND 100),
    quality_rating INT NOT NULL CHECK(quality_rating BETWEEN 0 AND 100),
    comment NVARCHAR(MAX) DEFAULT N'',
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.ai_notifications', N'U') IS NULL
CREATE TABLE dbo.ai_notifications (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    notif_type NVARCHAR(100) NOT NULL,
    title NVARCHAR(255) NOT NULL,
    message NVARCHAR(MAX) NOT NULL,
    warning_step INT DEFAULT 0,
    is_read INT DEFAULT 0,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.course_prerequisites', N'U') IS NULL
CREATE TABLE dbo.course_prerequisites (
    id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    prerequisite_course_id INT NOT NULL REFERENCES dbo.courses(id),
    is_mandatory INT DEFAULT 1,
    CONSTRAINT UQ_course_prereq UNIQUE(course_id, prerequisite_course_id)
);
GO

IF OBJECT_ID(N'dbo.training_programs', N'U') IS NULL
CREATE TABLE dbo.training_programs (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(255) NOT NULL,
    slug NVARCHAR(255) NOT NULL UNIQUE,
    description NVARCHAR(MAX) DEFAULT N'',
    level NVARCHAR(50) DEFAULT N'beginner',
    career_outcome NVARCHAR(255) DEFAULT N'',
    badge_icon NVARCHAR(20) DEFAULT N'🎓',
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.program_courses', N'U') IS NULL
CREATE TABLE dbo.program_courses (
    id INT IDENTITY(1,1) PRIMARY KEY,
    program_id INT NOT NULL REFERENCES dbo.training_programs(id),
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    step_order INT DEFAULT 1,
    is_required INT DEFAULT 1,
    CONSTRAINT UQ_program_course UNIQUE(program_id, course_id)
);
GO

IF OBJECT_ID(N'dbo.course_interests', N'U') IS NULL
CREATE TABLE dbo.course_interests (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    interest_type NVARCHAR(50) DEFAULT N'bookmark',
    interest_score INT DEFAULT 10,
    updated_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    CONSTRAINT UQ_course_interest UNIQUE(user_id, course_id)
);
GO

IF OBJECT_ID(N'dbo.lesson_study_tracking', N'U') IS NULL
CREATE TABLE dbo.lesson_study_tracking (
    user_id INT NOT NULL,
    lesson_id INT NOT NULL,
    video_watched INT DEFAULT 0,
    video_progress_pct INT DEFAULT 0,
    watch_seconds INT DEFAULT 0,
    materials_viewed INT DEFAULT 0,
    viewed_material_ids NVARCHAR(MAX) DEFAULT N'[]',
    updated_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    PRIMARY KEY (user_id, lesson_id)
);
GO

IF OBJECT_ID(N'dbo.learner_monitoring_logs', N'U') IS NULL
CREATE TABLE dbo.learner_monitoring_logs (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    course_id INT NULL,
    lesson_id INT NULL,
    event_type NVARCHAR(100) NOT NULL,
    severity NVARCHAR(50) DEFAULT N'info',
    details NVARCHAR(MAX) DEFAULT N'',
    focus_delta INT DEFAULT 0,
    duration_seconds INT DEFAULT 0,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.user_home_settings', N'U') IS NULL
CREATE TABLE dbo.user_home_settings (
    user_id INT PRIMARY KEY REFERENCES dbo.users(id),
    daily_goal_minutes INT DEFAULT 45,
    preferred_study_time NVARCHAR(20) DEFAULT N'20:00',
    home_reminder_enabled INT DEFAULT 1,
    offline_mode_ready INT DEFAULT 1,
    home_streak INT DEFAULT 0,
    last_home_study_date NVARCHAR(20) NULL,
    updated_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.home_study_tasks', N'U') IS NULL
CREATE TABLE dbo.home_study_tasks (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    course_id INT NULL,
    lesson_id INT NULL,
    title NVARCHAR(255) NOT NULL,
    task_type NVARCHAR(50) DEFAULT N'practice',
    is_completed INT DEFAULT 0,
    study_minutes INT DEFAULT 0,
    due_date NVARCHAR(20) NULL,
    completed_at DATETIME2 NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO

IF OBJECT_ID(N'dbo.lesson_notes', N'U') IS NULL
CREATE TABLE dbo.lesson_notes (
    user_id INT NOT NULL,
    lesson_id INT NOT NULL,
    content NVARCHAR(MAX) DEFAULT N'',
    updated_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    PRIMARY KEY (user_id, lesson_id)
);
GO

IF OBJECT_ID(N'dbo.course_review_requests', N'U') IS NULL
CREATE TABLE dbo.course_review_requests (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL REFERENCES dbo.users(id),
    course_id INT NOT NULL REFERENCES dbo.courses(id),
    status NVARCHAR(50) DEFAULT N'awaiting_appeal',
    cancel_reason NVARCHAR(MAX) DEFAULT N'',
    student_reason NVARCHAR(MAX) DEFAULT N'',
    previous_progress INT DEFAULT 0,
    reviewer_id INT NULL REFERENCES dbo.users(id),
    reviewer_note NVARCHAR(MAX) DEFAULT N'',
    submitted_at DATETIME2 NULL,
    reviewed_at DATETIME2 NULL,
    created_at DATETIME2 NOT NULL DEFAULT GETDATE()
);
GO
