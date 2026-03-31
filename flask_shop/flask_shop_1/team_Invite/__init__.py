from flask import Blueprint
from flask_restful import Api

trea_invite_bp = Blueprint('team_Invite', __name__ , url_prefix='/team_Invite')
api = Api(trea_invite_bp)

from .view import (
    Team_Invite_View,
    TeamApplyView,
    TeamInviteRespondView,
    AvailableTeamsView,
    MyInvitesView,
    CancelInviteView,
    PendingInviteCountView
)

# 注册路由
api.add_resource(Team_Invite_View, '/')
api.add_resource(TeamApplyView, '/apply')
api.add_resource(TeamInviteRespondView, '/<int:invite_id>/respond')
api.add_resource(CancelInviteView, '/<int:invite_id>/cancel')
api.add_resource(AvailableTeamsView, '/available_teams')
api.add_resource(MyInvitesView, '/my_invites')
api.add_resource(PendingInviteCountView, '/pending_count')
