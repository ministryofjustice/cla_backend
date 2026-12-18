from cla_common.constants import REQUIRES_ACTION_BY

from cla_eventlog import event_registry
from cla_eventlog.constants import LOG_TYPES, LOG_LEVELS, LOG_ROLES, EVENT_GROUPS
from cla_eventlog.events import BaseEvent, None_if_owned_by_op_or_op_manager
from cla_eventlog.models import Log


class MeansTestEvent(BaseEvent):
    key = "means_test"
    codes = {
        "MT_CREATED": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [],
            "description": "Means test created",
            "stops_timer": False,
        },
        "MT_CHANGED": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [],
            "description": "Means test changed",
            "stops_timer": False,
        },
        "MT_PASSED": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [],
            "description": "Means test passed",
            "stops_timer": False,
        },
        "MT_FAILED": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [],
            "description": "Means test failed",
            "stops_timer": False,
        },
    }

    def get_log_code(self, **kwargs):
        status = kwargs["status"]
        lookup = {"created": "MT_CREATED", "changed": "MT_CHANGED", "passed": "MT_PASSED", "failed": "MT_FAILED"}

        return lookup[status]


event_registry.register(MeansTestEvent)


class CaseEvent(BaseEvent):
    key = "case"
    codes = {
        "CASE_CREATED": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [],
            "description": "Case created",
            "stops_timer": False,
        },
        "CASE_VIEWED": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.MINOR,
            "selectable_by": [],
            "description": "Case viewed",
            "stops_timer": False,
        },
        "COMPLAINT_FLAG_TOGGLED": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.MINOR,
            "selectable_by": [],
            "description": "Complaint flag toggled",
            "stops_timer": False,
        },
        "CALL_STARTED": {
            "type": LOG_TYPES.EVENT,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Operator started call",
            "stops_timer": False,
        },
        "CASE_ORGANISATION_SET": {
            "type": LOG_TYPES.SYSTEM,
            "level": LOG_LEVELS.MINOR,
            "selectable_by": [],
            "description": "Case organisation set",
            "stops_timer": False,
        },
    }

    def save_log(self, log):
        to_be_saved = True

        if log.code == "CASE_VIEWED" and log.timer:
            # checking that doesn't exist 'created' or 'viewed' log entry
            # for this timer in the db already do that I don't duplicate
            # events.
            # TODO: might be slow, is there a better way?
            to_be_saved = not Log.objects.filter(
                timer=log.timer, case=log.case, code__in=["CASE_CREATED", "CASE_VIEWED"]
            ).exists()
        elif log.code == "CALL_STARTED":
            to_be_saved = not Log.objects.filter(case=log.case, code="CALL_STARTED").exists()

        if to_be_saved:
            log.save(force_insert=True)

    def get_log_code(self, **kwargs):
        status = kwargs["status"]
        lookup = {
            "created": "CASE_CREATED",
            "viewed": "CASE_VIEWED",
            "complaint_flag_toggled": "COMPLAINT_FLAG_TOGGLED",
            "call_started": "CALL_STARTED",
        }

        return lookup[status]


event_registry.register(CaseEvent)


class SuspendCaseEvent(BaseEvent):
    key = "suspend_case"
    codes = {
        "INSUF": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Not enough info to continue",
            "stops_timer": True,
            "order": 10,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.INTERRUPTED,
            # Todo: use description after a&r is live
            "anr_description": "Not enough information to continue",
        },
        "ABND": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR, LOG_ROLES.SPECIALIST],
            "description": "Client abandoned call",
            "stops_timer": True,
            "order": 20,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.INTERRUPTED,
            # Todo: use description after a&r is live
            "anr_description": "Call ended by client",
        },
        "TERM": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR, LOG_ROLES.SPECIALIST],
            "description": "Hung up call",
            "stops_timer": True,
            "order": 30,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.INTERRUPTED,
            # Todo: use description after a&r is live
            "anr_description": "Call ended by operator",
        },
        "IRCB": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Booked appointment with senior member of staff",
            "stops_timer": True,
            "order": 40,
            "set_requires_action_by": REQUIRES_ACTION_BY.OPERATOR_MANAGER,
            "group": EVENT_GROUPS.ESCALATION,
            # Todo: use description after a&r is live
            "anr_description": "Manager callback",
        },
        "COPE": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Case opened in error",
            "order": 50,
            "stops_timer": True,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.DISCARD,
            # Todo: use description after a&r is live
            "anr_description": "No longer needed",
        },
        "DUPL": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Duplicate",
            "order": 60,
            "stops_timer": True,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.DISCARD,
            # Todo: use description after a&r is live
            "anr_description": "Duplicate",
        },
        "WROF": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Write off case - use only under senior instruction",
            "stops_timer": True,
            "order": 70,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.ESCALATION,
            # Todo: use description after a&r is live
            "anr_description": "Manager-approved write off",
        },
        "RDSP": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Sent back to Specialist",
            "stops_timer": True,
            "order": 80,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.RETURNING_CLIENT,
            # Todo: use description after a&r is live
            "anr_description": "Returned from provider: send back to same",
        },
        "SAME": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Read out prior alternate help",
            "stops_timer": True,
            "order": 90,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.RETURNING_CLIENT,
            # Todo: use description after a&r is live
            "anr_description": "Signpost to same help again",
        },
        "MRNB": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Manager reviewed non-billable",
            "stops_timer": True,
            "order": 100,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
        },
        "MRCC": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Manager reviewed compliant case",
            "stops_timer": True,
            "order": 110,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
        },
        "REFDPA": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Refused DPA",
            "stops_timer": True,
            "order": 120,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.INTERRUPTED,
            # Todo: use description after a&r is live
            "anr_description": "Client could not pass security questions",
        },
        "RELBD": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": u"Don't transfer / COI identifier",
            "stops_timer": True,
            "order": 130,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.RETURNING_CLIENT,
            # Todo: use description after a&r is live
            "anr_description": "Returned from provider: do not send back to same, see notes",
        },
        "RSTR": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "Restricted from service",
            "stops_timer": True,
            "order": 140,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.ESCALATION,
            # Todo: use description after a&r is live
            "anr_description": "Client blocked from this service",
        },
        "NOLA": {
            "type": LOG_TYPES.OUTCOME,
            "level": LOG_LEVELS.HIGH,
            "selectable_by": [LOG_ROLES.OPERATOR],
            "description": "No Legal Aid",
            "stops_timer": True,
            "order": 150,
            "set_requires_action_by": None_if_owned_by_op_or_op_manager,
            "group": EVENT_GROUPS.RETURNING_CLIENT,
            # Todo: use description after a&r is live
            "anr_description": "Returned from provider that no longer provides legal aid"
        },
    }


event_registry.register(SuspendCaseEvent)
