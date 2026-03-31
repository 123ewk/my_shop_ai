"""
定时任务模块

用于管理定时清理数据库的任务
"""
from datetime import datetime, timedelta
from flask_shop_1.models import db, TeamInvite


def cleanup_team_invites():
    """
    清理团队邀请数据
    
    清理规则:
    1. 已处理的邀请(状态为已同意或已拒绝)全部清除
    2. 超过7天未处理的邀请(状态为待处理)自动清除
    
    返回:
        dict: 包含清理统计信息
    """
    try:
        now = datetime.now()
        seven_days_ago = now - timedelta(days=7)
        
        # 统计清理前的数量
        total_before = TeamInvite.query.count()
        
        # 清理已处理的邀请 (status = 1 已同意 或 status = 2 已拒绝)
        processed_deleted = TeamInvite.query.filter(
            TeamInvite.status.in_([1, 2])
        ).delete()
        
        # 清理超过7天未处理的邀请 (status = 0 待处理)
        expired_deleted = TeamInvite.query.filter(
            TeamInvite.status == 0,
            TeamInvite.create_time < seven_days_ago
        ).delete()
        
        db.session.commit()
        
        # 统计清理后的数量
        total_after = TeamInvite.query.count()
        
        result = {
            'success': True,
            'timestamp': now.strftime('%Y-%m-%d %H:%M:%S'),
            'total_before': total_before,
            'total_after': total_after,
            'processed_deleted': processed_deleted,
            'expired_deleted': expired_deleted,
            'total_deleted': processed_deleted + expired_deleted
        }
        
        print(f"[定时清理] 团队邀请清理完成: {result}")
        return result
        
    except Exception as e:
        db.session.rollback()
        error_msg = f"[定时清理] 清理失败: {str(e)}"
        print(error_msg)
        return {
            'success': False,
            'error': str(e),
            'timestamp': now.strftime('%Y-%m-%d %H:%M:%S')
        }


def get_pending_invite_count(user_id):
    """
    获取用户未处理的邀请数量
    
    参数:
        user_id: 用户ID
        
    返回:
        int: 未处理的邀请数量
    """
    count = TeamInvite.query.filter_by(
        invitee_id=user_id,
        status=0
    ).count()
    return count
