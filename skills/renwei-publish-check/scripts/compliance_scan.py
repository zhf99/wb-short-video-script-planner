# -*- coding: utf-8 -*-
# 本地合规文案扫描器：零依赖。仅作发布前自查提示。
import json, re, sys

# 六平台默认口径（不含 B 站）
DEFAULT_PLATFORMS = ["抖音", "小红书", "视频号", "微博", "头条", "快手"]

# 风险规则：类别 -> (匹配词, 原因, 安全替换提示)
# 覆盖《广告法》绝对化用语、虚假夸大、稀缺/抢购、功效、收益、诱导、导流、标题党。
RULES = [
    # 1) 绝对化用语与极限词
    ("绝对化用语", "最高级/极限词",
     ["最好", "最佳", "最强", "最牛", "最便宜", "最低价", "最专业", "最安全", "最优", "最先进", "最强悍", "最顶级",
      "顶级", "顶尖", "极致", "极品", "极致体验", "国家级", "世界级", "世界第一", "全球第一", "全网第一", "全国第一",
      "行业第一", "第一品牌", "销量冠军", "冠军品牌", "唯一", "独一无二", "首选", "绝对", "绝对有效", "100%", "百分百",
      "永久", "万能", "彻底", "零风险", "国际领先", "领先全球", "国际一流", "行业领先", "遥遥领先", "史无前例", "史无前例的",
      "全球首发", "独家首发", "无与伦比", "完美", "完美无缺", "百分百正品"],
     "《广告法》禁止绝对化用语与无法证实的比较级",
     "改为可验证的相对表述，如「我们更推荐」「体验下来比较顺手」，并保留依据"),
    # 2) 虚假夸大 / 数据造假
    ("虚假夸大", "无法证实的表述",
     ["全网最低", "全网最低价", "史上最强", "销量第一", "全网销量第一", "领先全球", "独家首发", "狂卖", "断货王",
      "十万人都在用", "百万人选择", "国家级工艺", "非遗传承", "假一赔十", "包赚"],
     "无法提供证据的排名、销量、独家表述存在虚假宣传风险",
     "改为「我们卖得比较好的一款」或补充可核验出处"),
    # 3) 稀缺 / 抢购 / 限时（电商违规话术高发区）
    ("稀缺抢购", "限时/限量/催单",
     ["限时特价", "限时抢购", "限时优惠", "仅限今日", "仅此一天", "最后一天", "错过再等一年", "错过就没", "机不可失",
      "时不再来", "仅剩", "库存有限", "数量有限", "先到先得", "手慢无", "立即抢购", "马上抢购", "赶紧抢", "抢购",
      "秒杀", "清仓", "清仓大甩卖", "亏本", "亏本处理", "大甩卖", "秒完即止", "售完即止", "最后3天", "倒计时"],
     "限时限量、催单抢购是平台重点治理的诱导消费话术，若无真实依据易被判虚假促销",
     "删掉倒计时/库存话术，如实写清价格与活动时间；没有真实限时就不要制造紧迫感"),
    # 4) 功效承诺（医疗/健康）
    ("功效承诺", "医疗/健康功效",
     ["治愈", "根治", "包治", "药到病除", "保证疗效", "三天见效", "一周见效", "一周蜕变", "瘦十斤", "降压", "抗癌",
      "消炎", "治疗", "无效退款", "彻底治愈", "零副作用"],
     "非资质主体不得承诺医疗功效；普通食品/保健品不得宣称治疗作用",
     "改为「个人体验」并加「效果因人而异」，有资质才表述功效并展示批准文号"),
    # 5) 投资回报
    ("投资回报", "收益承诺",
     ["稳赚", "保本", "翻倍", "躺赚", "零风险高回报", "保证赚", "保证收益", "承诺回报", "稳赚不赔", "包赚不赔", "稳赚不赔的"],
     "金融类内容禁止承诺收益、夸大回报",
     "删除收益承诺，改为「风险自担，历史业绩不代表未来」"),
    # 6) 诱导互动
    ("诱导互动", "诱导分享/关注",
     ["不转不是", "转发抽奖", "点赞过万", "不关注看不到", "集赞", "转发到三个群", "转发到朋友圈", "不转发", "速看", "不看后悔"],
     "平台普遍限制诱导分享、诱导关注、抽奖式诱导",
     "改为正常的内容引导，如「觉得有用可以收藏」"),
    # 7) 导流违规
    ("导流违规", "站外引流",
     ["加微信", "私聊我", "扫码加", "微信号", "站外购买", "点击链接购买", "站外下单", "加v", "加V", "私信我", "去某宝", "淘宝搜索"],
     "多平台限制在内容中直接引导站外交易或私域",
     "使用平台内合规组件或省略联系方式"),
    # 8) 标题党
    ("标题党", "悬念/惊悚标题",
     ["震惊", "不看后悔", "竟然", "惊呆", "紧急通知", "刚刚出大事", "吓死", "太可怕了", "出事了", "速看"],
     "头条、微博等对标题党与不实信息敏感",
     "改为平实陈述，标题与正文一致"),
]

