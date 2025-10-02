select distinct
proj.project_code as id,
project_name as title,
proj.project_objectives || ' ' || pd.project_design_description || ' ' || pd.species_of_interest  as description,
project_admininistrator,
year_start::text || '-01-01' as start,
year_end::text || '-12-31' as "end",
sd.sampling_design_description as "samplingDesign",
pd.sensor_mode_type as "captureMethod",
pd.marked_individuals as "individualAnimals",
pd.classification_platform,
proj.research_groups_id,
projects_id,
string_to_array(rg.contact_people, ';') as "contact_people",
rg.project_contact,
rg.institution_name
FROM main.projects as proj
left outer join main.research_groups as rg on (rg.research_groups_id=proj.research_groups_id)
left outer join main.projects_design as pd on (proj.project_code = pd.project_code)
LEFT OUTER JOIN main.lu_sampling_design AS sd ON (sd.sampling_design_code=pd.sampling_design_code)
