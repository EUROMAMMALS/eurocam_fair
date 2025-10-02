SELECT
media_code "mediaID",
observation_code "observationID",
--observation_timestamp,
--observation_typology_type "observationType", is_empty,
--observation_typology_type,
CASE
WHEN is_empty= 'true' THEN 'blank'
ELSE observation_typology_type END AS "observationType",
scientific_name_code "scientificName",
--vernacular_name,
uncertainty_code "classificationProbability",
accuracy, ---map to Uncertainty_code
animal_number as "count",
age_class_code as lifeStage,
sex_type as sex,
animal_code "individualID",
CASE WHEN is_marked = TRUE THEN COALESCE(animal_note || ' ', '') || 'animal marked with collar/eartag etc' ELSE animal_note END AS "observationComments",
distance_m "individualPositionRadius",
behaviour_note "behaviour",
recorded_time,
recorded_time_zone,
recorded_time AT TIME ZONE CASE
WHEN upper(recorded_time_zone) = 'CET'  THEN 'Europe/Berlin'     -- CET = UTC+1
WHEN upper(recorded_time_zone) IN ('CEST') THEN 'Europe/Berlin' -- CEST = UTC+2
WHEN upper(recorded_time_zone) = 'EET'  THEN 'Europe/Athens'    -- EET = UTC+2
WHEN upper(recorded_time_zone) = 'WET'  THEN 'Europe/Lisbon'    -- WET = UTC+0
WHEN upper(recorded_time_zone) = 'WEST' THEN 'Europe/Lisbon'    -- WEST = UTC+1 (daylight)
WHEN upper(recorded_time_zone) IN ('TURKEY TIME','TRT', 'EUROPE/ISTANBUL','ISTANBUL') THEN 'Europe/Istanbul' -- UTC+3
ELSE 'UTC' END AS eventStart,
deployment_code "deploymentID",
'human' classificationMethod
FROM main.observations where obs_validity_code=1