# 平台差异提醒（通用、非绝对；平台规则会更新，需以官方为准）
PLATFORM_NOTES = {
    "抖音": ["口播与字幕同样进入机器审核，两者都要干净", "注意硬广导流与绝对化用语", "音乐与画面版权需确认"],
    "小红书": ["笔记/种草文案对功效承诺与违禁词敏感", "医疗、美妆、食品类需资质与备案", "避免诱导私信导流"],
    "视频号": ["微信生态对诱导分享、诱导关注更严格", "涉及公益、医疗、金融需额外资质", "转发到朋友圈的引导语需谨慎"],
    "微博": ["标题党与不实信息风险高", "话题标签不要蹭敏感热点", "转评赞引导需自然"],
    "头条": ["标题与正文需一致，严打标题党", "低质搬运与夸大表述会限流", "时政社会类需谨慎"],
    "快手": ["直播带货话术对功效与价格表述敏感", "注意夸大宣传与虚假承诺", "诱导关注、诱导下单需规范"],
}

# 误伤白名单：这些词出现在特定上下文时不按风险词处理
# word -> 一组正则，命中任一正则即视为正常表达
WHITELIST_CONTEXT = {
    "最好": [r"(已经是|已是|算是|算得上|莫过于)最好(的)?(结果|办法|安排|打算|结局|选择了)", r"最好不过", r"做好了|做到最好就"],
    "最后": [r"最后(一步|一次|一天|一遍|一刻)"],
    "第一时间": [r"第一时间"],
    "第一": [r"第[一二三四五六七八九十百]+(步|次|天|名|轮|遍|章|期|季|批)"],
    "唯一": [r"唯一(的)?(一次|一回|机会)"],
    "致命": [r"致命(一击|错误)"],
}


def normalize(text):
    # 去掉时间轴与序号行，只留说的话
    lines = []
    for ln in (text or "").splitlines():
        s = ln.strip()
        if re.match(r"^\d+$", s):
            continue
        if re.match(r"^\d{1,2}:\d{2}(:\d{2})?[,.]", s) or "-->" in s:
            continue
        if re.match(r"^\[?\d{1,2}:\d{2}", s):
            continue
        if s:
            lines.append(s)
    return "\n".join(lines)


def _is_whitelisted(word, ctx):
    patterns = WHITELIST_CONTEXT.get(word, [])
    return any(re.search(p, ctx) for p in patterns)


def scan(text):
    t = normalize(text)
    hits = []
    for category, sub, words, why, fix in RULES:
        for word in words:
            if not word:
                continue
            start = 0
            while True:
                i = t.find(word, start)
                if i < 0:
                    break
                ctx = t[max(0, i - 6): i + len(word) + 6]
                if not _is_whitelisted(word, ctx):
                    hits.append({
                        "word": word, "pos": i, "category": category, "sub": sub,
                        "context": ctx, "why": why, "suggest": fix,
                    })
                start = i + len(word)
    hits.sort(key=lambda x: x["pos"])
    return t, hits


def level_of(n):
    if n == 0:
        return "低风险"
    if n <= 2:
        return "中风险"
    return "高风险"


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError as e:
        json.dump({"ok": False, "msg": "输入不是合法 JSON: " + str(e)}, sys.stdout, ensure_ascii=False)
        return
    text = data.get("text", "") or ""
    platforms = data.get("platforms") or DEFAULT_PLATFORMS
    platforms = [p for p in platforms if p in PLATFORM_NOTES] or DEFAULT_PLATFORMS
    video = data.get("video_path", "") or ""
    clean_text, hits = scan(text)
    has_ai_mark = bool(re.search(r"AI生成|人工智能生成|AI 生成|AIGC", clean_text, re.I))

    per_platform = []
    for p in platforms:
        per_platform.append({
            "platform": p,
            "risk": level_of(len(hits)),
            "hit_count": len(hits),
            "notes": PLATFORM_NOTES[p],
        })

    result = {
        "ok": True,
        "clean_text": clean_text,
        "video_path": video,
        "video_note": "视频仅本地读取，不上传服务器；画面内容需人工复核",
        "hit_count": len(hits),
        "overall": level_of(len(hits)),
        "per_platform": per_platform,
        "hits": hits,
        "ai_mark": {"detected_in_text": has_ai_mark,
                    "note": "如内容由 AI 生成，请按规定保留生成标识，发布时照常声明；本工具不删改标识"},
        "disclaimer": "本结果仅为发布前自查提示，不代表平台审核结论，不保证通过或不被限流。",
    }
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
