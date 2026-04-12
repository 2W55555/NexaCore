import os
from datetime import datetime
from typing import List, Optional
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from sqlalchemy.orm import Session
from app.models import Script, ScriptExport, User
from app.config import settings


class ExportService:
    @staticmethod
    def _ensure_export_dir():
        export_dir = settings.EXPORT_DIR
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
        return export_dir

    @staticmethod
    def _parse_script_content(content: str) -> dict:
        result = {
            "video_topic": "",
            "target_audience": "",
            "hook": "",
            "mid1": "",
            "mid2": "",
            "mid3": "",
            "ending": "",
            "full_content": content
        }
        lines = content.split('\n')
        current_section = None
        for line in lines:
            stripped = line.strip()
            if '视频主题' in stripped and '**' in stripped:
                result["video_topic"] = stripped.replace('**', '').replace('视频主题：', '').strip()
                continue
            if '目标受众' in stripped and '**' in stripped:
                result["target_audience"] = stripped.replace('**', '').replace('目标受众', '').strip()
                continue
            if '开头' in stripped.lower() or '(0-' in stripped:
                current_section = "hook"
                continue
            if '(3-10s)' in stripped or '(3-' in stripped:
                current_section = "mid1"
                continue
            if '(10-16s)' in stripped or '(10-' in stripped:
                current_section = "mid2"
                continue
            if '(16-20s)' in stripped or '(16-' in stripped:
                current_section = "mid3"
                continue
            if '结尾' in stripped.lower() or '(21-' in stripped or '(20-' in stripped:
                current_section = "ending"
                continue
            if current_section and stripped and not stripped.startswith('|') and not stripped.startswith(':---'):
                result[current_section] += stripped + "\n"
        return result

    @staticmethod
    def export_single_script(script: Script, db: Session) -> dict:
        ExportService._ensure_export_dir()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"脚本_{script.id}_{timestamp}.xlsx"
        filepath = os.path.join(settings.EXPORT_DIR, filename)
        wb = Workbook()
        ws = wb.active
        ws.title = "口播脚本"
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font_white = Font(bold=True, size=12, color="FFFFFF")
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        meta_data = [
            ("脚本ID", f"SCR-{script.id:06d}"),
            ("生成日期", script.created_at.strftime("%Y-%m-%d %H:%M") if script.created_at else ""),
            ("车型", script.model.model_name if script.model else ""),
            ("风格类型", script.style_type),
            ("主题", script.topic or ""),
            ("AI模型", f"{script.ai_provider}/{script.ai_model}" if script.ai_model else ""),
        ]
        for idx, (label, value) in enumerate(meta_data, 1):
            ws.cell(row=idx, column=1, value=label).font = header_font
            ws.cell(row=idx, column=2, value=value)
            ws.cell(row=idx, column=1).border = thin_border
            ws.cell(row=idx, column=2).border = thin_border
        parsed = ExportService._parse_script_content(script.content)
        row_start = len(meta_data) + 3
        headers = ["字段", "内容"]
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=row_start, column=col_idx, value=h)
            cell.font = header_font_white
            cell.fill = header_fill
            cell.border = thin_border
            cell.alignment = Alignment(horizontal='center')
        detail_rows = [
            ("视频主题", parsed.get("video_topic", "")),
            ("目标受众", parsed.get("target_audience", "")),
            ("开头钩子(0-3s)", parsed.get("hook", "").strip()),
            ("中段内容1", parsed.get("mid1", "").strip()),
            ("中段内容2", parsed.get("mid2", "").strip()),
            ("中段内容3", parsed.get("mid3", "").strip()),
            ("结尾留资话术", parsed.get("ending", "").strip()),
            ("完整Markdown原文", parsed.get("full_content", "")),
        ]
        for r_idx, (field, value) in enumerate(detail_rows, row_start + 1):
            ws.cell(row=r_idx, column=1, value=field).font = Font(bold=True)
            ws.cell(row=r_idx, column=2, value=value).alignment = Alignment(wrap_text=True, vertical='top')
            ws.cell(row=r_idx, column=1).border = thin_border
            ws.cell(row=r_idx, column=2).border = thin_border
        ws.column_dimensions['A'].width = 22
        ws.column_dimensions['B'].width = 80
        wb.save(filepath)
        file_size = os.path.getsize(filepath)
        return {"filename": filename, "filepath": filepath, "file_size": file_size}

    @staticmethod
    def export_batch_scripts(scripts: List[Script], user_id: int, db: Session) -> dict:
        ExportService._ensure_export_dir()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"批量脚本_{timestamp}.xlsx"
        filepath = os.path.join(settings.EXPORT_DIR, filename)
        wb = Workbook()
        ws = wb.active
        ws.title = "脚本列表"
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font_white = Font(bold=True, color="FFFFFF")
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        headers = ["序号", "脚本ID", "生成日期", "车型", "风格", "主题", "视频主题",
                   "开头钩子", "中段核心内容", "结尾留资", "完整内容"]
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=h)
            cell.font = header_font_white
            cell.fill = header_fill
            cell.border = thin_border
            cell.alignment = Alignment(horizontal='center')
        for s_idx, script in enumerate(scripts, 1):
            parsed = ExportService._parse_script_content(script.content)
            row_data = [
                s_idx,
                f"SCR-{script.id:06d}",
                script.created_at.strftime("%Y-%m-%d %H:%M") if script.created_at else "",
                script.model.model_name if script.model else "",
                script.style_type,
                script.topic or "",
                parsed.get("video_topic", ""),
                parsed.get("hook", "").strip()[:200],
                (parsed.get("mid1", "") + parsed.get("mid2", "") + parsed.get("mid3", "")).strip()[:300],
                parsed.get("ending", "").strip()[:200],
                script.content
            ]
            for c_idx, val in enumerate(row_data, 1):
                cell = ws.cell(row=s_idx + 1, column=c_idx, value=val)
                cell.border = thin_border
                if c_idx >= 7:
                    cell.alignment = Alignment(wrap_text=True)
        ws.column_dimensions['A'].width = 6
        ws.column_dimensions['B'].width = 14
        ws.column_dimensions['C'].width = 16
        ws.column_dimensions['D'].width = 25
        ws.column_dimensions['E'].width = 14
        ws.column_dimensions['F'].width = 20
        ws.column_dimensions['G'].width = 25
        ws.column_dimensions['H'].width = 30
        ws.column_dimensions['I'].width = 40
        ws.column_dimensions['J'].width = 25
        ws.column_dimensions['K'].width = 60
        wb.save(filepath)
        file_size = os.path.getsize(filepath)
        export_records = []
        for script in scripts:
            record = ScriptExport(
                script_id=script.id,
                user_id=user_id,
                file_name=filename,
                file_path=filepath,
                file_size=file_size
            )
            db.add(record)
            export_records.append(record)
            script.export_count = (script.export_count or 0) + 1
        db.commit()
        return {
            "filename": filename,
            "filepath": filepath,
            "file_size": file_size,
            "count": len(scripts),
            "records": [r.id for r in export_records]
        }


export_service = ExportService()
