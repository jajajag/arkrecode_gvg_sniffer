from utils.analyzer import analyze_gvg, analyze_gvg_defence
from utils.login_helper import send


def query_guild_summary(aid, session_id, gid):
    data = send({
        'data': {
            'GuildID': gid,
            'AID': aid,
            'SessionID': session_id,
        },
        'route': 'GuildHandler.QueryPartialGuildDataForGuildWar',
    })
    return analyze_gvg(data, aid, session_id, save_csv=False)


def collect_gvg_data(aid, session_id, cuid):
    try:
        rank_data = send({
            'data': {'AID': aid, 'SessionID': session_id},
            'route': 'GuildWarHandler.QueryNowGuildWarRank',
        })
    except Exception:
        print('查询失败：未加入佣兵团！')
        return

    guilds = rank_data['GuildWarCampaignInfoList']
    count = input('请输入要查询的前排团战防守（最多前20）：').strip()
    count = min(int(count), 20) if count.isdigit() else 20
    for index, guild in enumerate(guilds[:count], 1):
        print(f'正在查询第{index}名佣兵团的防守数据...')
        gid = guild['GuildSubInfo']['_id']['$oid']
        rows = query_guild_summary(aid, session_id, gid)
        analyze_gvg_defence(aid, session_id, cuid, rows)
    print('防守数据查询完成！')
