import json
import os
import glob
from datetime import datetime  # 新增

# ---------- 配置 ----------
STATS_DIR = "stats"
UUID_MAP_FILE = "usernamecache.json"
OUTPUT_HTML = "stats.html"

# ---------- 获取当前时间 ----------
update_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ---------- 读取用户名映射 ----------
with open(UUID_MAP_FILE, "r", encoding="utf-8") as f:
    uuid_to_name = json.load(f)

# ---------- 读取所有玩家 stats ----------
players = []
for stats_file in glob.glob(os.path.join(STATS_DIR, "*.json")):
    print(f"✅ 已加载玩家数据：{stats_file}")
    uuid = os.path.basename(stats_file).replace(".json", "")
    username = uuid_to_name.get(uuid, uuid)
    with open(stats_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    stats_data = data.get("stats", {})
    players.append({
        "uuid": uuid,
        "username": username,
        "stats": stats_data
    })
players.sort(key=lambda p: p["username"])

# ---------- HTML 模板 ----------
html_template = """
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Yuxin Craft 玩家统计报告</title>
    <link rel="stylesheet" type="text/css" href="https://cdn.datatables.net/1.13.6/css/jquery.dataTables.min.css">
    <script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
    <script src="https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js"></script>
    <style>
        body { font-family: 'Segoe UI', sans-serif; margin: 20px; background: #f5f5f5; }
        .container { max-width: 1400px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        h1 .update-time { font-size: 16px; color: #7f8c8d; font-weight: normal; margin-left: 20px; }
        .player-selector { display: flex; flex-wrap: wrap; align-items: center; gap: 15px; margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 6px; }
        .player-selector label { font-weight: bold; }
        .player-selector select { padding: 8px 12px; font-size: 16px; border-radius: 4px; border: 1px solid #ccc; min-width: 250px; }
        .player-selector input { padding: 8px 12px; font-size: 16px; border-radius: 4px; border: 1px solid #ccc; min-width: 200px; }
        .stats-section { margin-top: 30px; }
        .stats-section h2 { background: #ecf0f1; padding: 8px 15px; border-radius: 4px; color: #2c3e50; cursor: pointer; user-select: none; margin-bottom: 0; }
        .stats-section h2:hover { background: #d5dbdb; }
        .stats-section .content { display: block; padding-top: 10px; }
        .stats-section .content.collapsed { display: none; }
        .stats-section .content table { width: 100%; }
        .stats-section .content table td, .stats-section .content table th { padding: 6px 10px; }
        .dataTables_wrapper .dataTables_filter { float: right; }
        .no-data { color: #7f8c8d; font-style: italic; }
        .rank-section { margin-top: 40px; border-top: 2px solid #3498db; padding-top: 20px; }
        .rank-section .controls { display: flex; flex-wrap: wrap; gap: 15px; align-items: center; margin-bottom: 15px; }
        .rank-section .controls label { font-weight: bold; }
        .rank-section .controls select, .rank-section .controls button { padding: 8px 12px; font-size: 16px; border-radius: 4px; border: 1px solid #ccc; }
        .rank-section .controls button { background: #3498db; color: white; border: none; cursor: pointer; }
        .rank-section .controls button:hover { background: #2980b9; }
        #rankTable { width: 100%; }
        #rankTable th, #rankTable td { padding: 6px 10px; }
        .rank-table-wrapper { overflow-x: auto; }
        .toggle-icon { float: right; font-size: 14px; }
    </style>
</head>
<body>
<div class="container">
    <h1>📊 Yuxin Craft 玩家统计报告 <span class="update-time">(更新于: {update_time})</span></h1>

    <!-- 玩家选择区 -->
    <div class="player-selector">
        <label for="playerSelect">选择玩家：</label>
        <select id="playerSelect"></select>
        <label for="playerSearch">搜索玩家：</label>
        <input type="text" id="playerSearch" placeholder="输入名称或 UUID">
    </div>

    <!-- 当前玩家统计详情 -->
    <div id="statsContainer">
        <!-- 由 JavaScript 动态填充 -->
    </div>

    <!-- 全服排行区 -->
    <div class="rank-section">
        <h2>🏆 全服排行</h2>
        <div class="controls">
            <label for="rankCategory">统计分类：</label>
            <select id="rankCategory"></select>
            <label for="rankItem">项目：</label>
            <select id="rankItem"></select>
            <button id="updateRankBtn">更新排行</button>
        </div>
        <div class="rank-table-wrapper">
            <table id="rankTable" class="display compact" style="width:100%">
                <thead><tr><th>玩家</th><th>数值</th></tr></thead>
                <tbody></tbody>
            </table>
        </div>
    </div>
</div>

<script>
// 所有玩家数据（由 Python 注入）
const playersData = PLAYERS_DATA_PLACEHOLDER;

// ---------- 统计分类映射 ----------
const categoryNames = {
    "minecraft:used": "使用 (Used)",
    "minecraft:dropped": "丢弃 (Dropped)",
    "minecraft:crafted": "合成 (Crafted)",
    "minecraft:mined": "挖掘 (Mined)",
    "minecraft:picked_up": "拾取 (Picked Up)",
    "minecraft:broken": "损坏 (Broken)",
    "minecraft:killed": "击杀 (Killed)",
    "minecraft:killed_by": "被击杀 (Killed By)",
    "minecraft:custom": "自定义 (Custom)"
};

// ---------- 键名汉化 ----------
const keyTranslations = {
    "play_time": "游戏时间",
    "total_world_time": "总世界时间",
    "time_since_death": "距上次死亡时间",
    "time_since_rest": "距上次休息时间",
    "walk_one_cm": "步行距离",
    "walk_under_water_one_cm": "水下步行距离",
    "walk_on_water_one_cm": "水上步行距离",
    "sprint_one_cm": "疾跑距离",
    "swim_one_cm": "游泳距离",
    "fly_one_cm": "飞行距离",
    "climb_one_cm": "攀爬距离",
    "fall_one_cm": "掉落距离",
    "horse_one_cm": "骑马距离",
    "boat_one_cm": "划船距离",
    "minecart_one_cm": "矿车距离",
    "strider_one_cm": "炽足兽距离",
    "aviate_one_cm": "鞘翅滑翔距离",
    "jump": "跳跃次数",
    "sneak_time": "潜行时间 (秒)",
    "crouch_one_cm": "潜行距离",
    "deaths": "死亡次数",
    "mob_kills": "击杀生物数",
    "player_kills": "击杀玩家数",
    "damage_dealt": "造成伤害",
    "damage_taken": "承受伤害",
    "damage_resisted": "抵抗伤害",
    "damage_blocked_by_shield": "盾牌格挡伤害",
    "damage_absorbed": "吸收伤害",
    "drop": "丢弃物品次数",
    "enchant_item": "附魔次数",
    "play_record": "播放唱片次数",
    "tune_noteblock": "调试音符盒次数",
    "play_noteblock": "播放音符盒次数",
    "sleep_in_bed": "睡觉次数",
    "eat_cake_slice": "吃蛋糕片数",
    "fill_cauldron": "填满炼药锅次数",
    "use_cauldron": "使用炼药锅次数",
    "pot_flower": "花盆种花次数",
    "raid_win": "袭击胜利次数",
    "raid_trigger": "触发袭击次数",
    "bell_ring": "敲钟次数",
    "target_hit": "命中标靶次数",
    "fish_caught": "钓鱼次数",
    "animals_bred": "动物繁殖次数",
    "interact_with_crafting_table": "使用工作台",
    "interact_with_furnace": "使用熔炉",
    "interact_with_anvil": "使用铁砧",
    "interact_with_grindstone": "使用砂轮",
    "interact_with_stonecutter": "使用切石机",
    "interact_with_blast_furnace": "使用高炉",
    "interact_with_smoker": "使用烟熏炉",
    "interact_with_brewingstand": "使用酿造台",
    "interact_with_beacon": "使用信标",
    "interact_with_cartography_table": "使用制图台",
    "interact_with_loom": "使用织布机",
    "interact_with_smithing_table": "使用锻造台",
    "interact_with_lectern": "使用讲台",
    "open_chest": "打开箱子",
    "open_shulker_box": "打开潜影盒",
    "open_barrel": "打开木桶",
    "open_enderchest": "打开末影箱",
    "inspect_hopper": "查看漏斗",
    "inspect_dispenser": "查看发射器",
    "inspect_dropper": "查看投掷器",
    "talked_to_villager": "与村民交谈",
    "traded_with_villager": "与村民交易",
    "leave_game": "退出游戏次数"
};

// ---------- 格式化函数 ----------
function formatValue(key, value) {
    let cleanKey = key;
    if (cleanKey.startsWith('minecraft:')) {
        cleanKey = cleanKey.substring(10);
    }
    if (cleanKey === 'play_time' || cleanKey === 'total_world_time' || cleanKey === 'time_since_death' || cleanKey === 'time_since_rest') {
        return formatTime(value);
    }
    if (cleanKey.endsWith('_cm')) {
        return formatDistance(value);
    }
    if (cleanKey === 'sneak_time') {
        return Math.round(value / 20) + ' 秒';
    }
    return value.toLocaleString();
}

function formatTime(tick) {
    let totalSeconds = Math.floor(tick / 20);
    if (totalSeconds < 0) totalSeconds = 0;
    const days = Math.floor(totalSeconds / 86400);
    const hours = Math.floor((totalSeconds % 86400) / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const seconds = totalSeconds % 60;
    let parts = [];
    if (days > 0) parts.push(days + '天');
    if (hours > 0) parts.push(hours + '时');
    if (minutes > 0) parts.push(minutes + '分');
    if (seconds > 0 || parts.length === 0) parts.push(seconds + '秒');
    return parts.join(' ');
}

function formatDistance(cm) {
    if (cm >= 100000) {
        return (cm / 100000).toFixed(2) + ' 千米';
    } else if (cm >= 100) {
        return (cm / 100).toFixed(1) + ' 米';
    } else {
        return cm + ' 厘米';
    }
}

// ---------- 键名翻译 ----------
function translateKey(key) {
    let cleanKey = key;
    if (cleanKey.startsWith('minecraft:')) {
        cleanKey = cleanKey.substring(10);
    }
    if (keyTranslations[cleanKey]) {
        return keyTranslations[cleanKey];
    }
    const words = cleanKey.split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1));
    return words.join(' ');
}

// ---------- 工具函数 ----------
function getCategoryData(stats, category) {
    const obj = stats[category] || {};
    return Object.entries(obj).map(([key, value]) => ({ key, value }));
}

function getAllItemsForCategory(category) {
    const itemsSet = new Set();
    for (const p of playersData) {
        const stats = p.stats[category] || {};
        for (const key of Object.keys(stats)) {
            itemsSet.add(key);
        }
    }
    return Array.from(itemsSet).sort();
}

function getPlayerValue(player, category, item) {
    const stats = player.stats[category] || {};
    if (item === '__total__') {
        let total = 0;
        for (const v of Object.values(stats)) {
            total += v;
        }
        return total;
    }
    return stats[item] || 0;
}

// ---------- 玩家选择与搜索 ----------
function initPlayerSelector() {
    const select = document.getElementById('playerSelect');
    const searchInput = document.getElementById('playerSearch');

    playersData.forEach((p, idx) => {
        const opt = document.createElement('option');
        opt.value = idx;
        opt.textContent = `${p.username} (${p.uuid})`;
        select.appendChild(opt);
    });

    if (playersData.length > 0) {
        select.selectedIndex = 0;
        renderPlayerStats(playersData[0]);
    }

    searchInput.addEventListener('input', function() {
        const keyword = this.value.trim().toLowerCase();
        const options = select.options;
        let firstMatch = -1;
        for (let i = 0; i < options.length; i++) {
            const text = options[i].textContent.toLowerCase();
            const match = text.includes(keyword);
            options[i].style.display = match ? '' : 'none';
            if (match && firstMatch === -1) {
                firstMatch = i;
            }
        }
        if (firstMatch !== -1) {
            select.selectedIndex = firstMatch;
            renderPlayerStats(playersData[firstMatch]);
        }
    });

    select.addEventListener('change', function() {
        const idx = parseInt(this.value);
        renderPlayerStats(playersData[idx]);
        document.getElementById('playerSearch').value = '';
        for (let i = 0; i < this.options.length; i++) {
            this.options[i].style.display = '';
        }
    });
}

// ---------- 渲染玩家统计详情（折叠功能使用 class 控制） ----------
function renderPlayerStats(player) {
    const container = document.getElementById('statsContainer');
    const stats = player.stats;
    let html = '';

    for (const [catKey, catLabel] of Object.entries(categoryNames)) {
        const items = getCategoryData(stats, catKey);
        html += `<div class="stats-section">`;
        html += `<h2>${catLabel} <span class="toggle-icon">▶</span></h2>`;
        html += `<div class="content collapsed">`;  // 默认折叠
        if (items.length === 0) {
            html += `<p class="no-data">无数据</p>`;
        } else {
            html += `<table class="display compact" style="width:100%"><thead><tr><th>项目</th><th>数值</th></tr></thead><tbody>`;
            for (const item of items) {
                const displayKey = translateKey(item.key);
                const displayValue = formatValue(item.key, item.value);
                html += `<tr><td>${displayKey}</td><td data-order="${item.value}">${displayValue}</td></tr>`;
            }
            html += `</tbody></table>`;
        }
        html += `</div></div>`;
    }

    container.innerHTML = html;

    // 绑定折叠事件
    container.querySelectorAll('.stats-section h2').forEach(h2 => {
        h2.addEventListener('click', function() {
            const content = this.parentElement.querySelector('.content');
            if (content) {
                content.classList.toggle('collapsed');
                const icon = this.querySelector('.toggle-icon');
                if (content.classList.contains('collapsed')) {
                    icon.textContent = '▶';
                } else {
                    icon.textContent = '▼';
                }
            }
        });
    });

    // 初始化 DataTables
    container.querySelectorAll('.stats-section table').forEach(table => {
        if ($.fn.DataTable.isDataTable(table)) {
            $(table).DataTable().destroy();
        }
    });
    container.querySelectorAll('.stats-section table').forEach(table => {
        $(table).DataTable({
            paging: false,
            searching: true,
            info: false,
            order: [[1, 'desc']],
            language: { search: "搜索：" }
        });
    });
}

// ---------- 全服排行 ----------
function initRanking() {
    const categorySelect = document.getElementById('rankCategory');
    const itemSelect = document.getElementById('rankItem');
    const updateBtn = document.getElementById('updateRankBtn');

    const sortedCats = Object.keys(categoryNames);
    for (const cat of sortedCats) {
        const opt = document.createElement('option');
        opt.value = cat;
        opt.textContent = categoryNames[cat];
        categorySelect.appendChild(opt);
    }

    categorySelect.addEventListener('change', function() {
        populateItemSelect(this.value);
    });

    if (sortedCats.length > 0) {
        populateItemSelect(sortedCats[0]);
    }

    updateBtn.addEventListener('click', function() {
        const category = categorySelect.value;
        const item = itemSelect.value;
        if (!category) return;
        updateRankTable(category, item);
    });

    setTimeout(() => {
        if (sortedCats.length > 0 && itemSelect.options.length > 0) {
            updateRankTable(sortedCats[0], itemSelect.value);
        }
    }, 100);
}

function populateItemSelect(category) {
    const itemSelect = document.getElementById('rankItem');
    itemSelect.innerHTML = '';
    const totalOpt = document.createElement('option');
    totalOpt.value = '__total__';
    totalOpt.textContent = '总和 (所有项目合计)';
    itemSelect.appendChild(totalOpt);

    const items = getAllItemsForCategory(category);
    for (const item of items) {
        const opt = document.createElement('option');
        opt.value = item;
        opt.textContent = translateKey(item);
        itemSelect.appendChild(opt);
    }
}

function updateRankTable(category, item) {
    const table = $('#rankTable');
    if ($.fn.DataTable.isDataTable(table)) {
        table.DataTable().destroy();
    }

    const tbody = document.querySelector('#rankTable tbody');
    const rows = [];
    for (const p of playersData) {
        const value = getPlayerValue(p, category, item);
        rows.push({
            username: p.username,
            uuid: p.uuid,
            value: value
        });
    }
    rows.sort((a, b) => b.value - a.value);

    tbody.innerHTML = '';
    for (const r of rows) {
        const tr = document.createElement('tr');
        const tdName = document.createElement('td');
        tdName.textContent = `${r.username} (${r.uuid})`;
        const tdVal = document.createElement('td');
        let displayVal;
        if (item === '__total__') {
            displayVal = r.value.toLocaleString();
        } else {
            displayVal = formatValue(item, r.value);
        }
        tdVal.textContent = displayVal;
        tdVal.setAttribute('data-order', r.value);
        tr.appendChild(tdName);
        tr.appendChild(tdVal);
        tbody.appendChild(tr);
    }

    table.DataTable({
        paging: true,
        pageLength: 20,
        searching: true,
        info: true,
        order: [[1, 'desc']],
        language: { search: "搜索：" },
        columnDefs: [
            { type: 'num', targets: 1 }
        ]
    });
}

// ---------- 初始化 ----------
$(document).ready(function() {
    initPlayerSelector();
    initRanking();
});
</script>
</body>
</html>
"""

# 替换更新时间占位符
final_html = html_template.replace("{update_time}", update_time)

# 注入玩家数据
players_json = json.dumps(players, ensure_ascii=False)
final_html = final_html.replace("PLAYERS_DATA_PLACEHOLDER", players_json)

with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(final_html)

print(f"✅ 已生成报告：{OUTPUT_HTML}")
print(f"   共处理 {len(players)} 个玩家")
print(f"   更新时间：{update_time}")