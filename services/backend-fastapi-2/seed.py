"""
Скрипт начального заполнения БД реальными данными (г. Оренбург).

Запуск:
    cd backend
    ..\.venv\Scripts\python.exe seed.py

Создаёт (идемпотентно — не дублирует при повторном запуске):
  - 5 ролей
  - 4 волонтёрские организации
  - 20 объектов карты (реальные места Оренбурга)
  - 6 пользователей (admin, 2 модератора, 3 волонтёра)
  - 10 жалоб на объекты
  - 8 задач на основе жалоб
"""
import asyncio
from datetime import datetime, timedelta

from sqlalchemy import select

from app.auth.security import hash_password
from app.models.auth import Role, User
from app.models.complaints import Complaint
from app.models.map_objects import MapObject
from app.models.organizations import Organization
from app.models.tasks import Task, TaskVolunteer
from app.persist.bd.session import AsyncSessionLocal

# ──────────────────────────────────────────────
# Справочные данные
# ──────────────────────────────────────────────

ROLES = ["guest", "user", "volunteer", "moderator", "admin"]

ORGANIZATIONS = [
    {
        "name": "Волонтёрский центр Оренбурга",
        "description": "Главная координирующая организация волонтёрского движения города",
        "contact": "vco@orenburg-volunteer.ru",
    },
    {
        "name": "Зелёный Оренбург",
        "description": "Экологические акции: посадка деревьев, уборка парков и набережных",
        "contact": "green@orenburg.ru",
    },
    {
        "name": "Чистый город",
        "description": "Устранение несанкционированных свалок, покраска заборов, ремонт детских площадок",
        "contact": "clean@orenburg.ru",
    },
    {
        "name": "Добрые руки",
        "description": "Помощь пожилым жителям, уборка придомовых территорий",
        "contact": "goodhands@orenburg.ru",
    },
]

# Реальные объекты Оренбурга: (name, address, lat, lng, type)
MAP_OBJECTS = [
    ("Парк Победы",            "ул. Чкалова, 32",              51.7671, 55.1011, "park"),
    ("Набережная р. Урал",     "Набережная, 1",                51.7625, 55.1003, "promenade"),
    ("Сквер им. Полины Осипенко", "ул. Советская, 50",         51.7698, 55.0971, "square"),
    ("Парк им. Перовского",    "ул. Пролетарская, 243",        51.7815, 55.1072, "park"),
    ("Площадь Ленина",         "пл. Ленина, 1",                51.7680, 55.0988, "square"),
    ("Детский парк «Тополя»",  "ул. Пушкинская, 46",          51.7732, 55.1186, "park"),
    ("ДП «Строитель»",         "ул. Конституции СССР, 10",     51.7901, 55.1234, "park"),
    ("Сквер у ДК «Россия»",    "ул. Терешковой, 251",          51.8011, 55.1453, "square"),
    ("Берёзовая роща",         "пр. Автоматики, 3",            51.8072, 55.1601, "forest"),
    ("Центральный стадион",    "ул. Чкалова, 4",               51.7659, 55.0972, "stadium"),
    ("Пляж «Форштадт»",        "Набережная, район Форштадт",   51.7605, 55.0963, "beach"),
    ("Детская площадка №12",   "ул. Туркестанская, 17",        51.7745, 55.1234, "playground"),
    ("Детская площадка №34",   "ул. Салмышская, 48",           51.7831, 55.1398, "playground"),
    ("Бульвар Звёздный",       "пр. Победы, 76",               51.7888, 55.1512, "boulevard"),
    ("Сквер Дружбы",           "ул. Рыбаковская, 4",           51.7712, 55.1301, "square"),
    ("Ул. Советская (пешзона)", "ул. Советская, 1–100",        51.7692, 55.0981, "pedestrian_zone"),
    ("Площадка ТРК «Армада»",  "пр. Победы, 130",              51.7960, 55.1688, "parking"),
    ("МКР Степной, сквер",     "ул. Степная, 1",               51.7511, 55.1102, "square"),
    ("Набережная р. Сакмара",  "ул. Сакмарская, 1",            51.8120, 55.0891, "promenade"),
    ("Аллея Славы",            "ул. Советская / ул. Кирова",   51.7685, 55.0965, "alley"),
]

USERS = [
    # (email, password, role_name, full_name, org_index)  org_index — индекс в ORGANIZATIONS
    ("admin@volunteer.local",      "admin1234",   "admin",     "Администратор",          0),
    ("moderator1@volunteer.local", "moder1234",   "moderator", "Иванов Алексей",         0),
    ("moderator2@volunteer.local", "moder1234",   "moderator", "Петрова Мария",          1),
    ("vol1@volunteer.local",       "vol11234",    "volunteer", "Смирнов Денис",          1),
    ("vol2@volunteer.local",       "vol21234",    "volunteer", "Козлова Анна",           2),
    ("vol3@volunteer.local",       "vol31234",    "volunteer", "Фёдоров Сергей",         3),
]

