WITH all_rows AS (
    SELECT
        c.laa_reference     AS "LAA_Reference",
        c.reference         AS "CaseReference",
        c.source            AS "ContactType",
        c.created           AS "DateCaseCreated",
        c.modified          AS "LastModifiedDate",
        log.code            AS "OutcomeCode",
        category.code       AS "CaseCategory",
        trim((log.context->'requires_action_at')::text, '"')::timestamptz                         AS "CallbackWindowStart",
        trim((log.context->'requires_action_at')::text, '"')::timestamptz + interval '30 minutes' AS "CallbackWindowEnd",
        NULL                AS "MissedSLA",
        NULL                AS "MissedSLAMeasure"
    FROM cla_eventlog_log AS log
    JOIN legalaid_case AS c
        ON c.id = log.case_id
    LEFT OUTER JOIN diagnosis_diagnosistraversal AS diagnosis
        ON c.diagnosis_id = diagnosis.id
    LEFT OUTER JOIN legalaid_category AS category
        ON diagnosis.category_id = category.id
    WHERE log.code IN ('CB1', 'CB2', 'CB3')
)

SELECT
    "LAA_Reference",
    "CaseReference",
    "ContactType",
    "DateCaseCreated",
    "LastModifiedDate",
    "OutcomeCode",
    "CaseCategory",
    "CallbackWindowStart",
    "CallbackWindowEnd",
    "MissedSLA",
    "MissedSLAMeasure"
FROM all_rows;