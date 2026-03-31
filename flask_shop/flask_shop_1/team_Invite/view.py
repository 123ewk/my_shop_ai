from flask import request, g
from flask_restful import Resource
from flask_shop_1.models import db, User, Team, TeamInvite
from flask_shop_1.utils.token import login_required


class Team_Invite_View(Resource):
    """团队邀请主视图"""
    def get(self):
        return {'message': 'Team_Invite_View'}


class TeamApplyView(Resource):
    """申请加入团队视图"""
    method_decorators = [login_required]
    
    def post(self):
        """
        申请加入团队
        
        请求体:
        {
            "team_id": 1,              # 目标团队 ID (二选一)
            "team_name": "团队名称",    # 目标团队名称 (二选一)
            "expected_level": 1,       # 期望的权限等级 (可选，默认为 1)
            "message": "申请加入"       # 申请消息 (可选)
        }
        
        业务逻辑:
        1. 验证用户是否已加入团队
        2. 验证团队是否存在 (支持通过 ID 或名称查找)
        3. 创建申请记录
        4. 通知团队管理员
        """
        data = request.get_json()
        
        # 参数验证 - 支持 team_id 或 team_name
        if not data:
            return {'msg': '缺少请求参数', 'status': 400}, 400
        
        team_id = data.get('team_id')
        team_name = data.get('team_name')
        
        if not team_id and not team_name:
            return {'msg': '缺少 team_id 或 team_name 参数', 'status': 400}, 400
        
        expected_level = data.get('expected_level', 1)  # 默认期望等级为 1
        message = data.get('message', '')
        
        # 获取当前用户
        current_user_id = g.current_user.get('userid')
        if not current_user_id:
            return {'msg': '未找到当前用户', 'status': 401}, 401
        current_user = User.query.get(current_user_id)
        
        # 检查用户是否已经在团队中
        if current_user.team_id is not None:
            return {'msg': '您已加入团队，无法申请其他团队', 'status': 400}, 400
        
        # 查找团队 - 支持通过 ID 或名称
        team = None
        if team_name:
            # 通过团队名称查找
            team = Team.query.filter_by(name=team_name.strip()).first()
            if not team:
                return {'msg': '团队名称不存在，请检查后重试', 'status': 404}, 404
        else:
            # 通过团队 ID 查找
            team = Team.query.get(team_id)
            if not team:
                return {'msg': '团队不存在', 'status': 404}, 404
        
        # 使用找到的团队 ID
        team_id = team.id
        
        # 验证权限等级是否合法 (允许申请超级管理员，审批时会检查上限)
        if expected_level < 0:
            return {'msg': '权限等级必须大于等于 0', 'status': 400}, 400
        
        # 检查是否已经存在待处理的申请
        existing_invite = TeamInvite.query.filter_by(
            invitee_id=current_user.id,
            team_id=team_id,
            status=0,
            invite_type=2
        ).first()
        
        if existing_invite:
            return {'msg': '您已有待处理的申请', 'status': 400}, 400
        
        # 获取团队管理员 (level=0 的用户)
        admin_users = User.query.filter_by(team_id=team_id, level=0).all()
        if not admin_users:
            return {'msg': '该团队没有管理员', 'status': 500}, 500
        
        # 使用第一个管理员作为被邀请人 (代表团队)
        team_admin = admin_users[0]
        
        # 创建申请记录
        invite = TeamInvite(
            invite_type=2,  # 2-申请
            status=0,       # 0-待处理
            inviter_id=current_user.id,
            invitee_id=team_admin.id,
            team_id=team_id,
            invite_level=expected_level,
            message=message
        )
        
        db.session.add(invite)
        db.session.commit()
        
        return {
            'msg': '申请已提交，等待管理员审核',
            'status': 201,
            'data': invite.to_dict()
        }, 201


