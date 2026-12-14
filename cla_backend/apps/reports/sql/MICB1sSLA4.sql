


all_rows as (
    ,c.laa_reference as "LAA_Reference"
      ,c.reference as "CaseReference"
      ,c.created as "DateCaseCreated"
      ,c.modified as "LastModifiedDate"
       ,log.code as "OutcomeCode"

       from cla_eventlog_log as log
       JOIN legalaid_case as c on c.id = log.case_id

       where 
       log.code = "CB4";
)


select
  "LAA_Reference"
  ,"CaseReference"
  ,"ContactType"
  ,"DateCaseCreated"
  ,"LastModifiedDate"
  ,"OutcomeCode"
  ,"CaseCategory"
  ,"CallbackWindowStart"
  ,"CallbackWindowEnd" 
  ,"MissedSLA"
  ,"MissedSLAMeasure"

  from all_rows; 
