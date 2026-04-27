# -*- coding: utf-8 -*-
import arcpy, os
import sys
# import io
# sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import numpy as np
import pandas as pd

from arcgis.gis import GIS
from arcgis.features import FeatureLayer
from arcgis.features import FeatureSet
from arcgis.geometry import Geometry
from arcgis.geometry import Polygon
from arcgis.geometry.filters import intersects
from arcgis.geometry.filters import touches

# "37":"aa1407cbbd5a4f31a44819646526e5a5",
# "38":"520a7f52387a42229a21f90a6aeb8d9a",
# "39":"93b87ab8600342418d0442817de3767d"

# environment settings
environment = {
    "production" : { 
        "portal" : "https://geo.rer.sa/portal", 
        "items" : {            
            "37":"aedbde94a9c54b688aa55e1ff7f0451d",
            "38":"ff86c96935c248c3978e9d728278e54c",
            "39":"5821225ecd3a40c282f8f999b797e0b6"        
        }
    }
}

# declare globals
output = arcpy.env.scratchGDB
node_fc = os.path.join(output, "fNodesP")
edge_fc = os.path.join(output, "fEdgesP")

# configuring setting
arcpy.env.overwriteOutput = True

def Replace(data, layer, expression):
    # This function for replaceing data through delete and add process

    fs = arcpy.FeatureSet()
    fs.load(data)
    sd = FeatureSet.from_json(fs.JSON)
    try:
        layer.delete_features(where = expression)
    except Exception as e:
        arcpy.AddError(e)
        # arcpy.AddError("???: ???? ????? ?? ??? ???????? ??????? ?????? ???????? ??? ????")
        arcpy.AddError("\u062e\u0637\u0623: \u064a\u0648\u062c\u062f \u0645\u0634\u0643\u0644\u0629 \u0641\u0649 \u062d\u0630\u0641 \u0627\u0644\u0628\u064a\u0627\u0646\u0627\u062a \u0627\u0644\u0642\u062f\u064a\u0645\u0629 \u0627\u0644\u0631\u062c\u0627\u0621 \u0627\u0644\u0645\u062d\u0627\u0648\u0644\u0629 \u0645\u0631\u0629 \u0623\u062e\u0631\u0649")
        sys.exit(0)
    try:
        result = layer.edit_features(adds = sd)
    except Exception as e:
        arcpy.AddError(e)
        arcpy.AddError("Please Try Again2")
        # arcpy.AddError("???: ???? ????? ?? ??? ???????? ??????? ?????? ???????? ??? ????")
        arcpy.AddError("\u062e\u0637\u0623: \u064a\u0648\u062c\u062f \u0645\u0634\u0643\u0644\u0629 \u0641\u0649 \u062d\u0630\u0641 \u0627\u0644\u0628\u064a\u0627\u0646\u0627\u062a \u0627\u0644\u0642\u062f\u064a\u0645\u0629 \u0627\u0644\u0631\u062c\u0627\u0621 \u0627\u0644\u0645\u062d\u0627\u0648\u0644\u0629 \u0645\u0631\u0629 \u0623\u062e\u0631\u0649")
        sys.exit(0)

def GetNeighborRoads(target, layer):
    # This function for getting touches PCPs

    results = []
    for parcel in target.features:
        response = layer.query(out_fields = "DRAWINGNO", geometry_filter = intersects(parcel.geometry), distance = 100, units = 'esriSRUnit_Meter', return_all_records = True)
        for feature in response:
            results.append(feature)
    
    # convert result to layer
    try:
        config_dict = {"objectIdFieldName":"objectid","geometryType":"esriGeometryPolyline","spatialReference":{"wkid":zones[zone],"latestWkid":zones[zone]},"fields":[{"name":"objectid","type":"esriFieldTypeOID"},{"name":"DRAWINGNO","type":"esriFieldTypeString"}],"features":results}
        sd = arcpy.FeatureSet(config_dict)
        return sd
    except Exception:
        fs = FeatureSet(results)
        outNeighbore = os.path.join(output, "bufRoads")
        sedf = pd.DataFrame.spatial.from_df(fs.df, geometry_column='SHAPE')
        sedf.spatial.to_featureclass(location=outNeighbore,overwrite=True,has_z=False,has_m=False,sanitize_columns=True)
        return "bufRoads"

