#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Core functions and classes used in others app

AUTHOR:     Luca Delucchi, Fondazione Edmund Mach, Italy
COPYRIGHT:  (C) 2025 Luca Delucchi
            This program is free software under the GNU General
            Public License (>=v3).
"""

import os
import argparse
import tempfile
from configparser import ConfigParser
from sqlalchemy import create_engine
import shapely
import pandas as pd
import geopandas as gpd

# import geopandas as gpd
from camtrap_package import package


def set_connection():
    config = ConfigParser()
    config.read("setting.ini")
    dbsett = config["eurocam_db"]
    db_connection_url = "postgresql://{us}:{pas}@{host}:{port}/{db}".format(
        us=dbsett["user"],
        pas=dbsett["password"],
        host=dbsett["host"],
        port=dbsett["port"],
        db=dbsett["db"],
    )
    return create_engine(db_connection_url)


def main():
    parser = argparse.ArgumentParser(
        description="Create camtrap package from EuroCam database"
    )
    parser.add_argument(
        "-c", "--code", type=str, help="Project code to filter", default=None
    )
    parser.add_argument(
        "-i", "--institution", type=str, help="Institution name to filter", default=None
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        help="Output directory (default: system temp directory)",
        default=tempfile.gettempdir(),
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version="%(prog)s 0.1",
        default="1.0.2",
        help="CamTrapDP version (default: %(default)s)",
    )
    args = parser.parse_args()
    calculate(
        code=args.code,
        institution=args.institution,
        output=args.output,
        version=args.version,
    )


def calculate(
    code=None, institution=None, output=tempfile.gettempdir(), version="1.0.2"
):
    """Main function to create camtrap package from EuroCam database.

    Args:
        code (str, optional): Project code to filter. Defaults to None.
        institution (str, optional): Institution name to filter. Defaults to None.
    """
    # set connection
    con = set_connection()

    # open and read sql for metadata
    with open("sql/script-eurocam-metadata.sql", "r") as f:
        meta_sql = f.read()
    # add where condition, it could be project name or institution name
    if code:
        meta_sql += f" WHERE proj.project_code = '{code}'"
    elif institution:
        meta_sql += f" WHERE rg.institution_name = '{institution}'"
    else:
        raise ValueError("Please provide either project code or institution name")

    # open and read sql for deployment
    with open("sql/script-eurocam-deployment.sql", "r") as f:
        template_dep_sql = f.read()

    # open and read sql for observation data
    with open("sql/script-eurocam-observation.sql", "r") as f:
        template_obs_sql = f.read()

    # open and read sql for media data
    with open("sql/script-eurocam-media.sql", "r") as f:
        template_media_sql = f.read()

    # read metadata from postgis
    meta_df = pd.read_sql(meta_sql, con)
    out_dict = meta_df.to_dict(orient="records")

    # for each project
    for proj in out_dict:
        contribs = []
        principal_investigator = False
        proj_id = proj["id"]
        print(f"Processing project {proj_id} - {proj['title']}")
        for i in range(int(len(out_dict[0]["contact_people"]) / 2)):
            data = {
                "title": proj["contact_people"][i],
                "email": proj["contact_people"][i + 1],
                "organization": proj["institution_name"],
            }
            if proj["contact_people"][i] == proj["project_admininistrator"]:
                data["role"] = "principalInvestigator"
                principal_investigator = True
            else:
                data["role"] = "contributor"
            contribs.append(data)
        if not principal_investigator:
            data = {
                "title": proj["project_admininistrator"],
                "organization": proj["institution_name"],
                "role": "principalInvestigator",
            }
            contribs.append(data)
        contribs.append(
            {
                "title": "Luca Delucchi",
                "organization": "Fondazione Edmund Mach",
                "role": "publisher",
            }
        )
        json = {
            "profile": "https://raw.githubusercontent.com/tdwg/camtrap-dp/1.0.2/camtrap-dp-profile.json",
            "name": proj["title"].replace('"', "").replace(" ", "_").lower(),
            "description": proj["description"] or "",
            "version": version,
            "keywords": [
                "camera traps",
                "wildlife",
                "biodiversity",
                "ecology",
                "eurocam",
                "euromammals",
            ],
            "contributors": contribs,
            "sources": [
                {
                    "title": "EuroCAM",
                    "path": "https://euromammals.org/eurocam/",
                }
            ],
            "licenses": [
                {
                    "name": "Proprietary",
                    "scope": "data",
                },
                {"path": "https://euromammals.org/terms-of-use/", "scope": "media"},
            ],
            "bibliographicCitation": "Please cite EuroCam: https://euromammals.org/eurocam/",
            "project": {
                "id": proj_id,
                "title": proj["title"],
                "description": proj["description"] or "",
                # "captureMethod": [proj["captureMethod"]],
                "captureMethod": ["activityDetection"],
                "samplingDesign": proj["samplingDesign"],
                "individualAnimals": proj["individualAnimals"] or False,
                "path": "https://euromammals.org/",
            },
            "relatedIdentifiers": [],
            "references": [],
        }

        # read deployment data
        dep_sql = template_dep_sql + f" WHERE dep.project_code = '{proj_id}'"
        dep_df = pd.read_sql(dep_sql, con)
        if dep_df.empty:
            print(f"No deployment data for project {proj_id}")
            continue

        json["temporal"] = {
            "start": dep_df["deploymentStart"].min(),
            "end": dep_df["deploymentEnd"].max(),
        }
        gdf = gpd.GeoDataFrame(
            dep_df,
            geometry=gpd.points_from_xy(dep_df.longitude, dep_df.latitude),
            crs="EPSG:4326",
        )
        json["spatial"] = shapely.to_geojson(gdf.union_all().envelope)

        # read observation data
        dep_codes = tuple(dep_df["deploymentID"].unique().tolist())
        if "where".lower() in template_obs_sql.lower():
            obs_sql = template_obs_sql + f" AND deployment_code in {dep_codes}"
        else:
            obs_sql = template_obs_sql + f" WHERE deployment_code in {dep_codes}"
        obs_df = pd.read_sql(obs_sql, con)
        if obs_df.empty:
            print(f"No observation data for project {proj_id}")
            continue
        taxos = []

        for tax in obs_df["scientificName"].unique():
            if tax:
                taxos.append({"scientificName": tax})
        json["taxonomic"] = taxos
        # read media data
        media_sql = template_media_sql + f" WHERE deployment_code in {dep_codes}"
        media_df = pd.read_sql(media_sql, con)
        if media_df.empty:
            print(f"No media data for project {proj_id}")
            continue
        # create camtrap package
        dpack = package.CamTrapPackage(
            json, dep_df, media_df, obs_df, schema_version=version
        )
        # create package structure
        valid = dpack.validate_package()
        if not valid:
            print(f"Package is not valid for project {proj_id}")
            continue
        # write package to zip file
        dpack.save_zip(pass_validation=False)


if __name__ == "__main__":
    main()
