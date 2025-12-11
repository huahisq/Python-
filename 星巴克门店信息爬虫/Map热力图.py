import json
import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Map

# 读取省份城市映射数据
with open('pc.json', 'r', encoding='utf-8') as f:
    province_city_data = json.load(f)

# 构建城市到省份的映射字典
city_to_province = {}
for province, cities in province_city_data.items():
    # 将省份自身也添加到映射中（处理直辖市情况）
    city_to_province[province] = province
    for city in cities:
        city_to_province[city] = province

# 特殊处理：确保直辖市名称正确映射
special_mappings = {
    '北京': '北京市',
    '天津': '天津市',
    '上海': '上海市',
    '重庆': '重庆市'
}
city_to_province.update(special_mappings)

# 自治州和特殊城市映射
autonomous_prefecture_mapping = {
    # 云南省
    '大理市': '云南省',  # 大理白族自治州州府
    '楚雄市': '云南省',  # 楚雄彝族自治州州府
    '景洪市': '云南省',  # 西双版纳傣族自治州州府
    '文山市': '云南省',  # 文山壮族苗族自治州州府
    '蒙自市': '云南省',  # 红河哈尼族彝族自治州州府
    '香格里拉市': '云南省',  # 迪庆藏族自治州州府
    '芒市': '云南省',  # 德宏傣族景颇族自治州州府
    '泸水市': '云南省',  # 怒江傈僳族自治州州府

    # 四川省
    '西昌市': '四川省',  # 凉山彝族自治州州府
    '康定市': '四川省',  # 甘孜藏族自治州州府
    '马尔康市': '四川省',  # 阿坝藏族羌族自治州州府

    # 贵州省
    '兴义市': '贵州省',  # 黔西南布依族苗族自治州州府
    '凯里市': '贵州省',  # 黔东南苗族侗族自治州州府
    '都匀市': '贵州省',  # 黔南布依族苗族自治州州府
    '铜仁市': '贵州省',  # 铜仁市（地级市）
    '毕节市': '贵州省',  # 毕节市（地级市）

    # 湖北省
    '恩施市': '湖北省',  # 恩施土家族苗族自治州州府

    # 湖南省
    '吉首市': '湖南省',  # 湘西土家族苗族自治州州府

    # 吉林省
    '延吉市': '吉林省',  # 延边朝鲜族自治州州府

    # 内蒙古自治区
    '乌兰浩特市': '内蒙古自治区',  # 兴安盟盟府
    '锡林浩特市': '内蒙古自治区',  # 锡林郭勒盟盟府
    '巴彦浩特镇': '内蒙古自治区',  # 阿拉善盟盟府
    '海拉尔区': '内蒙古自治区',  # 呼伦贝尔市

    # 甘肃省
    '合作市': '甘肃省',  # 甘南藏族自治州州府
    '临夏市': '甘肃省',  # 临夏回族自治州州府

    # 青海省
    '德令哈市': '青海省',  # 海西蒙古族藏族自治州州府
    '玉树市': '青海省',  # 玉树藏族自治州州府

    # 新疆维吾尔自治区
    '伊宁市': '新疆维吾尔自治区',  # 伊犁哈萨克自治州州府
    '库尔勒市': '新疆维吾尔自治区',  # 巴音郭楞蒙古自治州州府
    '昌吉市': '新疆维吾尔自治区',  # 昌吉回族自治州州府
    '博乐市': '新疆维吾尔自治区',  # 博尔塔拉蒙古自治州州府
    '阿图什市': '新疆维吾尔自治区',  # 克孜勒苏柯尔克孜自治州州府
    '阿勒泰市': '新疆维吾尔自治区',  # 阿勒泰地区

    # 其他可能的特殊城市
    '甘孜市': '四川省',  # 甘孜藏族自治州（实际上州府是康定市，但以防万一）
}

city_to_province.update(autonomous_prefecture_mapping)