class TeamInviteRespondView(Resource):
    """
    响应团队邀请/申请视图
    
    支持两种场景:
    1. 管理员审核申请(invite_type=2): 管理员同意/拒绝申请
    2. 被邀请人响应邀请(invite_type=1): 被邀请人同意/拒绝邀请
    """
    method_decorators = [login_required]
    
    def post(self, invite_id):
        """
        响应团队邀请或申请
        
        URL 参数:
        - invite_id: 邀请/申请 ID
        
        请求体:
        {
            "status": 1,              # 1-同意，2-拒绝
            "final_level": 1          # 最终授予的权限等级 (仅管理员审核申请时有效)
        }
        
        业务逻辑:
        1. 验证邀请/申请是否存在
        2. 根据邀请类型验证操作人权限:
           - invite_type=1(邀请): 被邀请人(invitee)可以响应
           - invite_type=2(申请): 团队管理员可以响应
        3. 根据响应类型处理:
           - 同意：将用户加入团队，设置权限等级
           - 拒绝：更新状态为拒绝
        """
        data = request.get_json()
        
        if not data or 'status' not in data:
            return {'msg': '缺少 status 参数', 'status': 400}, 400
        
        status = data.get('status')
        final_level = data.get('final_level', 1)
        
        if status not in [1, 2]:
            return {'msg': 'status 必须为 1(同意) 或 2(拒绝)', 'status': 400}, 400
        
        current_user_id = g.current_user.get('userid')
        if not current_user_id:
            return {'msg': '未找到当前用户', 'status': 401}, 401
        current_user = User.query.get(current_user_id)
        
        invite = TeamInvite.query.get(invite_id)
        if not invite:
            return {'msg': '邀请/申请不存在', 'status': 404}, 404
        
        if invite.status != 0:
            return {'msg': '该邀请/申请已处理', 'status': 400}, 400
        
        if invite.invite_type == 1:
            if current_user.id != invite.invitee_id:
                return {'msg': '无权限操作，只有被邀请人可以响应邀请', 'status': 403}, 403
        elif invite.invite_type == 2:
            if current_user.team_id != invite.team_id or current_user.level != 0:
                return {'msg': '无权限操作，只有团队管理员可以审核申请', 'status': 403}, 403
        else:
            return {'msg': '未知的邀请类型', 'status': 400}, 400
        
        if status == 1:
            if invite.invite_type == 2:
                applicant = User.query.get(invite.inviter_id)
                grant_level = final_level
            else:
                applicant = User.query.get(invite.invitee_id)
                grant_level = invite.invite_level
            
            if not applicant:
                return {'msg': '用户不存在', 'status': 404}, 404
            
            if applicant.team_id is not None:
                return {'msg': '用户已加入其他团队', 'status': 400}, 400
            
            if grant_level < 0:
                grant_level = 1
            
            if grant_level == 0:
                existing_admin_count = User.query.filter_by(
                    team_id=invite.team_id, 
                    level=0
                ).count()
                if existing_admin_count >= 3:
                    return {'msg': '该团队超级管理员已达上限', 'status': 400}, 400
            
            applicant.team_id = invite.team_id
            applicant.level = grant_level
            
            invite.status = 1
            invite.invite_level = grant_level
            
            db.session.commit()
            
            return {
                'msg': '已同意加入团队',
                'status': 200,
                'data': {
                    'user': applicant.to_dict(),
                    'team_id': invite.team_id,
                    'level': grant_level
                }
            }
        else:
            invite.status = 2
            db.session.commit()
            
            if invite.invite_type == 1:
                return {'msg': '已拒绝邀请', 'status': 200}
            else:
                return {'msg': '已拒绝申请', 'status': 200}


class AvailableTeamsView(Resource):
    """可申请加入的团队列表视图"""
    method_decorators = [login_required]
    
    def get(self):
        """
        获取可申请加入的团队列表
        
        业务逻辑:
        1. 验证用户是否已加入团队
        2. 查询所有接受申请的团队
        3. 排除已有待处理申请的团队
        """
        # 获取当前用户
        current_user_id = g.current_user.get('userid')
        if not current_user_id:
            return {'msg': '未找到当前用户', 'status': 401}, 401
        current_user = User.query.get(current_user_id)
        
        # 检查用户是否已经在团队中
        if current_user.team_id is not None:
            return {
                'msg': '您已加入团队',
                'status': 400,
                'current_team': current_user.team.to_dict() if current_user.team else None
            }, 400
        
        # 查询所有团队
        all_teams = Team.query.all()
        
        # 获取用户已申请的团队 ID 列表
        applied_team_ids = db.session.query(TeamInvite.team_id).filter_by(
            inviter_id=current_user.id,
            invite_type=2,
            status=0
        ).all()
        applied_team_ids = [t[0] for t in applied_team_ids]
        
        # 过滤团队列表
        available_teams = []
        for team in all_teams:
            if team.id not in applied_team_ids:
                team_info = team.to_dict()
                # 获取团队管理员信息
                admins = User.query.filter_by(team_id=team.id, level=0).all()
                team_info['admin_count'] = len(admins)
                available_teams.append(team_info)
        
        return {
            'msg': '获取成功',
            'status': 200,
            'data': {
                'teams': available_teams,
                'total': len(available_teams)
            }
        }