def GetNeighborParcels(target, layer):
    # This function for getting touches PCPs

    results = []
    for parcel in target.features:
        response = SpatialQuery(parcel.geometry, layer, 'touches')
        for feature in response:
            results.append(feature)
    
    # convert result to layer
    try:
        config_dict = {"objectIdFieldName":"objectid","geometryType":"esriGeometryPolygon","spatialReference":{"wkid":zones[zone],"latestWkid":zones[zone]},"fields":[{"name":"objectid","type":"esriFieldTypeOID"},{"name":"LP_ID","type":"esriFieldTypeString"}],"features":results}
        sd = arcpy.FeatureSet(config_dict)
    except Exception:
        fs = FeatureSet(results)
        outNeighbore = os.path.join(output, "outNeighbore")
        sedf = pd.DataFrame.spatial.from_df(fs.df, geometry_column='SHAPE')
        sedf.spatial.to_featureclass(location=outNeighbore,overwrite=True,has_z=False,has_m=False,sanitize_columns=True)
        Neighbore = "Neighbore"
        sd = arcpy.management.MakeFeatureLayer(outNeighbore, Neighbore)
    
    return sd
    
def SpatialQuery(geometry, layer, spatial):
    # This function for spatial query intersect

    response = None
    if spatial == 'touches':
        spatial_operation = touches(geometry)
    else:
        spatial_operation = intersects(geometry)
    try:
        response = layer.query(out_fields = "LP_ID", geometry_filter = spatial_operation, return_all_records = True)
    except Exception:
        # arcpy.AddError("Failed Spatial Query Please Try Again")
        # arcpy.AddError("???: ??? ????????? ??????? ?????? ???????? ??? ????")
        arcpy.AddError("\u062e\u0637\u0623: \u0641\u0634\u0644 \u0627\u0644\u0627\u0633\u062a\u0639\u0644\u0627\u0645 \u0627\u0644\u0645\u0643\u0627\u0646\u064a \u0627\u0644\u0631\u062c\u0627\u0621 \u0627\u0644\u0645\u062d\u0627\u0648\u0644\u0629 \u0645\u0631\u0629 \u0623\u062e\u0631\u0649")
        sys.exit(0)
    return response

def CreateNodesFC():
    # This function to crerate nodes feature class

    # prepare fields
    fields = [['LP_ID', 'TEXT'], ['Angle', 'DOUBLE'], ['Easting', 'DOUBLE'], ['Northing', 'DOUBLE'], ['PN_ID', 'TEXT'], ['POINT_NUMBER', 'TEXT'], ['UTM_ZONE', 'TEXT'], ['REA_ID', 'TEXT']]
    
    # create and prepare feature class
    arcpy.management.CreateFeatureclass(output, "fNodesP", "POINT", has_z = 'ENABLED', spatial_reference = sp)

    # add fields
    arcpy.management.AddFields(node_fc, fields)
    
def CreateNodes(layer):
    try:
        # This function to generate points from parcels    
        UTM_name = sp.name
        CreateNodesFC()
        fields = ['SHAPE@', 'LP_ID', 'Angle', 'Easting', 'Northing', 'UTM_ZONE', 'PN_ID', 'POINT_NUMBER', 'REA_ID']
        nodes = []
        for feature in layer.features:
            geometry = Geometry(feature.geometry).as_arcpy
            parcelCode = feature.attributes['LP_ID']
            AreaCode = feature.attributes['REA_ID']
            feat_geo = geometry.getPart()
            feat_geo = np.asarray([[i.X, i.Y] for j in feat_geo for i in j])
            if len(feat_geo) < 2:
                return None
            elif len(feat_geo) == 2:
                ba = feat_geo[1] - feat_geo[0]
                return np.arctan2(*ba[::-1])
            else:
                if np.allclose(feat_geo[0], feat_geo[-1]):
                    feat_geo = feat_geo[:-1]
                    r = (-1,) + tuple(range(len(feat_geo))) + (0,)
                else:
                    r = tuple(range(len(feat_geo)))
                with arcpy.da.InsertCursor(node_fc, fields) as cursor:
                    pointCounter = 1
                    increment = 200
                    for i in range(len(r)-2):
                        p0, p1, p2 = feat_geo[r[i]], feat_geo[r[i+1]], feat_geo[r[i+2]]
                        ba = p1 - p0
                        bc = p1 - p2
                        cr = np.cross(ba, bc)
                        dt = np.dot(ba, bc)
                        ang = np.arctan2(np.linalg.norm(cr), dt)
                        angle = np.degrees(ang)
                        inAngle = angle                
                        if (angle <= 175):                    
                            pt = arcpy.Point(p1[0], p1[1], 0)                    
                            pt_geometry = arcpy.PointGeometry(pt, spatial_reference = sp)
                            nodes.append(pt_geometry)
                            pNumber = parcelCode + str(increment)
                            cursor.insertRow((pt_geometry, parcelCode, inAngle, p1[0], p1[1], UTM_name, pNumber, str(pointCounter), AreaCode))
                            pointCounter += 1
                            increment += 1
                del cursor
    except Exception as e:
        # arcpy.AddError("???: ???? ????? ?? ????? ??????")
        arcpy.AddError("\u062e\u0637\u0623: \u064a\u0648\u062c\u062f \u0645\u0634\u0643\u0644\u0629 \u0641\u0649 \u0627\u0646\u0634\u0627\u0621 \u0627\u0644\u0646\u0642\u0627\u0637")
        sys.exit(0)

    return nodes

