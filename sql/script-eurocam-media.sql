SELECT deployment_code as deploymentID, media_code as mediaID, file_media_name as fileName, file_media_typology_type as fileMediatype, start_time as timestamp, note as mediaComment, false as filePublic,file_media_name as filePath, false as favorite
FROM main.media
