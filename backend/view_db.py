#!/usr/bin/env python3
"""
Simple script to view database contents
Usage: python view_db.py
"""

from database import SessionLocal, Campaign, Job
from tabulate import tabulate

def view_campaigns():
    """View all campaigns"""
    db = SessionLocal()
    try:
        campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
        
        if not campaigns:
            print("📭 No campaigns found")
            return
        
        data = []
        for c in campaigns:
            data.append([
                c.id[:8] + "...",
                c.campaign_name,
                len(c.products),
                len(c.target_markets),
                c.created_at.strftime("%Y-%m-%d %H:%M")
            ])
        
        print("\n📋 CAMPAIGNS")
        print(tabulate(data, headers=["ID", "Name", "Products", "Markets", "Created"], tablefmt="grid"))
    finally:
        db.close()

def view_jobs():
    """View all jobs"""
    db = SessionLocal()
    try:
        jobs = db.query(Job).order_by(Job.created_at.desc()).all()
        
        if not jobs:
            print("📭 No jobs found")
            return
        
        data = []
        for j in jobs:
            status_emoji = {
                "pending": "⏳",
                "processing": "🔄",
                "completed": "✅",
                "failed": "❌"
            }.get(j.status.value, "❓")
            
            data.append([
                j.job_id[:8] + "...",
                j.campaign_name,
                f"{status_emoji} {j.status.value}",
                f"{j.progress}%",
                f"{j.completed_creatives}/{j.total_creatives}",
                j.created_at.strftime("%Y-%m-%d %H:%M")
            ])
        
        print("\n⚙️  JOBS")
        print(tabulate(data, headers=["Job ID", "Campaign", "Status", "Progress", "Creatives", "Created"], tablefmt="grid"))
    finally:
        db.close()

if __name__ == "__main__":
    print("🗄️  Genga Studio Database Viewer")
    print("=" * 80)
    view_campaigns()
    print()
    view_jobs()
    print()