# (object_index, user_index_or_None, text, is_anonymous, status)
COMPLAINTS = [
    (0,  1,    "На главной аллее парка Победы разбиты несколько фонарей, вечером темно и небезопасно.",           False, "new"),
    (1,  None, "На набережной Урала скопился мусор после выходных, урны переполнены.",                            True,  "in_review"),
    (2,  2,    "В сквере Полины Осипенко сломана скамейка — острые края, дети могут пораниться.",                 False, "approved"),
    (3,  None, "Клумбы в парке Перовского не поливались несколько недель, все цветы засохли.",                    True,  "converted_to_task"),
    (4,  3,    "На площади Ленина несколько плит тротуарного покрытия поднялись, пешеходы спотыкаются.",          False, "converted_to_task"),
    (6,  None, "Детская площадка в ДП Строитель: сломаны горка и две качели. Опасно для детей.",                  True,  "converted_to_task"),
    (11, 4,    "Детская площадка №12: качели висят на одном болте, грунт под горкой выбит.",                      False, "new"),
    (13, None, "Бульвар Звёздный: стволы молодых деревьев сломаны вандалами, нужна подвязка и замена.",           True,  "in_review"),
    (15, 5,    "Пешеходная зона на Советской: часть брусчатки провалилась, образовалась яма.",                    False, "approved"),
    (19, None, "Аллея Славы: несколько мемориальных табличек отвалились, требуется реставрация.",                 True,  "new"),
]

# (complaint_index, org_index, title, status, deadline_days, accepted_by_user_index)
TASKS = [
    (1, 0, "Уборка мусора на набережной Урала",          "accepted",    7,  1),
    (2, 0, "Ремонт скамейки в сквере Осипенко",          "in_progress", 5,  1),
    (3, 1, "Полив и восстановление клумб парка Перовского", "in_progress", 10, 2),
    (4, 2, "Ремонт тротуарных плит на пл. Ленина",       "accepted",    14, 1),
    (5, 2, "Ремонт детской площадки в ДП Строитель",     "in_progress", 7,  2),
    (7, 1, "Восстановление деревьев на бульваре Звёздном", "new",        None, None),
    (8, 3, "Ямочный ремонт брусчатки на Советской",      "accepted",    21, 1),
    (0, 0, "Замена фонарей в парке Победы",              "new",         None, None),
]

# (task_index, [volunteer_user_indices])
TASK_VOLUNTEERS = [
    (0, [3]),
    (1, [3, 4]),
    (2, [4, 5]),
    (3, [3]),
    (4, [4, 5]),
    (7, [5]),
]


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────

def _exists_check(items: list, key: str, value: str) -> bool:
    return any(getattr(i, key) == value for i in items)


# ──────────────────────────────────────────────
# Seed
# ──────────────────────────────────────────────

