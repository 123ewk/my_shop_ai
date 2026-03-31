"""
定时任务调度器模块

提供定时任务调度功能
"""
from flask_shop_1.scheduler.tasks import cleanup_team_invites
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from flask import Flask


scheduler = BackgroundScheduler()


def init_scheduler(app: Flask):
    """
    初始化定时任务调度器
    
    参数:
        app: Flask应用实例
    """
    # 在应用上下文中执行定时任务
    def scheduled_cleanup():
        with app.app_context():
            cleanup_team_invites()
    
    # 添加定时任务：每3天执行一次清理
    scheduler.add_job(
        func=scheduled_cleanup,
        trigger=IntervalTrigger(days=3),
        id='cleanup_team_invites',
        name='清理团队邀请数据',
        replace_existing=True
    )
    
    # 启动调度器
    if not scheduler.running:
        scheduler.start()
        print("[定时任务] 调度器已启动，团队邀请清理任务每3天执行一次")


def shutdown_scheduler():
    """
    关闭定时任务调度器
    """
    if scheduler.running:
        scheduler.shutdown()
        print("[定时任务] 调度器已关闭")