def CreateDimensions(layer):
    # This function to generate edges from parcels

    # load parcels into featureset for processing
    polFFet = os.path.join(output, "polFromFeath")
    edges = os.path.join(output, "pureEdges")
    split = os.path.join(output, "pureSplit")
    fs = arcpy.FeatureSet(layer.to_json)
    fs.save(polFFet)

    # convert parcels to lines and split it by nodes
    arcpy.management.PolygonToLine(polFFet, edges, "IGNORE_NEIGHBORS")
    splitted = arcpy.management.SplitLineAtPoint(edges, nodes, split, '0.001 meters')

    # prepare fields
    fields = [['ScriptCode', 'LONG'], ['DIMENSION_ID', 'TEXT'], ['LIMIT_LENGTH', 'DOUBLE'], ['LIMIT_DIRECTION', 'LONG'], ['ADJ_FEATURE_ID', 'TEXT'], ['ADJ_FEATURE_TYPE', 'LONG'], ['stCodes', 'LONG']]

    # add fields
    arcpy.management.AddFields(splitted, fields)

    # fill unique ids
    arcpy.management.CalculateField(splitted, "ScriptCode", "!OBJECTID!")

    
    # calculate uniques for dimension id
    # arcpy.management.CalculateField(splitted, "DIMENSION_ID",
    # expression="unique_id(!LP_ID!)",
    # expression_type="PYTHON3",
    # code_block="""from collections import defaultdict
    # valueUsage = defaultdict(int)
    # def unique_id(inputfield):
    # valueUsage[inputfield] += 1
    # new_value = "{0}1{1:02d}".format(inputfield, valueUsage[inputfield])
    # return new_value""")

    arcpy.management.CalculateField(
    splitted,
    "DIMENSION_ID",
    expression="unique_id(!LP_ID!)",
    expression_type="PYTHON3",
    code_block="""from collections import defaultdict
valueUsage = defaultdict(int)

def unique_id(inputfield):
    valueUsage[inputfield] += 1
    new_value = "{0}1{1:02d}".format(inputfield, valueUsage[inputfield])
    return new_value
"""
)
    # sys.exit(0)
    # calculate length field
    arcpy.management.CalculateGeometryAttributes(splitted, geometry_property = "LIMIT_LENGTH LENGTH", length_unit = "METERS", area_unit = "", coordinate_system = sp, coordinate_format = "SAME_AS_INPUT")

    # calculate direction field
    arcpy.management.CalculateField(splitted, "LIMIT_DIRECTION",
                expression="calcDirection(!shape.firstPoint.X!, !shape.firstPoint.Y!, !shape.lastPoint.X!, !shape.lastPoint.Y!)",
                expression_type="PYTHON3",
                code_block="""def calcDirection(x1, y1, x2, y2):
                angle = math.degrees(math.atan2(( y2 - y1 ),( x2 - x1 )))
                if angle < 0:
                    angle += 360.0
                if angle >= 45 and angle < 135:
                    return 3
                elif angle >= 135 and angle < 225:
                    return 4
                elif angle >= 225 and angle < 315:
                    return 2
                else:
                    return 1 """)

    fs = GetNeighborParcels(parcels, pLyr)
    
    # run pairwise intersect
    pairwise = os.path.join(output, "pairwise")
    
    #arcpy.analysis.PairwiseIntersect([splitted, fs], pairwise, "ALL", None, "INPUT")
    arcpy.analysis.SpatialJoin(splitted, fs, pairwise, "JOIN_ONE_TO_MANY", "KEEP_COMMON", match_option = "SHARE_A_LINE_SEGMENT_WITH")

    analysis = "analysis"
    expression = "LP_ID = LP_ID_1"
    analysisLyr = arcpy.management.MakeFeatureLayer(pairwise, analysis)
    tgt = arcpy.management.SelectLayerByAttribute(analysisLyr, "NEW_SELECTION", expression)
    arcpy.management.DeleteFeatures(tgt)

    # join and calculate
    join = arcpy.management.AddJoin(splitted, "ScriptCode", analysisLyr, "ScriptCode")
    arcpy.management.CalculateField(join, "ADJ_FEATURE_ID", "!Pairwise.LP_ID_1!")
    arcpy.management.CalculateField(join, "ADJ_FEATURE_TYPE", "1")
    arcpy.management.RemoveJoin(join)

    # calculate neighbor street
    try:
        dim_lyr = "target_dimension"
        # desc = arcpy.Describe(Roads)
        # st_name = desc.name        
        
        dimCentroid = os.path.join(output, "dimension_centeroid")        
        dLyr = arcpy.management.MakeFeatureLayer(splitted, dim_lyr, "ADJ_FEATURE_ID is Null")
        dCnt = arcpy.management.FeatureToPoint(dLyr, dimCentroid, "CENTROID")
        analysis = arcpy.analysis.Near(dCnt, Roads, search_radius = "20 Meters", field_names = "NEAR_FID NEAR_FID;NEAR_DIST NEAR_DIST")
        join = arcpy.management.AddJoin(dLyr, "ScriptCode", analysis, "ScriptCode")
        arcpy.management.CalculateField(join, 'stCodes', "!dimension_centeroid.NEAR_FID!", 'PYTHON3')
        arcpy.management.RemoveJoin(join)
        join = arcpy.management.AddJoin(dLyr, "stCodes", Roads, "OBJECTID")
        # arcpy.management.CalculateField(join, "ADJ_FEATURE_ID", "!" + st_name + ".DRAWINGNO!", 'PYTHON3')
        arcpy.management.CalculateField(join, "ADJ_FEATURE_ID", "!DRAWINGNO!", 'PYTHON3')
        arcpy.management.CalculateField(join, "ADJ_FEATURE_TYPE", "2")
        arcpy.management.RemoveJoin(join)
    except  Exception as e:
        # arcpy.AddError(e)
        # arcpy.AddError("???: ?????? ?????? ??? ???? ???????")
        arcpy.AddError("\u062e\u0637\u0623: \u0644\u0627\u064a\u0645\u0643\u0646 \u0627\u0644\u0648\u0635\u0648\u0644 \u0627\u0644\u0649 \u0637\u0628\u0642\u0629 \u0627\u0644\u0634\u0648\u0627\u0631\u0639")
        sys.exit(0)
    
    # solve z value
    arcpy.management.CreateFeatureclass(output, "fEdgesP", template = split, has_z = 'ENABLED', spatial_reference = sp)
    arcpy.management.Append(split, edge_fc, 'NO_TEST')