# 读取星巴克门店数据
df = pd.read_excel('星巴克门店-2025-11-20 12-48-48.xlsx')

# 统计各省门店数量
province_count = {}
unmapped_cities = set()

for city in df['门店所在城市']:
    # 尝试直接匹配
    if city in city_to_province:
        province = city_to_province[city]
        province_count[province] = province_count.get(province, 0) + 1
    else:
        # 尝试去除"市"后缀后再匹配
        city_clean = city.rstrip('市')
        if city_clean in city_to_province:
            province = city_to_province[city_clean]
            province_count[province] = province_count.get(province, 0) + 1
        else:
            unmapped_cities.add(city)
            print(f"警告: 城市 '{city}' 未在映射表中找到对应省份")

# 打印未映射的城市（如果有）
if unmapped_cities:
    print(f"\n未映射的城市列表: {list(unmapped_cities)}")

# 准备地图数据
province_list = []
count_list = []

# 确保所有省份都在数据中，包括门店数为0的省份
for province in province_city_data.keys():
    province_list.append(province)
    count_list.append(province_count.get(province, 0))

# 创建数据对 - 直接使用原始省份名称
data_pair = list(zip(province_list, count_list))

# 计算最大值用于视觉映射
max_count = max(count_list) if count_list else 1

# 创建地图 - 使用红色系渐变
map_chart = (
    Map(init_opts=opts.InitOpts(width='1800px', height='850px', bg_color='white'))
    .add(
        series_name="各省星巴克门店数量",
        data_pair=data_pair,
        maptype="china",
        is_map_symbol_show=False,
        label_opts=opts.LabelOpts(is_show=False)
    )
    .set_global_opts(
        title_opts=opts.TitleOpts(
            title="各省星巴克门店数量热力图",
            pos_left='center',
            title_textstyle_opts=opts.TextStyleOpts(font_size=32, color='#333')
        ),
        legend_opts=opts.LegendOpts(is_show=False),
        visualmap_opts=opts.VisualMapOpts(
            min_=0,
            max_=max_count,
            orient="horizontal",
            type_="color",
            pos_left="360",
            pos_bottom="60",
            item_width=15,
            item_height=80,
            range_color=['#FFF5F5', '#FEB2B2', '#E53E3E']  # 红色系渐变 - 从浅红到深红
        )
    )
    .set_series_opts(label_opts=opts.LabelOpts(is_show=False))
)

# 渲染地图
map_chart.render("各省星巴克门店数量热力图.html")

# 打印统计信息
total_stores = sum(count_list)
covered_provinces = len([count for count in count_list if count > 0])
print(f"\n统计完成！")
print(f"总门店数量: {total_stores}")
print(f"覆盖省份数量: {covered_provinces}/{len(province_list)}")
print(f"门店数量最多的省份: {province_list[count_list.index(max_count)]} ({max_count}家)")

# 显示所有省份排名
sorted_data = sorted(zip(province_list, count_list), key=lambda x: x[1], reverse=True)
print("\n各省星巴克门店数量排名:")
for i, (province, count) in enumerate(sorted_data, 1):
    print(f"{i:2d}. {province}: {count:4d}家")

# 保存统计数据到CSV
stats_df = pd.DataFrame({
    '省份': province_list,
    '门店数量': count_list
})
stats_df.to_csv('星巴克门店省份统计.csv', index=False, encoding='utf-8-sig')
print("\n统计数据已保存到: 星巴克门店省份统计.csv")

# 生成一个简化的数据表格用于报告
print("\n=== 星巴克门店分布概况 ===")
print(f"全国门店总数: {total_stores}")
print(f"覆盖省份: {covered_provinces}个")
print(f"门店最多省份: {province_list[count_list.index(max_count)]} ({max_count}家)")
print(f"门店最少省份: {sorted_data[-1][0]} ({sorted_data[-1][1]}家)")