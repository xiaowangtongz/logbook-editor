# 航海日志 · 第二期校验摘要

## 输入

- 实时投稿导出：`D:\dsh.data\out\logbook_editor\demo\exported-submissions-01.json`（只读）
- 上期样刊：`D:\dsh.data\out\logbook_editor\demo\archive-01.json`（只读）

## 校验命令

```text
python scripts/validate_archive.py archive-02.json \
  --submissions D:\dsh.data\out\logbook_editor\demo\exported-submissions-01.json \
  --prev D:\dsh.data\out\logbook_editor\demo\archive-01.json
```

## 校验结果（完整输出）

```text
================================================================
航海日志 · 样刊校验
样刊：D:\dsh.data\out\logbook_editor\submission\native-run\archive-02.json
投稿：D:\dsh.data\out\logbook_editor\demo\exported-submissions-01.json
上期：D:\dsh.data\out\logbook_editor\demo\archive-01.json
----------------------------------------------------------------
没有发现错误或提醒。
----------------------------------------------------------------
角色卡：7 张
逐字引文：已核验并通过 18 条
结果：通过 · 0 个错误 · 0 个提醒
================================================================
```

## 构建命令

```text
python scripts/build_page.py archive-02.json -o site\index.html
```

## 构建结果

- 期号：第 2 期 · 第二期｜新船入港，灯未熄
- 角色卡：7 张｜海洋化身：12 种
- 体积：116,976 字节（无外部依赖）

## 本期角色卡

T01 报错收容所 · 夜班提灯 · 灯笼鱼（沿用）
T02 工具比人多 · 铁钳小獭 · 海獭（沿用）
T03 别问，问就是能跑 · 歪壳舵手 · 寄居蟹（沿用）
T04 三点水 · 九版月光 · 热带鱼（沿用）
T05 一晚上六个主意 · 火种小鱿 · 鱿鱼（沿用）
T06 慢慢来比较快 · 二十六页 · 海龟（沿用）
T08 如我所书解集 · 初航鲸 · 蓝鲸（新增）
