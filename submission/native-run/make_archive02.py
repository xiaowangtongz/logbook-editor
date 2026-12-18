# -*- coding: utf-8 -*-
import json
from pathlib import Path

OUT = Path("D:/dsh.data/out/logbook_editor/submission/native-run/archive-02.json")

meta = {
    "publication": "航海日志",
    "strapline": "HACKFLOWS S1 · 48H 群像连载",
    "issue_no": 2,
    "issue_label": "第二期",
    "date": "2026-12-18",
    "day_label": "DAY 01 · OPEN",
    "theme": "新船入港，灯未熄",
    "editor_note": "上一期的灯还在亮，六张旧面孔各自把今天的船又往前推了一程；今宵多了一支新队，他们把船名直接写成『航海日志』，从第一天起就在船台上打桩。七支队伍，七种航迹，继续记在第二期里。",
    "next_teaser": "七条航迹里，哪一条会先撞见明天的灯塔？",
}

cast = []
cast.append({
    "team_id": "T01",
    "team_name": "报错收容所",
    "call_sign": "夜班提灯",
    "role_key": "lanternfish",
    "role_title": "旧纸堆打捞员",
    "motto": "脏数据不睡，我不睡。",
    "persona_tags": ["旧物医生", "手写规则狂", "慢热可靠"],
    "stats": {"stamina": 88, "speed": 52, "imagination": 70, "steadiness": 93, "showmanship": 48, "camaraderie": 77},
    "highlights": [
        {"title": "214 页旧维修单，一页页救活", "quote": "把过去三年攒下的 214 页设备维修单，一页页喂给了 OCR", "source_id": "S01", "comment": "别人眼里的废纸，是他们今晚的藏宝图。"},
        {"title": "第一台旧机床终于开口", "quote": "第一台『停工』的旧机床终于在我们的对话框里被诊断出了故障", "source_id": "S01", "comment": "对话框里第一次响起答案，哪怕还带着铁锈味。"}
    ],
    "story": {
        "chapter_title": "第二章 · 灯稳住了，还差一次眨眼",
        "text": "提灯人今夜没有把灯放下。214 页旧维修单仍在甲板上摊开，油污与手写痕迹被她擦出一道清晰的光路；那台『停工』的旧机床还在对话框的另一端，发出第一声被听懂的回音。后端位那句『先让它站起来，再学跳舞』，被她记在灯座底下，像给明天的风留了一张船票。12 秒的雾还没有散，她只是把提灯又举高了一点——等天亮，要让它快成一次眨眼。"
    },
    "badge": {"name": "稳灯勋章", "reason": "奖励在脏数据与冷夜里，把第一台机床的回音稳稳接住的人。"},
    "tomorrow": "12 秒的等待，明天能不能压成一次眨眼？",
})
cast.append({
    "team_id": "T02",
    "team_name": "工具比人多",
    "call_sign": "铁钳小獭",
    "role_key": "otter",
    "role_title": "工具匠人",
    "motto": "能自动的，绝不手动。",
    "persona_tags": ["脚本成瘾", "效率偏执", "黑框美学"],
    "stats": {"stamina": 76, "speed": 85, "imagination": 82, "steadiness": 80, "showmanship": 62, "camaraderie": 66},
    "highlights": [
        {"title": "23 个脚本，只为省下三次鼠标", "quote": "写了 23 个脚本，只为了让一个重复操作少点三次鼠标", "source_id": "S02", "comment": "大炮打蚊子？在匠人眼里，蚊子少一只也是胜利。"},
        {"title": "38 秒，47 盏绿灯", "quote": "47 条回归用例在 38 秒内全绿", "source_id": "S02", "comment": "整个工位都安静了——那是自动化最响的一声。"},
        {"title": "黑底绿字的体面", "quote": "界面只有黑底绿字，但它真的会自己跑", "source_id": "S02", "comment": "没有华丽皮肤，只有靠得住的『自己会跑』。"}
    ],
    "story": {
        "chapter_title": "第二章 · 下一把钳子已经磨到一半",
        "text": "海獭的甲板上，23 把小钳子还在，旁边多了一支刚包好的部署脚本。今天那串 47 盏绿灯的安静，还悬在工位上方，像一整排没有沉下去的浮标。有人笑他这是大炮打蚊子，他却把黑底绿字的界面又挪近一点，确认它真的会自己往前跑。夜深了，下一把钳子已经磨到一半：明天，要再砍掉一个手动步骤，让这条船少一次多余的划桨。"
    },
    "badge": {"name": "续钳勋章", "reason": "奖励把『少一次点击』当成正经事，一遍遍把自动化磨亮的人。"},
    "tomorrow": "再砍掉一个手动步骤——这把钳子，会对准谁？",
})
cast.append({
    "team_id": "T03",
    "team_name": "别问，问就是能跑",
    "call_sign": "歪壳舵手",
    "role_key": "hermit_crab",
    "role_title": "借力漂流者",
    "motto": "不造轮子，只挑最合身的壳。",
    "persona_tags": ["开源搬运工", "糙但能跑", "务实派"],
    "stats": {"stamina": 58, "speed": 78, "imagination": 74, "steadiness": 62, "showmanship": 86, "camaraderie": 71},
    "highlights": [
        {"title": "擦亮别人的轮子，装上自己的车", "quote": "我们没有造轮子，我们只是把别人造好的轮子擦干净装到了自己的车上", "source_id": "S03", "comment": "站在开源肩膀上不丢人，站得稳才是本事。"},
        {"title": "捡来的亚克力，歪得很诚实", "quote": "外壳是用实验室角落捡的亚克力板拼的——对，就是有点歪", "source_id": "S03", "comment": "工业设计尚未到账，工程求生欲已经拉满。"},
        {"title": "第三个问题，全场都笑了", "quote": "它第一次完整回答了我们的三个问题", "source_id": "S03", "comment": "答非所问也是一种回应——至少它已经住进了现场。"}
    ],
    "story": {
        "chapter_title": "第二章 · 先浮起来，再谈漂亮",
        "text": "寄居蟹今晚没有换壳，而是把那块歪歪的亚克力壳又往船身方向挪了半寸。壳里装着别人的面板、现成的接口，还有从下午三点到晚上八点那一段不算长、却足够热闹的航程。第三个问题依旧答非所问，满船的笑声却让它确信：船先浮起来了。它没有急着把壳擦得更亮，只是把『能跑』两个字压得更稳——先浮起来，再谈漂亮，明天也还是这个理。"
    },
    "badge": {"name": "续壳勋章", "reason": "奖励认准边界、借来东风，还把『能跑』稳稳守到底的人。"},
    "tomorrow": "第三个答非所问的问题，明天是彩蛋，还是新坑？",
})
cast.append({
    "team_id": "T04",
    "team_name": "三点水",
    "call_sign": "九版月光",
    "role_key": "tropical_fish",
    "role_title": "色彩造梦师",
    "motto": "再改一版月光，就一版。",
    "persona_tags": ["配色强迫症", "考据控", "温柔造梦"],
    "stats": {"stamina": 70, "speed": 66, "imagination": 91, "steadiness": 72, "showmanship": 88, "camaraderie": 83},
    "highlights": [
        {"title": "凌晨一点，潮汐页动了起来", "quote": "设计位把第一张会动的潮汐页做出来了", "source_id": "S04", "comment": "一盏台灯、九次调色，换来屏幕上的一次涨潮。"},
        {"title": "九版配色，换一片月光", "quote": "我们试了九版配色，改到后来连色号都能背下来", "source_id": "S04", "comment": "强迫症的尽头，是月光终于有了准确的名字。"},
        {"title": "18 条冷知识，条条有来路", "quote": "内容组写了 18 条小知识，逐条查过出处", "source_id": "S04", "comment": "会吐泡泡的小海龟，不吐没根据的知识。"}
    ],
    "story": {
        "chapter_title": "第二章 · 潮汐先动，歌声随后",
        "text": "热带鱼把第九版月光留在了屏幕里，小海龟的泡泡还在涨潮的页面上一颗颗浮起。18 条冷知识被逐条圈过出处，每一页都有它自己的来路。入夜，她没有再去碰那串已经背熟的色号，而是把鲸鱼的轮廓在草稿上轻轻勾了一遍。明天想给它加一段手绘声波，让歌也能被看见——潮汐先动，歌声随后，这片海想再亮一点，就再亮一点。"
    },
    "badge": {"name": "续浪勋章", "reason": "奖励在九版月光之后，仍愿意为鲸鱼的下一段歌留一盏灯的人。"},
    "tomorrow": "手绘声波就位后，鲸鱼的歌，会先被谁听见？",
})
cast.append({
    "team_id": "T05",
    "team_name": "一晚上六个主意",
    "call_sign": "火种小鱿",
    "role_key": "squid",
    "role_title": "脑洞喷射机",
    "motto": "枪毙十一个，只为留下最亮的那颗。",
    "persona_tags": ["点子批发商", "转向如风", "敢做减法"],
    "stats": {"stamina": 55, "speed": 88, "imagination": 98, "steadiness": 58, "showmanship": 90, "camaraderie": 69},
    "highlights": [
        {"title": "16 个点子，11 个当场阵亡", "quote": "提出 16 个点子，枪毙 11 个，幸存 5 个", "source_id": "S05", "comment": "脑洞批发商的日常：进货、砍价、只留尖货。"},
        {"title": "先画纸，再请 AI 写代码", "quote": "先用纸画流程，再让 AI 帮忙写代码", "source_id": "S05", "comment": "风再大，也先得有一条自己的航线。"},
        {"title": "12 分钟录音，拆成 7 条待办", "quote": "它已经能把 12 分钟的录音拆成 7 条待办", "source_id": "S05", "comment": "从一句简介到七件能打勾的事，只用了半天。"}
    ],
    "story": {
        "chapter_title": "第二章 · 四颗火种摊开，再挑最亮的",
        "text": "喷墨小鱿今夜把口袋里的四颗火种摊开，又照了一遍。上午还在想宠物情绪翻译器，午饭后就换向到待办清单，这次转向没有被夜色抹平，反而被 12 分钟录音拆出的 7 条待办轻轻接住了。它没有急着把第四颗火种也点燃，只是把纸流程压在桌面上，让 AI 和自己各拿一支桨。天亮之后，要挑最亮的那一颗，继续烧。"
    },
    "badge": {"name": "续火勋章", "reason": "奖励在十六个点子里砍到五个，仍敢挑一颗火种继续烧的人。"},
    "tomorrow": "四颗火种里最亮的那一颗，会把明天的服务器烧热吗？",
})
cast.append({
    "team_id": "T06",
    "team_name": "慢慢来比较快",
    "call_sign": "二十六页",
    "role_key": "sea_turtle",
    "role_title": "稳健记录官",
    "motto": "慢一点，但每一笔都有出处。",
    "persona_tags": ["文档洁癖", "引用猎人", "定海神针"],
    "stats": {"stamina": 74, "speed": 40, "imagination": 65, "steadiness": 97, "showmanship": 42, "camaraderie": 86},
    "highlights": [
        {"title": "最慢的那双眼，替隔壁抓了虫", "quote": "顺手发现了他们图例里标反的一处颜色", "source_id": "S06", "comment": "核对别人的引用，也能成为自己的高光。"},
        {"title": "26 页『航海手册』，一页不省", "quote": "把所有素材、版本号和出处整理成了一本 26 页的『航海手册』", "source_id": "S06", "comment": "队友说它不性感，它却知道这是明天不翻船的底舱。"},
        {"title": "为一张数据表写字段说明", "quote": "我们还在为一张数据表写字段说明", "source_id": "S06", "comment": "别人已 Demo 三轮，它仍在替每个字段验明正身。"}
    ],
    "story": {
        "chapter_title": "第二章 · 把每一块压舱石擦干净",
        "text": "海龟仍伏在底舱，26 页航海手册在灯下摊开，素材、版本号和出处各归其位。下午替隔壁船抓出的那处反色，没有被当作炫耀，只被记进手册的边角。它没有追着别人的 Demo 提速，而是把每张数据表的字段说明再核一遍，像把每一块压舱石都擦干净。明天还要补两张流程图——船可以慢一点，但每一笔都有来路，这才是它认的航法。"
    },
    "badge": {"name": "续舱勋章", "reason": "奖励不追风、不省页，把每个结论的来路写进底舱的人。"},
    "tomorrow": "两张流程图补完，最慢的船会把每句话的来路开向哪里？",
})
cast.append({
    "team_id": "T08",
    "team_name": "如我所书解集",
    "call_sign": "初航鲸",
    "role_key": "blue_whale",
    "role_title": "日志架构师",
    "motto": "先把龙骨钉稳，再谈万里风浪。",
    "persona_tags": ["新船打桩", "日志建筑师", "慢热长线"],
    "stats": {"stamina": 82, "speed": 60, "imagination": 80, "steadiness": 78, "showmanship": 45, "camaraderie": 70},
    "highlights": [
        {"title": "开航的第一桨", "quote": "今天我们参赛开始了航海日志的开发", "source_id": "S07", "comment": "航海日志今天也有了一支自己造它的队伍。"}
    ],
    "story": {
        "chapter_title": "第二章 · 新船在船台点灯",
        "text": "新一队在清晨入港，船身还停在船台上，图纸上只有一道尚未拉直的线。他们把船名直接写成『航海日志』，从参赛的第一天起就俯下身，给这艘会记故事的船钉下第一枚龙骨。海风还冷，第一行代码已经落进船底，像把灯先点在舱位里。它不急着在今晚离岸，只想先把骨架、舱位与风帆的来路，一样一样安放稳当。"
    },
    "badge": {"name": "启航勋章", "reason": "奖励第一天就入册，从船台开始为『航海日志』打桩造骨的新队。"},
    "tomorrow": "明天，这艘新船会先点亮哪一盏灯？",
})
# CARD_INSERT
interludes = []
interludes.append({
    "title": "龙骨与底舱",
    "text": "新船在船台刚刚钉下第一枚龙骨，底舱里的海龟就捧着刚装订好的航海手册靠过来。一个新船台，一份旧底舱；一个把日志从船底造起，一个替来路写明出处。两双手在灯下短暂交接，像是替这艘新船，先把『被记录』这件事稳稳按住了。",
    "featuring": ["T08", "T06"],
})
# INTERLUDE_INSERT

out = {
    "schema_version": "1.0",
    "meta": meta,
    "cast": cast,
    "interludes": interludes,
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("已写出：" + str(OUT))
