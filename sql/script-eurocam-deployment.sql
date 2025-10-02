SELECT
dep.camera_code as "cameraID",
cam.brand || ' ' || cam.model as "cameraModel",
study_area_code,
deployment_code as "deploymentID",
location_name as "locationName",
latitude,
longitude,
start_deployment as "deploymentStart",
end_deployment as "deploymentEnd",
end_deployment_code,
case
when lower(orientation_type) = 'north' then 0
when lower(orientation_type) = 'north-east' then 45
when lower(orientation_type) = 'east' then 90
when lower(orientation_type) = 'south east' then 135
when lower(orientation_type) = 'south' then 180
when lower(orientation_type) = 'south west' then 225
when lower(orientation_type) = 'west' then 270
when lower(orientation_type) = 'north west' then 315
else null end as "cameraHeading",
slope,
aspect_type,
case
when lower(bait_type) = 'none' then 'false'
when lower(bait_type) = 'foot' then 'true'
when lower(bait_type) = 'scent' then 'true'
else bait_type end as "baitUse",
bait_description,
camera_height as "cameraHeight",
camera_angle as "cameraTill",
hunting,
detection_zone_type,
ir_mode_type,
flash_type,
images_trigger_daytime,
images_trigger_nighttime,
trigger_delay_day as "cameraDelay",
trigger_delay_day,
trigger_delay_night,
"comments" || ' ' || note as "deploymentComments",
distance_road_m,
deployment_time_exact,
case
when deployment_time_exact is true then false
when deployment_time_exact is false then true
end as "timestampIssues"
FROM main.deployments as dep
left outer join main.cameras as cam on (cam.camera_code=dep.camera_code)