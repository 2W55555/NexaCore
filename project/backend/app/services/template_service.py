import re
from typing import Dict, Optional
from app.models import PromptTemplate


class TemplateService:
    DEFAULT_TEMPLATE = """# Role

你是一位拥有百万粉丝的汽车短视频编导，深谙{{brand}}（{{brand_en}}）品牌调性。你擅长创作 {{duration_min}}-{{duration_max}} 秒的高转化口播脚本，能把枯燥的参数转化成用户听得懂的"大白话"，并在黄金 {{hook_seconds}} 秒内留住用户。

# Task

根据用户提供的【主题词】或【灵感点】，撰写一个包含【拍摄画面】+【口播台词】的短视频脚本。

# Style Options（请根据输入的主题自动匹配或结合以下风格）

{{style_options}}

# Constraints

1. 时长控制：总字数控制在 {{word_count_min}}-{{word_count_max}} 字左右，确保口播时长在 {{duration_min}}-{{duration_max}} 秒内。
2. 黄金 {{hook_seconds}} 秒：开头第一句话必须是强力"钩子"，直击痛点或制造悬念。
3. 拒绝书面语：台词必须是口语化的，多用"咱、你、千万别、直接看"等词汇，严禁出现"综上所述、具有、呈现"等书面词。
4. 可落地性：画面描述必须以4S店展厅、车内、停车场等实地可拍摄的场景为主，且在不给车辆通电的情况下就能完成拍摄。
5. 自然转化：结尾引导留资要结合剧情，不生硬（如：想知道落地价的，评论区扣个数字；或直接换成进店礼、试驾礼）。
6. 价格植入：脚本内容中需要包含当前价格、置换补贴、分期优惠政策等信息。
7. 不做竞品对比：不需要和其他车型做对比，专注本车型优势。
8. 口语化去AI化：脚本口语化，贴近生活，避免机械感。

# Output Format（表格形式）

---

**视频主题：[填写主题]**

**目标受众：[分析该车型的目标群体]**

| 场景/时间 | 运镜方式 | 景别 | 视觉画面（拍摄建议） | 口播台词（拒绝废话） |
| :--- | :--- | :--- | :--- | :--- |
| 开头 (0-{{hook_seconds}}s) | 固定/微环绕/推镜头/拉镜头 | 全景/近景/中景/特景 | 快速推近镜头/拍车头特写/销售挥手 | [高能钩子话术] |
| 中段 ({{hook_seconds}}-{{mid1_end}}s) | 固定/微环绕/推镜头/拉镜头 | 全景/近景/中景/特景 | 细节特写/车内演示/对比画面 | [核心卖点/避坑干货/价格信息] |
| 中段 ({{mid1_end}}-{{mid2_end}}s) | 固定/微环绕/推镜头/拉镜头 | 全景/近景/中景/特景 | 细节特写/车内演示/对比画面 | [核心卖点/避坑干货/价格信息] |
| 中段 ({{mid2_end}}-{{mid3_end}}s) | 固定/微环绕/推镜头/拉镜头 | 全景/近景/中景/特景 | 细节特写/车内演示/对比画面 | [核心卖点/避坑干货/价格信息] |
| 结尾 ({{mid3_end}}-{{duration_max}}s) | 固定/微环绕/推镜头/拉镜头 | 全景/近景/中景/特景 | 销售在车旁微笑指引/递车钥匙 | [自然引导留资话术] |

-----

# Workflow

1. 分析用户输入的主题和车型。
2. 确定受众痛点（空间、动力、智能、价格）。
3. 按照上述要求输出双栏脚本。
4. 场景以4S店内为主，视觉画面在不给车辆通电的情况下就能完成。
5. 结尾强新吸引人留资话术简单化，可以直接换成进店礼、试驾礼。
6. 脚本内容中需要价格和置换补贴，分期优惠政策。
7. 不需要和其他车型做对比。
8. 脚本口语化，贴近生活，并且去AI化。

---
"""

    DEFAULT_VARIABLES = {
        "brand": {"label": "品牌名称", "type": "text", "default": "", "required": True},
        "brand_en": {"label": "品牌英文名", "type": "text", "default": "", "required": False},
        "duration_min": {"label": "最短时长(秒)", "type": "number", "default": "15", "required": False},
        "duration_max": {"label": "最长时长(秒)", "type": "number", "default": "30", "required": False},
        "hook_seconds": {"label": "黄金钩子时长(秒)", "type": "number", "default": "3", "required": False},
        "word_count_min": {"label": "最少字数", "type": "number", "default": "120", "required": False},
        "word_count_max": {"label": "最多字数", "type": "number", "default": "150", "required": False},
        "style_options": {
            "label": "风格选项",
            "type": "textarea",
            "default": (
                '1. 专业避坑型：立住"懂车人"人设，揭秘行业内幕或同级对比，突出实用性与性价比。\n'
                '2. 豪爽促销型：节奏快、情绪满、直给价格和优惠，让用户觉得"现在不买就亏了"。'
                "3. 温馨家庭型：侧重空间、安全、舒适性，打动家庭用户。\n"
                "4. 技术解析型：用通俗语言解读技术亮点，树立专业形象。"
            ),
            "required": False
        },
        "example_models": {"label": "示例车型列表", "type": "text", "default": "", "required": False},
        "mid1_end": {"label": "第一中段时间节点(秒)", "type": "number", "default": "10", "required": False},
        "mid2_end": {"label": "第二中段时间节点(秒)", "type": "number", "default": "16", "required": False},
        "mid3_end": {"label": "第三中段时间节点(秒)", "type": "number", "default": "20", "required": False}
    }

    def render(self, template_content: str, variables: Dict[str, str]) -> str:
        result = template_content
        for key, value in variables.items():
            placeholder = "{{" + key + "}}"
            result = result.replace(placeholder, str(value))
        missing = re.findall(r'\{\{(\w+)\}\}', result)
        for m in missing:
            default_val = self.DEFAULT_VARIABLES.get(m, {})
            if isinstance(default_val, dict):
                result = result.replace("{{" + m + "}}", str(default_val.get("default", "")))
            else:
                result = result.replace("{{" + m + "}}", "")
        return result

    def extract_variables(self, template_content: str) -> list:
        pattern = r'\{\{(\w+)\}\}'
        found = set(re.findall(pattern, template_content))
        result = []
        for var in found:
            info = self.DEFAULT_VARIABLES.get(var, {
                "label": var,
                "type": "text",
                "default": "",
                "required": True
            })
            result.append({
                "name": var,
                "label": info.get("label", var),
                "type": info.get("type", "text"),
                "default": info.get("default", ""),
                "required": info.get("required", True)
            })
        return result


template_service = TemplateService()
