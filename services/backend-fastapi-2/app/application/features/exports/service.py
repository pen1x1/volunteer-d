from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path

from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from app.application.features.admin import AdminService
from app.application.features.complaints import ComplaintService
from app.application.features.tasks import TaskService


class ExportService:
    def __init__(
        self,
        admin_service: AdminService,
        complaint_service: ComplaintService,
        task_service: TaskService,
    ) -> None:
        self._admin_service = admin_service
        self._complaint_service = complaint_service
        self._task_service = task_service
        self._font_regular, self._font_bold = self._register_pdf_fonts()

    @staticmethod
    def _complaint_status_ru(status: str) -> str:
        mapping = {
            "new": "новая",
            "in_review": "на рассмотрении",
            "approved": "одобрена",
            "rejected": "отклонена",
            "converted_to_task": "преобразована в задачу",
        }
        return mapping.get(status, status)

    @staticmethod
    def _task_status_ru(status: str) -> str:
        mapping = {
            "new": "новая",
            "accepted": "принята",
            "in_progress": "в работе",
            "done": "выполнена",
            "cancelled": "отменена",
        }
        return mapping.get(status, status)

    def _register_pdf_fonts(self) -> tuple[str, str]:
        base = Path("/usr/share/fonts/truetype/dejavu")
        regular = base / "DejaVuSans.ttf"
        bold = base / "DejaVuSans-Bold.ttf"
        if regular.exists() and bold.exists():
            pdfmetrics.registerFont(TTFont("DejaVuSans", str(regular)))
            pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(bold)))
            return "DejaVuSans", "DejaVuSans-Bold"
        return "Helvetica", "Helvetica-Bold"

    async def admin_stats_xlsx(self) -> bytes:
        stats = await self._admin_service.get_stats()
        wb = Workbook()
        ws = wb.active
        ws.title = "Статистика"
        ws.append(["Показатель", "Значение"])
        ws.append(["Пользователи (всего)", stats["users"]])
        ws.append(["Волонтеры", stats["volunteers"]])
        ws.append(["Модераторы", stats["moderators"]])
        ws.append(["Администраторы", stats["admins"]])
        ws.append(["Организации (всего)", stats["organizations"]])
        ws.append(["Организации с активной подпиской", stats["organizations_subscription_active"]])
        ws.append(["Организации с неактивной подпиской", stats["organizations_subscription_inactive"]])
        ws.append(["Организации с истекшей подпиской", stats["organizations_subscription_expired"]])
        ws.append(["Жалобы (всего)", stats["complaints"]])
        ws.append(["Жалобы: новые", stats["complaints_new"]])
        ws.append(["Жалобы: на рассмотрении", stats["complaints_in_review"]])
        ws.append(["Жалобы: одобрены", stats["complaints_approved"]])
        ws.append(["Жалобы: отклонены", stats["complaints_rejected"]])
        ws.append(["Жалобы: преобразованы в задачу", stats["complaints_converted_to_task"]])
        ws.append(["Задачи (всего)", stats["tasks"]])
        ws.append(["Задачи: новые", stats["tasks_new"]])
        ws.append(["Задачи: приняты", stats["tasks_accepted"]])
        ws.append(["Задачи: в работе", stats["tasks_in_progress"]])
        ws.append(["Задачи: выполнены", stats["tasks_done"]])
        ws.append(["Задачи: отменены", stats["tasks_cancelled"]])
        ws.append(["Дата формирования (UTC)", datetime.utcnow().isoformat()])
        return self._workbook_to_bytes(wb)

    async def admin_stats_pdf(self) -> bytes:
        stats = await self._admin_service.get_stats()
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        y = 800
        pdf.setFont(self._font_bold, 14)
        pdf.drawString(40, y, "Волонтерская платформа: административная статистика")
        y -= 30
        pdf.setFont(self._font_regular, 11)
        rows = [
            ("Пользователи (всего)", stats["users"]),
            ("Волонтеры", stats["volunteers"]),
            ("Модераторы", stats["moderators"]),
            ("Администраторы", stats["admins"]),
            ("Организации (всего)", stats["organizations"]),
            ("Подписка: активна", stats["organizations_subscription_active"]),
            ("Подписка: неактивна", stats["organizations_subscription_inactive"]),
            ("Подписка: истекла", stats["organizations_subscription_expired"]),
            ("Жалобы (всего)", stats["complaints"]),
            ("Жалобы: новые", stats["complaints_new"]),
            ("Жалобы: на рассмотрении", stats["complaints_in_review"]),
            ("Жалобы: одобрены", stats["complaints_approved"]),
            ("Жалобы: отклонены", stats["complaints_rejected"]),
            ("Жалобы: преобразованы в задачу", stats["complaints_converted_to_task"]),
            ("Задачи (всего)", stats["tasks"]),
            ("Задачи: новые", stats["tasks_new"]),
            ("Задачи: приняты", stats["tasks_accepted"]),
            ("Задачи: в работе", stats["tasks_in_progress"]),
            ("Задачи: выполнены", stats["tasks_done"]),
            ("Задачи: отменены", stats["tasks_cancelled"]),
            ("Дата формирования (UTC)", datetime.utcnow().isoformat()),
        ]
        for key, value in rows:
            pdf.drawString(40, y, f"{key}: {value}")
            y -= 20
            if y < 80:
                pdf.showPage()
                y = 800
                pdf.setFont(self._font_regular, 11)
        pdf.showPage()
        pdf.save()
        return buffer.getvalue()

    async def complaints_xlsx(self, *, status: str | None = None) -> bytes:
        items, total = await self._complaint_service.list_all(status=status, limit=1000, offset=0)
        wb = Workbook()
        ws = wb.active
        ws.title = "Жалобы"
        ws.append(["ID", "ID объекта", "ID пользователя", "Текст", "Анонимно", "Статус", "Создана"])
        for item in items:
            ws.append(
                [
                    item.id,
                    item.object_id,
                    item.user_id,
                    item.text,
                    "Да" if item.is_anonymous else "Нет",
                    self._complaint_status_ru(item.status),
                    item.created_at.isoformat(),
                ]
            )
        ws.append([])
        ws.append(["Итого", total])
        ws.append(["Дата формирования (UTC)", datetime.utcnow().isoformat()])
        return self._workbook_to_bytes(wb)

    async def complaints_pdf(self, *, status: str | None = None) -> bytes:
        items, total = await self._complaint_service.list_all(status=status, limit=200, offset=0)
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        y = 800
        pdf.setFont(self._font_bold, 14)
        pdf.drawString(40, y, "Отчет по жалобам")
        y -= 25
        pdf.setFont(self._font_regular, 10)
        pdf.drawString(40, y, f"Фильтр по статусу: {status or 'все'}")
        y -= 18
        pdf.drawString(40, y, f"Всего: {total}")
        y -= 22
        for item in items:
            line = f"#{item.id} объект={item.object_id} статус={self._complaint_status_ru(item.status)} анонимно={'да' if item.is_anonymous else 'нет'}"
            pdf.drawString(40, y, line[:110])
            y -= 15
            if y < 80:
                pdf.showPage()
                y = 800
                pdf.setFont(self._font_regular, 10)
        pdf.showPage()
        pdf.save()
        return buffer.getvalue()

    async def tasks_xlsx(self, *, status: str | None = None) -> bytes:
        items, total = await self._task_service.list_all(status=status, limit=1000, offset=0)
        wb = Workbook()
        ws = wb.active
        ws.title = "Задачи"
        ws.append(
            [
                "ID",
                "Название",
                "Статус",
                "ID организации",
                "ID жалобы",
                "Дедлайн",
                "Создана",
            ]
        )
        for item in items:
            ws.append(
                [
                    item.id,
                    item.title,
                    self._task_status_ru(item.status),
                    item.org_id,
                    item.complaint_id,
                    item.deadline.isoformat() if item.deadline else "",
                    item.created_at.isoformat(),
                ]
            )
        ws.append([])
        ws.append(["Итого", total])
        ws.append(["Дата формирования (UTC)", datetime.utcnow().isoformat()])
        return self._workbook_to_bytes(wb)

    async def tasks_pdf(self, *, status: str | None = None) -> bytes:
        items, total = await self._task_service.list_all(status=status, limit=200, offset=0)
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        y = 800
        pdf.setFont(self._font_bold, 14)
        pdf.drawString(40, y, "Отчет по задачам")
        y -= 25
        pdf.setFont(self._font_regular, 10)
        pdf.drawString(40, y, f"Фильтр по статусу: {status or 'все'}")
        y -= 18
        pdf.drawString(40, y, f"Всего: {total}")
        y -= 22
        for item in items:
            line = f"#{item.id} статус={self._task_status_ru(item.status)} орг={item.org_id} название={item.title}"
            pdf.drawString(40, y, line[:110])
            y -= 15
            if y < 80:
                pdf.showPage()
                y = 800
                pdf.setFont(self._font_regular, 10)
        pdf.showPage()
        pdf.save()
        return buffer.getvalue()

    @staticmethod
    def _workbook_to_bytes(wb: Workbook) -> bytes:
        output = BytesIO()
        wb.save(output)
        return output.getvalue()
