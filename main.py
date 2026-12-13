import json
import threading
from utils.analyzer import analyze_gvg
from utils.printer import print_report, print_rta_rooms
from scripts.gvg_data import enemy_ids, query_cards

flag = True

query_list = [
    "GuildWarHandler.QueryFullGuildWarData", # 团战数据
    "PVPHandler.QueryPVPData", # JJC数据
    "PVPHandler.QueryRevengeEnemyData", # 复仇数据
    "AccountHandler.QueryPlayerCardData", # 好友JJC和辅助团员数据
    "RoomHandler.QueryRoomListByScene", # 实时竞技房间列表
]

def process(flow):
    global flag
    if not flow.response:
        return
    if "RouterHandler.ashx" not in flow.request.url:
        return

    try:
        req = json.loads(flow.request.content.decode("utf-8"))
    except Exception:
        return
    if req.get("route") not in query_list:
        return

    try:
        data = json.loads(flow.response.content.decode("utf-8"))
    except Exception:
        return

    # 进佣兵团则进行团战总结，否则打印PVP数据
    if req.get("route") == "GuildWarHandler.QueryFullGuildWarData":
        if not flag: return # 只打印一次
        threading.Thread(target=analyze_gvg, 
                         args=(data, req['data']['AID'], 
                               req['data']['SessionID'],),
                         daemon=True).start()
        flag = False
    elif req["route"] in ("PVPHandler.QueryPVPData", "PVPHandler.QueryRevengeEnemyData"):
        params = req.get("data") or {}
        if params.get("AID") and params.get("SessionID") and isinstance(data, dict):
            cuids = enemy_ids(data, params.get("EnemyCUID"))
            threading.Thread(target=query_cards,
                             args=(params["AID"], params["SessionID"], cuids),
                             daemon=True).start()
    elif req.get("route") == "RoomHandler.QueryRoomListByScene":
        threading.Thread(target=print_rta_rooms, args=(data,), daemon=True).start()
    else:
        threading.Thread(target=print_report, args=(data,), daemon=True).start()

def response(flow):
    process(flow)
