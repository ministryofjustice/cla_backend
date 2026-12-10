



SELECT 
   "LAA_Reference", 
   "Case reference",
   "Contact type",
   "Date case created",
   "Last modified date",
   "Outcome code",
   "Case category",
   callback_window_start, 
   callback_window_end, 
   missed_sla, 
   misssed_sla_measure
   WHEN source IN ('WEB', 'PHONE') AND 

   END as missed_sla_1

   from all_rows
   WHERE %(from_date)s < 
 





