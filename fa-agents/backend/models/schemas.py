from sqlalchemy import Column, String, Text, DateTime, Integer, Float, JSON, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

from core.config import settings

Base = declarative_base()
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine)


class ResearchTask(Base):
    """投研任务表"""
    __tablename__ = "research_tasks"

    id = Column(String(64), primary_key=True)
    stock_code = Column(String(20), nullable=False, index=True)
    stock_name = Column(String(50))
    task_type = Column(String(20), nullable=False)  # stock_research, daily_report
    status = Column(String(20), default="pending")  # pending, running, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    token_usage = Column(Integer, default=0)
    duration_seconds = Column(Float)
    error_message = Column(Text)


class ResearchReport(Base):
    """投研报告表"""
    __tablename__ = "research_reports"

    id = Column(String(64), primary_key=True)
    task_id = Column(String(64), nullable=False, index=True)
    stock_code = Column(String(20), nullable=False, index=True)
    report_type = Column(String(20), nullable=False)
    content = Column(Text)
    bull_view = Column(Text)
    bear_view = Column(Text)
    neutral_view = Column(Text)
    final_conclusion = Column(Text)
    risk_level = Column(String(10))  # low, medium, high
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata_json = Column(JSON)  # 额外元数据
