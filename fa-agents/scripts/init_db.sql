-- 初始化数据库
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 投研任务表
CREATE TABLE IF NOT EXISTS research_tasks (
    id VARCHAR(64) PRIMARY KEY,
    stock_code VARCHAR(20) NOT NULL,
    stock_name VARCHAR(50),
    task_type VARCHAR(20) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    token_usage INTEGER DEFAULT 0,
    duration_seconds FLOAT,
    error_message TEXT
);

CREATE INDEX IF NOT EXISTS idx_tasks_stock ON research_tasks(stock_code);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON research_tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_created ON research_tasks(created_at);

-- 投研报告表
CREATE TABLE IF NOT EXISTS research_reports (
    id VARCHAR(64) PRIMARY KEY,
    task_id VARCHAR(64) NOT NULL,
    stock_code VARCHAR(20) NOT NULL,
    report_type VARCHAR(20) NOT NULL,
    content TEXT,
    bull_view TEXT,
    bear_view TEXT,
    neutral_view TEXT,
    final_conclusion TEXT,
    risk_level VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata_json JSONB
);

CREATE INDEX IF NOT EXISTS idx_reports_task ON research_reports(task_id);
CREATE INDEX IF NOT EXISTS idx_reports_stock ON research_reports(stock_code);