if __name__ == "__main__":

    # set environment
    settings = environment['production']

    # get query    
    parcel_layer_name  = arcpy.GetParameterAsText(0)
    Parcel_desc = arcpy.Describe(parcel_layer_name)

    alias_name = Parcel_desc.aliasName     
    zone_lookup = {  "SDE.Land_Parcels_39": "39", "Land_Parcels_38": "38", "SDE.Land_Parcels_37": "37"}
    zone = zone_lookup.get(alias_name)
        
    zones = {"36" : 9356, "37" : 9357, "38" : 9358, "39" : 9359, "40" : 9360}
    value = zones.get(zone)
    if value is None:
        # arcpy.AddError("???: ?????? ?????? ?? ???? ??????? ???????")
        arcpy.AddError("خطأ: الرجاء التأكد من طبقة الاراضي المدخلة")
        arcpy.AddError("\u062e\u0637\u0623: \u0627\u0644\u0631\u062c\u0627\u0621 \u0627\u0644\u062a\u0623\u0643\u062f \u0645\u0646 \u0637\u0628\u0642\u0629 \u0627\u0644\u0627\u0631\u0627\u0636\u064a \u0627\u0644\u0645\u062f\u062e\u0644\u0629")
        sys.exit(0)

     # street layer    
    Roads = arcpy.GetParameterAsText(1)  
    street_desc = arcpy.Describe(Roads)        
    
    if street_desc.aliasName != 'MOMRA.tnRoadCenterLineL' and street_desc.aliasName != '\u062e\u0637\u0648\u0637 \u0645\u0646\u062a\u0635\u0641 \u0627\u0644\u0637\u0631\u0642':
        # arcpy.AddError("???: ?????? ?????? ?? ???? ??????? ???????")
        arcpy.AddError("خطأ: الرجاء التأكد من طبقة الشوارع المدخلة")
        arcpy.AddError("\u062e\u0637\u0623: \u0627\u0644\u0631\u062c\u0627\u0621 \u0627\u0644\u062a\u0623\u0643\u062f \u0645\u0646 \u0637\u0628\u0642\u0629 \u0627\u0644\u0634\u0648\u0627\u0631\u0639 \u0627\u0644\u0645\u062f\u062e\u0644\u0629")
        sys.exit(0)

    count = 0
    limit = 25
    lp_ids = []
    # Read LP_ID from selected feature
    with arcpy.da.SearchCursor(parcel_layer_name, ["LP_ID"]) as cursor:
        for row in cursor:
            count += 1
            if count > limit:
                # arcpy.AddError("???? ?????? ?????? ??????? 25 ???.")
                arcpy.AddError("الحد الاقصي المتاح للاراضي 25 أرض.")
                arcpy.AddError("\u0627\u0644\u062d\u062f \u0627\u0644\u0627\u0642\u0635\u064a \u0627\u0644\u0645\u062a\u0627\u062d \u0644\u0644\u0627\u0631\u0627\u0636\u064a 25 \u0623\u0631\u0636.")
                sys.exit(0)
            lp_ids.append(row[0].replace("'", "''"))
            
            
    # Validate selection
    if not lp_ids:
        # arcpy.AddError("?? ???? ????? ?????")
        arcpy.AddError("لا يوجد أراضي محددة")
        arcpy.AddError("\u0644\u0627 \u064a\u0648\u062c\u062f \u0623\u0631\u0627\u0636\u064a \u0645\u062d\u062f\u062f\u0629")
        sys.exit(0)
        

    # Build SQL (TEXT ? must use quotes)   
    values = ",".join([f"'{v}'" for v in lp_ids])
    Query = f"LP_ID IN ({values})"  
    arcpy.AddMessage(f"Where clause: {Query}")
    
    try:
        sp = arcpy.SpatialReference(zones[zone])    
        # make sure that user signed in
        portal_desc = arcpy.GetPortalDescription()
        portalUser = portal_desc["user"]["username"]
        if portalUser == "":        
            # arcpy.AddError("???? ?? ?????? ??? ????????")
            arcpy.AddError("لابد من الدخول على البورتال")
            arcpy.AddError("\u0644\u0627\u0628\u062f \u0645\u0646 \u0627\u0644\u062f\u062e\u0648\u0644 \u0639\u0644\u0649 \u0627\u0644\u0628\u0648\u0631\u062a\u0627\u0644")
            sys.exit(0)
        # access portal
        # tokenPro = arcpy.GetSigninToken()      
        # portal = GIS(url = settings['portal'],  token = tokenPro['token'] , verify_cert = False)
        
        username="GPGeographicLayerBackEndEndUser"
        password="GP#Geographic#Layer#Back#End#End#User#2026"
        portal = GIS(settings['portal'], username, password, verify_cert=False)
        # access item        
        items = settings['items']    
        # arcpy.AddMessage(items[zone])
        item = portal.content.get(items[zone])  
        # sys.exit(0)  
        if item.layers is None:
            # arcpy.AddError("???: ???? ????? ?? ?????? ?????? ?????? ????? ???????? ?????? ?????? ?? ??????? ??? ???? ????? ??????? ??????? ??  geosystem") 
            arcpy.AddError("خطأ: يوجد مشكلة فى الخدمة الخاصة بأنشاء الحود والاطوال الرجاء التاكد من البروتل وفى حالة تكرار المشكلة التواصل مع  geosystem") 
            arcpy.AddError("\u062e\u0637\u0623: \u064a\u0648\u062c\u062f \u0645\u0634\u0643\u0644\u0629 \u0641\u0649 \u0627\u0644\u062e\u062f\u0645\u0629 \u0627\u0644\u062e\u0627\u0635\u0629 \u0628\u0623\u0646\u0634\u0627\u0621 \u0627\u0644\u062d\u0648\u062f \u0648\u0627\u0644\u0627\u0637\u0648\u0627\u0644 \u0627\u0644\u0631\u062c\u0627\u0621 \u0627\u0644\u062a\u0627\u0643\u062f \u0645\u0646 \u0627\u0644\u0628\u0631\u0648\u062a\u0644 \u0648\u0641\u0649 \u062d\u0627\u0644\u0629 \u062a\u0643\u0631\u0627\u0631 \u0627\u0644\u0645\u0634\u0643\u0644\u0629 \u0627\u0644\u062a\u0648\u0627\u0635\u0644 \u0645\u0639  geosystem") 
            sys.exit(0)

        # get target layers nodes, dimensions and parcel
        for layer in item.layers:
            if (layer.properties.name.lower() == "parcel_nodes_" + zone):
                nLyr = FeatureLayer(layer.url)
            if (layer.properties.name.lower() == "dimensions_" + zone):
                eLyr = FeatureLayer(layer.url)
            if (layer.properties.name.lower() == "land_parcels_" + zone):
                pLyr = FeatureLayer(layer.url)
        
    
        # get target parcels    
        parcels = pLyr.query(where = Query, out_fields = "LP_ID,REA_ID", return_all_records = True)
    except Exception as e:
        # arcpy.AddError("???: ???? ????? ?? ??????? ???????? ?????? ?????? ?????? ????????")
        arcpy.AddError("خطأ: يوجد مشكلة فى الاتصال بالخدمات الخاصه بتحديث الحدود والاطوال")
        arcpy.AddError("\u062e\u0637\u0623: \u064a\u0648\u062c\u062f \u0645\u0634\u0643\u0644\u0629 \u0641\u0649 \u0627\u0644\u0627\u062a\u0635\u0627\u0644 \u0628\u0627\u0644\u062e\u062f\u0645\u0627\u062a \u0627\u0644\u062e\u0627\u0635\u0647 \u0628\u062a\u062d\u062f\u064a\u062b \u0627\u0644\u062d\u062f\u0648\u062f \u0648\u0627\u0644\u0627\u0637\u0648\u0627\u0644")
        sys.exit(0)
    
    if len(parcels) > 0:

        # create nodes
        nodes = CreateNodes(parcels)
        # arcpy.AddMessage("?? ???????? ?? ????? ??????...")
        # arcpy.AddMessage("? SUCCESS: {}".format("?? ???????? ?? ????? ??????"))
        arcpy.AddMessage("✔ SUCCESS: {}".format("تم الانتهاء من انشاء النقاط"))
        arcpy.AddMessage("? SUCCESS: {}".format("\u062a\u0645 \u0627\u0644\u0627\u0646\u062a\u0647\u0627\u0621 \u0645\u0646 \u0627\u0646\u0634\u0627\u0621 \u0627\u0644\u0646\u0642\u0627\u0637"))

        # create edges
        CreateDimensions(parcels)
        # arcpy.AddMessage("?? ???????? ?? ????? ??????...")
        # arcpy.AddMessage("? SUCCESS: {}".format("?? ???????? ?? ????? ??????"))
        arcpy.AddMessage("? SUCCESS: {}".format("\u062a\u0645 \u0627\u0644\u0627\u0646\u062a\u0647\u0627\u0621 \u0645\u0646 \u0627\u0646\u0634\u0627\u0621 \u0627\u0644\u062d\u062f\u0648\u062f"))
        arcpy.AddMessage("✔ SUCCESS: {}".format("تم الانتهاء من انشاء الحدود"))

        # update nodes
        Replace(node_fc, nLyr, Query)
        arcpy.AddMessage("✔ SUCCESS: {}".format('تم حفظ النقاط'))

        # update edges
        Replace(edge_fc, eLyr, Query)
        arcpy.AddMessage("✔ SUCCESS: {}".format('تم حفظ الحدود'))
        
    else:
        arcpy.AddError("Parcel Not Found. Make Sure Of Selected Zone ...")