-- 4S店智能口播脚本生成系统 - 初始化数据

-- ============================================
-- 默认管理员账号（首次登录请及时修改密码）
-- 用户名: admin    密码: admin123
-- ============================================
INSERT INTO users (username, password_hash, role, status, created_at) VALUES
('admin', '$2b$12$LQv3c1yqBWHVHxkd0LHAkCOYz6TtxMQJqhN8/X4fFdvOcGZJj3p0a', 'admin', 1, NOW());

-- 插入示例品牌
INSERT INTO brands (name, name_en, logo_url, sort_order, status) VALUES
('广汽传祺', 'GAC Trumpchi', '', 1, 1),
('比亚迪', 'BYD', '', 2, 1),
('吉利汽车', 'Geely', '', 3, 1);

-- 插入示例车型
INSERT INTO car_models (brand_id, series_name, model_name, price_min, price_max, category, status) VALUES
(1, 'M8', '2024款传祺M8大师版 390T 至尊版', 17.99, 26.99, 'MPV', 1),
(1, 'GS8', '2024款传祺GS8 领航系列 2.0TGDI', 18.68, 24.68, 'SUV', 1),
(1, '影豹', '2024款影豹 270T DCT J16版', 11.80, 14.80, 'SEDAN', 1),
(1, 'E9', '2024款传祺E9 MAX', 32.98, 38.98, 'PHEV', 1),
(2, '秦PLUS', '2024款秦PLUS DM-i 荣耀版', 7.98, 14.58, 'PHEV', 1),
(2, '汉', '2024款汉 EV 荣耀版', 17.98, 29.98, 'EV', 1);

-- 插入示例卖点 - M8
INSERT INTO car_selling_points (model_id, category, title, content, sort_order, status) VALUES
(1, '动力', '2.0T+8AT黄金动力组合', '搭载2.0T高功率涡轮增压发动机，最大功率185kW，最大扭矩400N·m，匹配爱信8AT变速箱，百公里加速8.4秒，动力输出平顺有力。', 1, 1),
(1, '空间', '超大乘坐空间，MPV标杆', '车长5215mm，轴距3070mm，第二排配备独立航空座椅，带加热/通风/按摩功能，第三排也能轻松坐下成年人，后备箱容积最大可达1600L。', 2, 1),
(1, '智能', 'ADiGO智能座舱系统', '搭载14.6英寸中控大屏，内置高通8155芯片，支持语音交互、在线导航、车载娱乐，支持手机APP远程控制空调、车门、车窗等功能。', 3, 1),
(1, '安全', '全方位安全防护', '配备博世ESP 9.3车身稳定系统、360°全景影像、ACC自适应巡航、AEB自动紧急制动、LDW车道偏离预警等主动安全配置。', 4, 1),
(1, '舒适', 'NVH静音表现优异', '全车采用双层隔音玻璃+大量隔音材料，怠速噪音仅37dB，高速行驶时车内对话清晰无阻，媲美豪华轿车水准。', 5, 1);

-- 插入示例优惠
INSERT INTO promotions (model_id, promo_type, title, content, discount_amount, is_active, created_at) VALUES
(1, 'PRICE_OFF', '限时现金优惠', '购车即享30000元现金优惠，仅限本月前100名下单客户', 30000.00, 1, NOW()),
(1, 'SUBSIDY', '置换补贴至高20000元', '旧车置换购买传祺M8，最高可享受20000元置换补贴（不限品牌）', 20000.00, 1, NOW()),
(1, 'INSTALLMENT', '0息分期方案', '首付低至20%，最长可分60期0利息，月供仅需2800元起', NULL, 1, NOW()),
(1, 'GIFT', '进店试驾礼', '到店试驾即送精美礼品一份，订车再送价值5000元精品礼包（含脚垫、贴膜、行车记录仪等）', NULL, 1, NOW());

-- 插入默认提示词模板
INSERT INTO prompt_templates (user_id, name, description, template_content, variables, is_system, is_default, use_count, status, created_at)
VALUES (
    0,
    '通用口播脚本模板',
    '适用于所有品牌的通用短视频口播脚本生成模板',
    '# Role\n\n你是一位拥有百万粉丝的汽车短视频编导，深谙{{brand}}（{{brand_en}}）品牌调性。你擅长创作 {{duration_min}}-{{duration_max}} 秒的高转化口播脚本。\n\n# Task\n\n根据用户提供的【主题词】或【灵感点】，撰写一个包含【拍摄画面】+【口播台词】的短视频脚本。\n\n# Constraints\n\n1. 时长控制：总字数控制在 {{word_count_min}}-{{word_count_max}} 字左右。\n2. 黄金 {{hook_seconds}} 秒：开头第一句话必须是强力"钩子"。\n3. 拒绝书面语：台词必须口语化。\n4. 场景以4S店内为主。\n5. 结尾引导留资话术简单化，可直接换成进店礼、试驾礼。',
    '[{"name":"brand","label":"品牌名称","type":"text","default":"","required":true},{"name":"brand_en","label":"品牌英文名","type":"text","default":"","required":false},{"name":"duration_min","label":"最短时长(秒)","type":"number","default":"15","required":false},{"name":"duration_max","label":"最长时长(秒)","type":"number","default":"30","required":false},{"name":"hook_seconds","label":"钩子时长(秒)","type":"number","default":"3","required":false},{"name":"word_count_min","label":"最少字数","type":"number","default":"120","required":false},{"name":"word_count_max","label":"最多字数","type":"number","default":"150","required":false}]',
    1, 1, 0, 1, NOW()
);