class MyInvitesView(Resource):
    """我的邀请/申请列表视图"""
    method_decorators = [login_required]
    
    def get(self):
        """
        获取当前用户的邀请/申请列表
        
        查询参数:
        - type: received(收到的) 或 sent(发出的),默认 received
        """
        # 获取当前用户
        current_user_id = g.current_user.get('userid')
        if not current_user_id:
            return {'msg': '未找到当前用户', 'status': 401}, 401
        current_user = User.query.get(current_user_id)
        
        invite_type = request.args.get('type', 'received')
        
        if invite_type == 'sent':
            # 获取发出的邀请/申请
            invites = TeamInvite.query.filter_by(inviter_id=current_user.id).order_by(
                TeamInvite.create_time.desc()
            ).all()
        else:
            # 获取收到的邀请/申请
            invites = TeamInvite.query.filter_by(invitee_id=current_user.id).order_by(
                TeamInvite.create_time.desc()
            ).all()
        
        return {
            'msg': '获取成功',
            'status': 200,
            'data': {
                'invites': [invite.to_dict() for invite in invites],
                'total': len(invites)
            }
        }


class CancelInviteView(Resource):
    """撤销邀请/申请视图"""
    method_decorators = [login_required]
    
    def post(self, invite_id):
        """
        撤销邀请或申请
        
        URL 参数:
        - invite_id: 邀请/申请 ID
        
        业务逻辑:
        1. 验证邀请/申请是否存在
        2. 验证操作人权限（只有发起人可以撤销）
        3. 将状态更新为已拒绝(2)
        """
        current_user_id = g.current_user.get('userid')
        if not current_user_id:
            return {'msg': '未找到当前用户', 'status': 401}, 401
        current_user = User.query.get(current_user_id)
        
        invite = TeamInvite.query.get(invite_id)
        if not invite:
            return {'msg': '邀请/申请不存在', 'status': 404}, 404
        
        if invite.status != 0:
            return {'msg': '该邀请/申请已处理，无法撤销', 'status': 400}, 400
        
        # 验证权限：只有发起人可以撤销
        # invite_type=1(邀请): inviter是邀请人，可以撤销
        # invite_type=2(申请): inviter是申请人，可以撤销
        if current_user.id != invite.inviter_id:
            return {'msg': '无权限操作，只有发起人可以撤销', 'status': 403}, 403
        
        invite.status = 2
        db.session.commit()
        
        return {'msg': '已撤销', 'status': 200}


class PendingInviteCountView(Resource):
    """
    获取未处理邀请数量视图
    
    返回当前用户收到的待处理邀请数量
    """
    method_decorators = [login_required]
    
    def get(self):
        """
        获取当前用户未处理的邀请数量
        
        返回:
        {
            "msg": "获取成功",
            "status": 200,
            "data": {
                "count": 5,
                "invites": [...],  # 未处理的邀请列表
                "invites_count": 3,  # 收到的邀请数量
                "applies_count": 2   # 收到的申请数量（仅管理员可见）
            }
        }
        """
        current_user_id = g.current_user.get('userid')
        if not current_user_id:
            return {'msg': '未找到当前用户', 'status': 401}, 401
        current_user = User.query.get(current_user_id)
        
        # 获取收到的待处理邀请
        pending_invites = TeamInvite.query.filter_by(
            invitee_id=current_user.id,
            status=0
        ).all()
        
        # 统计邀请数量 (invite_type=1)
        invites_count = sum(1 for i in pending_invites if i.invite_type == 1)
        
        # 统计申请数量 (invite_type=2)，仅管理员可见
        applies_count = sum(1 for i in pending_invites if i.invite_type == 2)
        
        return {
            'msg': '获取成功',
            'status': 200,
            'data': {
                'count': len(pending_invites),
                'invites': [invite.to_dict() for invite in pending_invites],
                'invites_count': invites_count,
                'applies_count': applies_count
            }
        }