async def seed() -> None:
    async with AsyncSessionLocal() as session:

        # ── 1. Роли ──────────────────────────────
        print("\n[1/7] Роли")
        existing_roles = {r.name: r for r in (await session.execute(select(Role))).scalars().all()}
        for name in ROLES:
            if name not in existing_roles:
                r = Role(name=name)
                session.add(r)
                print(f"  + {name}")
            else:
                print(f"  = {name}")
        await session.flush()
        all_roles = {r.name: r for r in (await session.execute(select(Role))).scalars().all()}

        # ── 2. Организации ───────────────────────
        print("\n[2/7] Организации")
        existing_orgs = list((await session.execute(select(Organization))).scalars().all())
        org_objects: list[Organization] = list(existing_orgs)
        for data in ORGANIZATIONS:
            if not _exists_check(existing_orgs, "name", data["name"]):
                org = Organization(**data)
                session.add(org)
                await session.flush()
                org_objects.append(org)
                print(f"  + {org.name} (id={org.id})")
            else:
                match = next(o for o in existing_orgs if o.name == data["name"])
                print(f"  = {match.name} (id={match.id})")
        await session.flush()
        # Обновляем список после flush
        org_objects = list((await session.execute(select(Organization))).scalars().all())
        # Выравниваем по порядку ORGANIZATIONS
        org_by_name = {o.name: o for o in org_objects}
        ordered_orgs = [org_by_name[d["name"]] for d in ORGANIZATIONS]

        # ── 3. Объекты карты ─────────────────────
        print("\n[3/7] Объекты карты")
        existing_objs = list((await session.execute(select(MapObject))).scalars().all())
        map_objects: list[MapObject] = list(existing_objs)
        for name, address, lat, lng, obj_type in MAP_OBJECTS:
            if not _exists_check(existing_objs, "name", name):
                obj = MapObject(name=name, address=address, lat=lat, lng=lng, object_type=obj_type, source="manual")
                session.add(obj)
                await session.flush()
                map_objects.append(obj)
                print(f"  + {name}")
            else:
                print(f"  = {name}")
        await session.flush()
        map_objects = list((await session.execute(select(MapObject))).scalars().all())
        obj_by_name = {o.name: o for o in map_objects}
        ordered_objs = [obj_by_name[row[0]] for row in MAP_OBJECTS]

        # ── 4. Пользователи ──────────────────────
        print("\n[4/7] Пользователи")
        existing_users = list((await session.execute(select(User))).scalars().all())
        user_objects: list[User] = list(existing_users)
        for email, password, role_name, full_name, org_idx in USERS:
            if not _exists_check(existing_users, "email", email):
                u = User(
                    email=email,
                    password_hash=hash_password(password),
                    role=all_roles[role_name].id,
                    org_id=ordered_orgs[org_idx].id,
                    full_name=full_name,
                )
                session.add(u)
                await session.flush()
                user_objects.append(u)
                print(f"  + {email} [{role_name}]  пароль: {password}")
            else:
                match = next(u for u in existing_users if u.email == email)
                print(f"  = {match.email}")
        await session.flush()
        user_objects = list((await session.execute(select(User))).scalars().all())
        user_by_email = {u.email: u for u in user_objects}
        ordered_users = [user_by_email[row[0]] for row in USERS]

        # ── 5. Жалобы ────────────────────────────
        print("\n[5/7] Жалобы")
        existing_complaints = list((await session.execute(select(Complaint))).scalars().all())
        complaint_objects: list[Complaint] = []

        for obj_idx, user_idx, text, is_anon, status in COMPLAINTS:
            # Проверяем по тексту (первые 50 симв.)
            if not any(c.text[:50] == text[:50] for c in existing_complaints):
                uid = ordered_users[user_idx].id if user_idx is not None else None
                c = Complaint(
                    object_id=ordered_objs[obj_idx].id,
                    user_id=uid,
                    text=text,
                    is_anonymous=is_anon,
                    status=status,
                )
                session.add(c)
                await session.flush()
                complaint_objects.append(c)
                print(f"  + жалоба #{c.id} -> {ordered_objs[obj_idx].name[:30]} [{status}]")
            else:
                match = next(c for c in existing_complaints if c.text[:50] == text[:50])
                complaint_objects.append(match)
                print(f"  = жалоба #{match.id}")

        # ── 6. Задачи ────────────────────────────
        print("\n[6/7] Задачи")
        existing_tasks = list((await session.execute(select(Task))).scalars().all())
        task_objects: list[Task] = []

        now = datetime.utcnow()
        for comp_idx, org_idx, title, task_status, deadline_days, acceptor_idx in TASKS:
            if not any(t.title == title for t in existing_tasks):
                complaint = complaint_objects[comp_idx]
                deadline = (now + timedelta(days=deadline_days)) if deadline_days else None
                acceptor_user = ordered_users[acceptor_idx] if acceptor_idx is not None else None

                t = Task(
                    complaint_id=complaint.id,
                    org_id=ordered_orgs[org_idx].id,
                    title=title,
                    status=task_status,
                    deadline=deadline,
                    accepted_by_org_id=ordered_orgs[org_idx].id if task_status != "new" else None,
                    accepted_by_user_id=acceptor_user.id if acceptor_user else None,
                    accepted_at=now if task_status != "new" else None,
                )
                session.add(t)
                await session.flush()
                task_objects.append(t)
                print(f"  + задача #{t.id}: «{title[:45]}» [{task_status}]")
            else:
                match = next(t for t in existing_tasks if t.title == title)
                task_objects.append(match)
                print(f"  = задача #{match.id}: «{match.title[:45]}»")

        # ── 7. Назначения волонтёров ──────────────
        print("\n[7/7] Назначения волонтёров")
        existing_tv = list((await session.execute(select(TaskVolunteer))).scalars().all())
        for task_idx, vol_indices in TASK_VOLUNTEERS:
            if task_idx >= len(task_objects):
                continue
            task = task_objects[task_idx]
            for vi in vol_indices:
                user = ordered_users[vi]
                already = any(tv.task_id == task.id and tv.user_id == user.id for tv in existing_tv)
                if not already:
                    tv = TaskVolunteer(task_id=task.id, user_id=user.id)
                    session.add(tv)
                    print(f"  + задача #{task.id} << волонтёр {user.full_name}")
                else:
                    print(f"  = задача #{task.id} << {user.full_name} уже назначен")

        await session.commit()

    print("\nЗаполнение завершено!\n")
    print("Аккаунты для входа:")
    print("  admin@volunteer.local      / admin1234   [admin]")
    print("  moderator1@volunteer.local / moder1234   [moderator]")
    print("  moderator2@volunteer.local / moder1234   [moderator]")
    print("  vol1@volunteer.local       / vol11234    [volunteer]")
    print("  vol2@volunteer.local       / vol21234    [volunteer]")
    print("  vol3@volunteer.local       / vol31234    [volunteer]")


if __name__ == "__main__":
    print("=" * 55)
    print("  Заполнение БД — Волонтёрская платформа, г. Оренбург")
    print("=" * 55)
    asyncio.run(seed())
