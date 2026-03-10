
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select model_name
from "serving"."public"."stg_model_performance"
where model_name is null



  
  
      
    ) dbt_internal_test