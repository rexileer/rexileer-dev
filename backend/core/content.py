"""Authored bilingual copy. Service claims are grounded in the project registry."""


def pair(ru, en):
    return {"ru": ru, "en": en}


def localize(value, lang):
    if isinstance(value, dict):
        if set(value) == {"ru", "en"}:
            return value[lang]
        return {key: localize(item, lang) for key, item in value.items()}
    if isinstance(value, list):
        return [localize(item, lang) for item in value]
    return value


UI = {
    "intro_title": pair("Меньше ручной", "Less manual"),
    "intro_name": pair("Дмитрий Гребенкин", "Dmitry Grebenkin"),
    "home_navigation": pair("Разделы сайта", "Site navigation"),
    "home_demo_label": pair("ДЕМО · НА ТЕСТОВЫХ ДАННЫХ", "DEMOS · SAMPLE DATA"),
    "home_demo_cta": pair("Попробовать", "Try the demos"),
    "intro_accent": pair("работы.", "work."),
    "intro_copy": pair(
        "Делаю сайты и веб-сервисы целиком, от интерфейса до сервера. Связываю CRM с другими системами и подключаю ИИ.",
        "I build complete websites and web apps, from the interface to the backend. I connect CRMs with other systems and add AI.",
    ),
    "intro_hint": pair(
        "Расскажите, что сейчас приходится делать вручную.",
        "Tell me what you still do by hand.",
    ),
    "intro_proof_label": pair("Пример", "Example"),
    "intro_proof_meatbot": pair(
        "MeatBot: учёт партий от сырья до выпуска",
        "MeatBot: tracking batches from raw materials to finished output",
    ),
    "lab_title": pair(
        "Как задача становится системой", "How a problem becomes a system"
    ),
    "lab_note": pair(
        "Интерактивный пример · демонстрационные данные",
        "Interactive example · demonstration data",
    ),
    "lab_input": pair("На входе", "Input"),
    "lab_output": pair("На выходе", "Output"),
    "lab_run": pair("Запустить разбор", "Run walkthrough"),
    "lab_pause": pair("Пауза", "Pause"),
    "lab_resume": pair("Продолжить", "Continue"),
    "lab_again": pair("Ещё раз", "Run again"),
    "lab_step": pair("Шаг", "Step"),
    "lab_case": pair(
        "Кейс, на котором основан сценарий", "The case behind this workflow"
    ),
    "selected_title": pair("Разобрать по делу.", "See how it works."),
    "implemented": pair("Реализованный сценарий", "Implemented workflow"),
    "catalog_title": pair("Работы и решения.", "Work & systems."),
    "technical_view": pair("Технический контур", "Technical outline"),
    "technical_hint": pair(
        "Подтверждённый стек проекта. Разбор реализации — ниже.",
        "The documented project stack. Implementation details follow below.",
    ),
    "screens": pair("Экраны и архитектура", "Screens & architecture"),
    "screens_hint": pair(
        "Выберите экран. Нажмите на изображение, чтобы открыть целиком.",
        "Choose a screen. Open the image to inspect it at full size.",
    ),
    "cases": pair("Проекты", "Projects"),
    "services": pair("Услуги", "Services"),
    "work": pair("Другие работы", "More work"),
    "contact": pair("Контакты", "Contact"),
    "discuss": pair("Обсудить задачу", "Discuss your project"),
    "telegram": pair("Обсудить задачу в Telegram", "Let's talk on Telegram"),
    "see_cases": pair("Посмотреть проекты", "Explore the projects"),
    "hero_title": pair("Backend, AI и автоматизация.", "Backend, AI & automation."),
    "hero_accent": pair("Чтобы всё работало.", "Built to work."),
    "hero_lead": pair(
        "Разрабатываю Python-сервисы, Telegram-ботов, парсеры и AI-интеграции. Подключаюсь к существующим проектам: разбираюсь в коде, исправляю проблемы и довожу систему до запуска.",
        "I build Python services, Telegram bots, data pipelines and AI integrations. I also take over existing projects: understand the code, fix what's broken and get the system running.",
    ),
    "home_seo": pair(
        "Веб-сервисы, автоматизация, CRM и ИИ | Rexileer",
        "Web Apps, Automation, CRM & AI | Rexileer",
    ),
    "services_seo": pair(
        "Веб-сервисы, боты и интеграции с CRM и ИИ | Rexileer",
        "Web apps, bots, CRM & AI integrations | Rexileer",
    ),
    "inquiry_hint": pair(
        "Пришлите задачу и желаемый результат; если проект уже есть — ссылку и описание проблемы. Я уточню вопросы и предложу формат работы и оценки.",
        "Send the task and the result you need; for an existing project, include a link and the issue. I'll clarify the open questions and suggest how to scope and estimate the work.",
    ),
    "email_alternative": pair("Или напишите на email", "Or write by email"),
    "service_brief_title": pair(
        "Что приложить к запросу", "What to include in a request"
    ),
    "similar": pair("Обсудить похожую задачу", "Discuss a similar project"),
    "case_inquiry": pair(
        "Опишите ваш процесс и нужный результат. Я уточню различия с этим кейсом и предложу следующий шаг.",
        "Describe your workflow and the result you need. I'll clarify how it differs from this case and suggest the next step.",
    ),
    "pipeline_label": pair("От запроса — до результата", "From request to result"),
    "pipeline_note": pair(
        "Типовой контур системы. Архитектура подбирается под задачу.",
        "An example system flow. The architecture follows the problem.",
    ),
    "request": pair("Запрос / событие", "Request / event"),
    "rules": pair("API и бизнес-правила", "API & business rules"),
    "queue": pair("Фоновые задачи", "Background jobs"),
    "data": pair("Данные и поиск", "Data & retrieval"),
    "answer": pair("Интеграция / ответ", "Integration / response"),
    "direction_title": pair("С какой задачей прийти", "What can I help with?"),
    "direction_lead": pair(
        "От отдельной интеграции до backend-продукта. Выберите направление — там задачи, подход и реальные кейсы.",
        "From a single integration to a complete backend product. Each service explains the work, the approach and relevant projects.",
    ),
    "all_services": pair("Все услуги", "All services"),
    "selected": pair("Из практики", "Selected work"),
    "cases_title": pair(
        "Задача. Решение. Рабочий результат.", "Real problems. Working systems."
    ),
    "catalog_search": pair("Поиск по проектам", "Search projects"),
    "catalog_placeholder": pair(
        "Например, Bitrix24 или Django", "For example, Bitrix24 or Django"
    ),
    "catalog_find": pair("Найти", "Search"),
    "catalog_clear": pair("Очистить запрос", "Clear search"),
    "catalog_categories": pair("Категории проектов", "Project categories"),
    "catalog_search_scope": pair(
        "Ищет по названию, описанию и стеку во всех проектах, включая архив.",
        "Searches titles, descriptions and technologies across all projects, including the archive.",
    ),
    "catalog_found": pair("Найдено", "Found"),
    "catalog_of": pair("из", "of"),
    "cases_lead": pair(
        "Интерфейсы, рабочие сценарии и архитектура. От задачи и моего вклада — к тому, как устроен продукт.",
        "Actual interfaces, workflows and engineering decisions. Each case explains the problem, my contribution and the resulting system.",
    ),
    "all_cases": pair("Все кейсы", "All case studies"),
    "problem": pair("Задача", "Problem"),
    "solution": pair("Решение", "Solution"),
    "result": pair("Результат", "Outcome"),
    "role": pair("Мой вклад", "My contribution"),
    "stack": pair("Технологии", "Technology"),
    "read_case": pair("Разобрать кейс", "Read the case"),
    "rescue_eyebrow": pair("Не обязательно с нуля", "Existing projects welcome"),
    "rescue_title": pair("Проект уже существует?", "Already have a project?"),
    "rescue_lead": pair(
        "Бот сломался, API отдаёт ошибку или предыдущий разработчик ушёл — можно начать с текущего кода.",
        "A broken bot, a failing API, or a developer who moved on — we can start with what you already have.",
    ),
    "rescue_steps": pair(
        [
            "Изучу код и воспроизведу проблему",
            "Определю, что можно сохранить",
            "Исправлю критичные места",
            "Проверю и доведу до рабочего состояния",
        ],
        [
            "Read the code and reproduce the issue",
            "Identify what can be kept",
            "Fix the critical parts",
            "Verify the system and get it running",
        ],
    ),
    "audit": pair(
        "Если объём неясен, предлагаю платный аудит. Сначала согласуем границы и стоимость. Передам письменный разбор: воспроизведённые сбои и причины, риски, что можно сохранить, список исправлений по приоритету и план этапов с оценкой объёма. Неизвестные обозначу отдельно; разработку согласуем после разбора.",
        "If the scope is unclear, I suggest a paid review. We agree its boundaries and price first. You receive written findings: reproduced failures and causes, risks, what can be kept, prioritized fixes and an estimated implementation plan. I make remaining uncertainties explicit; development is agreed after the review.",
    ),
    "send_code": pair(
        "Прислать задачу или текущий код", "Send the task or existing code"
    ),
    "process_eyebrow": pair("Прозрачный процесс", "A clear process"),
    "process_title": pair(
        "Сначала разобраться. Потом разработать.", "Understand first. Build second."
    ),
    "process": [
        {
            "title": pair("Разбираемся в задаче", "Understand the problem"),
            "text": pair(
                "Обсуждаем сценарий, ограничения и текущую систему. Уточняем, какой результат нужен.",
                "We discuss the workflow, constraints and existing system, then define the result you need.",
            ),
        },
        {
            "title": pair("Фиксируем объём", "Agree the scope"),
            "text": pair(
                "После уточнения задачи предлагаю этапы, результат каждого, стоимость и сроки. Фиксируем критерии приёмки и ограничения. Если код или интеграции ещё не изучены — сначала согласуем аудит; изменения объёма обсуждаем отдельно.",
                "After clarifying the task, I propose milestones, their deliverables, price and timeline. We agree acceptance criteria and constraints. If the code or integrations need investigation, we scope a review first; scope changes are agreed separately.",
            ),
        },
        {
            "title": pair("Реализуем и проверяем", "Build and verify"),
            "text": pair(
                "Разрабатываю, показываю промежуточный результат, проверяю основной сценарий и ошибки.",
                "I implement the system, share progress and test both the main workflow and failure cases.",
            ),
        },
        {
            "title": pair("Запускаем и передаём", "Launch and hand over"),
            "text": pair(
                "Запускаю и проверяю согласованные сценарии. Передаю код, настройки окружения, инструкции запуска и обновления, описание интеграций и доступов. Поддержку, исправления после приёмки и новые функции обсуждаем отдельно.",
                "I deploy and verify the agreed workflows, then hand over the code, environment configuration, startup and update instructions, and integration/access notes. Support, fixes after acceptance and new features are agreed separately.",
            ),
        },
    ],
    "contact_eyebrow": pair("Начнём с вашей задачи", "Start with your problem"),
    "contact_title": pair(
        "Расскажите, что должно работать.", "Tell me what needs to work."
    ),
    "contact_lead": pair(
        "Пришлите задачу, желаемый результат и ограничения. Для доработки — ссылку на проект и описание сбоя. Уточню вопросы и предложу план оценки или аудит, если без изучения кода объём неясен.",
        "Send the task, the result you need and any constraints. For existing projects, include a link and the issue. I'll clarify the questions and suggest how to estimate the work, or a review if the code needs investigation.",
    ),
    "contact_hint": pair(
        "Для новой разработки, доработки проекта или предложения о работе.",
        "For new builds, existing projects and engineering roles.",
    ),
    "footer": pair(
        "Веб-сервисы, автоматизация, интеграции с CRM и ИИ.",
        "Web apps, workflow automation, CRM and AI integrations.",
    ),
    "menu": pair("Открыть меню", "Open navigation"),
    "skip": pair("К содержимому", "Skip to content"),
    "all": pair("Все", "All"),
    "empty": pair(
        "В этом направлении пока нет кейсов.", "No projects in this category yet."
    ),
    "service_problems": pair("Знакомая ситуация?", "Sound familiar?"),
    "service_deliver": pair("Что могу сделать", "What I can build"),
    "relevant": pair("Релевантные проекты", "Relevant projects"),
    "faq": pair("Перед началом работы", "Before we start"),
    "related": pair("Смежные задачи", "Related services"),
    "engineering": pair("Инженерные решения", "Engineering decisions"),
    "features": pair("Возможности", "Features"),
    "gallery": pair("Как устроен продукт", "Inside the product"),
    "gallery_hint": pair(
        "Нажмите на изображение, чтобы рассмотреть детали.",
        "Open an image to inspect the details.",
    ),
    "next": pair("Следующий проект", "Next project"),
    "back": pair("Все проекты", "All projects"),
    "close": pair("Закрыть изображение", "Close image"),
    "prev_image": pair("Предыдущее изображение", "Previous image"),
    "next_image": pair("Следующее изображение", "Next image"),
    "diagram": pair(
        "Схема по материалам проекта", "Diagram based on project materials"
    ),
    "work_title": pair("Другие задачи. Та же инженерия.", "More work. The same care."),
    "work_lead": pair(
        "Небольшие продукты, интеграции и эксперименты. Назначение, подход и подтверждённый технологический контур.",
        "Smaller products, integrations and experiments. Their purpose, approach and documented technology.",
    ),
    "services_title": pair("Разработка под задачу.", "Engineering for your problem."),
    "services_lead": pair(
        "Веб-сервисы, боты, сбор данных и интеграции с CRM и ИИ. С нуля или на базе вашего проекта.",
        "Web apps, bots, data collection, CRM integrations and AI. I build new systems and improve existing ones.",
    ),
    "not_found": pair("Этой страницы нет.", "This page doesn't exist."),
    "go_home": pair("На главную", "Back home"),
    "overview": pair("Обзор", "Overview"),
}

CATEGORIES = [
    {"id": "backend", "label": pair("Backend", "Backend")},
    {"id": "ai", "label": pair("AI / RAG", "AI / RAG")},
    {"id": "telegram", "label": pair("Telegram", "Telegram")},
    {"id": "parsing", "label": pair("Парсинг / автоматизация", "Parsing / automation")},
    {"id": "integrations", "label": pair("Интеграции", "Integrations")},
]

SERVICES = [
    {
        "slug": "python-backend",
        "inquiry": pair(
            "Пришлите нужный сценарий, текущий стек и ссылку на проект или описание сбоя. Уточню ограничения и предложу этапы оценки и разработки.",
            "Send the workflow you need, your current stack and a project link or issue description. I'll clarify constraints and propose how to estimate and build the work.",
        ),
        "code": "01 / BACKEND",
        "icon": "{ }",
        "title": pair("Python backend", "Python backends"),
        "headline": pair(
            "Backend, на который можно опереться.", "A backend you can rely on."
        ),
        "summary": pair(
            "Django, FastAPI, API и интеграции. Новая разработка и восстановление существующих проектов.",
            "Django, FastAPI, APIs and integrations. New systems and repairs to existing projects.",
        ),
        "lead": pair(
            "Разрабатываю серверную логику, API и фоновые процессы. Если Python-проект уже есть, но не работает — начну с диагностики, а не с переписывания всего кода.",
            "I build server-side workflows, APIs and background jobs. If your Python project already exists but doesn't work, I'll begin with diagnosis and keep what can be kept.",
        ),
        "problems": pair(
            [
                "Предыдущий разработчик ушёл, проект остался незавершённым",
                "API падает, фоновые задачи теряются или сайт отдаёт 502",
                "Данные и бизнес-правила разнесены по таблицам и скриптам",
            ],
            [
                "The previous developer left an unfinished project",
                "An API fails, background jobs disappear, or the site returns 502",
                "Data and business rules are scattered across spreadsheets and scripts",
            ],
        ),
        "deliverables": [
            {
                "title": pair("API и доменная логика", "APIs & business logic"),
                "text": pair(
                    "REST API, модели данных, роли и права, интеграции с внешними сервисами и CRM.",
                    "REST APIs, data models, roles, permissions and integrations with external services and CRMs.",
                ),
            },
            {
                "title": pair(
                    "Фоновые процессы и данные", "Background processing & data"
                ),
                "text": pair(
                    "PostgreSQL, очереди Redis/Celery, повторные попытки, контроль состояний и обработка ошибок.",
                    "PostgreSQL, Redis/Celery queues, retries, explicit states and error handling.",
                ),
            },
            {
                "title": pair("Доработка и запуск", "Repair & deployment"),
                "text": pair(
                    "Диагностика чужого кода, исправление ошибок, Docker, VPS, Nginx/Gunicorn и CI/CD.",
                    "Reviewing unfamiliar code, fixing bugs, Docker, VPS deployment, Nginx/Gunicorn and CI/CD.",
                ),
            },
        ],
        "tags": [
            "Python",
            "Django",
            "FastAPI",
            "PostgreSQL",
            "Redis",
            "Celery",
            "Docker",
            "Nginx",
            "CI/CD",
        ],
        "projects": [
            "meatbot-production-crm",
            "hr-corporate-platform",
            "underground-taxi-analytics",
        ],
        "flow": [
            "Web / Telegram",
            "Django / FastAPI",
            "PostgreSQL + workers",
            "API / CRM",
        ],
        "faq": [
            {
                "q": pair(
                    "Можно прийти с чужим незавершённым кодом?",
                    "Can you take over another developer's code?",
                ),
                "a": pair(
                    "Да. Сначала воспроизведу проблему, изучу архитектуру и предложу, что сохранить, исправить или заменить. При неизвестном объёме начнём с платной диагностики.",
                    "Yes. I'll reproduce the issue, review the architecture and propose what to keep, fix or replace. For unclear scope, we can start with a paid diagnostic review.",
                ),
            },
            {
                "q": pair(
                    "Вы занимаетесь развёртыванием?", "Do you handle deployment?"
                ),
                "a": pair(
                    "Да: Docker, VPS, reverse proxy и CI/CD входят в мой опыт. Доступы и границы работ согласуем до начала.",
                    "Yes. My work includes Docker, VPS hosting, reverse proxies and CI/CD. We agree access and scope before starting.",
                ),
            },
            {
                "q": pair(
                    "Как оценить сроки и стоимость?",
                    "How do you estimate cost and delivery?",
                ),
                "a": pair(
                    "После описания сценария и просмотра текущего проекта. Если есть неизвестные, выделим диагностику или первый ограниченный этап.",
                    "After reviewing the workflow and the existing project. If there are unknowns, we can isolate a diagnostic stage or a small first milestone.",
                ),
            },
        ],
        "seo": pair(
            "Python разработчик — Django, FastAPI и доработка backend | Rexileer",
            "Python backend developer — Django, FastAPI & project rescue | Rexileer",
        ),
    },
    {
        "slug": "website-development",
        "inquiry": pair(
            "Расскажите, что посетитель должен сделать на сайте. Если сайт уже есть, пришлите ссылку или обезличенный пример.",
            "Tell me what visitors should be able to do. If the site already exists, share a link or an anonymized example.",
        ),
        "code": "05 / WEB",
        "icon": "▦",
        "title": pair("Разработка сайтов", "Website development"),
        "headline": pair(
            "Сайты целиком, от дизайна до запуска.",
            "Complete websites, from design to launch.",
        ),
        "summary": pair(
            "Сайт услуг, каталог или интернет-магазин. От дизайна и мобильной версии до админки, заявок и оплаты.",
            "Service sites, catalogs and online stores. From design and mobile layouts to admin tools, inquiries and payments.",
        ),
        "lead": pair(
            "Делаю сайты целиком: продумываю страницы, собираю интерфейс для телефона и компьютера, подключаю сервер, админку и интеграции. Берусь и за новые сайты, и за доработку существующих.",
            "I build the whole website: I plan the pages, create interfaces for mobile and desktop, and build the backend, admin tools and integrations. I also improve existing sites.",
        ),
        "problems": pair(
            [
                "Нужен сайт услуг, каталог или магазин, а собирать его по частям некому",
                "На существующем сайте неудобно оставить заявку, найти товар или оформить заказ",
                "Команде приходится вручную переносить данные или просить разработчика изменить контент",
            ],
            [
                "You need a service site, catalog or store without coordinating several separate builds",
                "It's hard to send an inquiry, find a product or check out on the current site",
                "Staff have to copy data manually or ask a developer to update content",
            ],
        ),
        "deliverables": [
            {
                "title": pair("Страницы и интерфейс", "Pages and interface"),
                "text": pair(
                    "Структура, дизайн и адаптивная вёрстка. Каталог, фильтры, формы или корзина — по задаче.",
                    "Page structure, design and responsive layouts. Catalogs, filters, forms or carts as needed.",
                ),
            },
            {
                "title": pair("Сервер и админка", "Backend and admin tools"),
                "text": pair(
                    "Данные и API, панель для обновления страниц или каталога и обработки заявок или заказов.",
                    "Data and APIs, plus admin tools to update pages or products and manage inquiries or orders.",
                ),
            },
            {
                "title": pair("Интеграции и запуск", "Integrations and launch"),
                "text": pair(
                    "Связь с CRM, уведомления или оплата по задаче. Проверка основных сценариев перед запуском.",
                    "CRM, notifications or payment integration as needed. Key workflows checked before launch.",
                ),
            },
        ],
        "tags": ["HTML / CSS", "JavaScript", "HTMX", "React", "Django", "REST API"],
        "projects": ["shopi", "priceflow-ai"],
        "flow": pair(
            [
                "Сценарии и структура",
                "Дизайн и интерфейс",
                "Сервер и админка",
                "Проверка и запуск",
            ],
            [
                "Workflows and structure",
                "Design and interface",
                "Backend and admin tools",
                "Testing and launch",
            ],
        ),
        "faq": [
            {
                "q": pair("Обязательно делать сайт с нуля?", "Do I need a new site?"),
                "a": pair(
                    "Нет. Можно начать с одной страницы или сценария, например поиска по каталогу или оформления заказа.",
                    "No. We can start with one page or workflow, such as catalog search or checkout.",
                ),
            },
            {
                "q": pair(
                    "Можно запустить сначала простую версию?",
                    "Can we start with a smaller site?",
                ),
                "a": pair(
                    "Да. Сначала определим основное действие посетителя, а личный кабинет, интеграции и другие функции добавим, если они нужны.",
                    "Yes. We'll start with the main thing visitors need to do, then add accounts, integrations or other features if needed.",
                ),
            },
        ],
        "seo": pair(
            "Разработка сайтов, каталогов и интернет-магазинов | Rexileer",
            "Website, catalog and online store development | Rexileer",
        ),
    },
    {
        "slug": "telegram-bots",
        "inquiry": pair(
            "Опишите, что пользователь делает в боте, какие оплаты и интеграции нужны. Для доработки добавьте ссылку на бота и проблему; предложу следующий шаг.",
            "Describe what users do in the bot and which payments or integrations are needed. For improvements, include the bot link and issue; I'll suggest the next step.",
        ),
        "code": "02 / BOTS",
        "icon": "↗",
        "title": pair("Боты и уведомления", "Bots & notifications"),
        "headline": pair(
            "Боты для заказов и уведомлений.", "Bots for orders and notifications."
        ),
        "summary": pair(
            "Заказы, подписки, уведомления и связь с CRM. Telegram, MAX и другие мессенджеры под задачу.",
            "Orders, subscriptions, notifications and CRM integrations. Telegram, MAX and other messaging platforms on request.",
        ),
        "lead": pair(
            "Разрабатываю ботов с оплатой, уведомлениями и интеграциями с CRM. Для Telegram Bot API использую aiogram. Если нужен клиентский API Telegram, использую Telethon. Также берусь за ботов для MAX и других мессенджеров.",
            "I build bots for payments, notifications and CRM integrations. I use aiogram with the Telegram Bot API and Telethon when a project needs Telegram’s client API. I also build bots for MAX and other messaging platforms on request.",
        ),
        "problems": pair(
            [
                "Оплаты и доступы приходится проверять вручную",
                "Бот вырос, но данные, админка и фоновые задачи не связаны",
                "Существующий бот ломается в многошаговых сценариях",
            ],
            [
                "Payments and access are checked manually",
                "The bot has grown, but its data, admin and jobs aren't connected",
                "An existing bot breaks during multi-step workflows",
            ],
        ),
        "deliverables": [
            {
                "title": pair("Клиентские сценарии", "User workflows"),
                "text": pair(
                    "Каталоги, заказы, подписки, формы и уведомления. Явные состояния и восстановление прерванных диалогов.",
                    "Catalogs, orders, subscriptions, forms and notifications. Explicit states and recovery of interrupted conversations.",
                ),
            },
            {
                "title": pair("Платежи и интеграции", "Payments & integrations"),
                "text": pair(
                    "YooKassa, выдача доступа, CRM и внешние API. Подтверждение оплаты и повторные события учитываются в логике.",
                    "YooKassa, access provisioning, CRMs and external APIs. Payment confirmation and repeated events are handled in the workflow.",
                ),
            },
            {
                "title": pair("Управление и доработка", "Operations & improvements"),
                "text": pair(
                    "Django Admin, справочники, фоновые задачи и рассылки. Могу подключиться к текущему коду.",
                    "Django Admin, reference data, background jobs and messaging. I can work with your existing codebase.",
                ),
            },
        ],
        "tags": [
            "Python",
            "aiogram",
            "Telegram Bot API",
            "Telethon",
            "Django",
            "FastAPI",
            "PostgreSQL",
            "Redis",
            "Celery",
            "YooKassa",
        ],
        "projects": [
            "payment-broadcast-bot",
            "steps-corporate-gamification",
            "hr-corporate-platform",
        ],
        "flow": [
            pair("Мессенджер", "Messaging platform"),
            pair("Сценарии бота", "Bot workflows"),
            pair("Backend и база данных", "Backend & database"),
            pair("Платежи, CRM и уведомления", "Payments, CRM & notifications"),
        ],
        "faq": [
            {
                "q": pair(
                    "Можно доработать уже запущенного бота?",
                    "Can you improve a bot that's already live?",
                ),
                "a": pair(
                    "Да. Изучу обработчики, модели данных и текущий запуск. Согласуем, как выпускать изменения и проверять сценарии.",
                    "Yes. I'll review the handlers, data model and deployment, then agree how to release and verify changes.",
                ),
            },
            {
                "q": pair(
                    "Нужна ли отдельная админка?", "Does a bot need an admin interface?"
                ),
                "a": pair(
                    "Зависит от задачи. Если нужно управлять каталогом, контентом, оплатами или пользователями — админка позволяет делать это без правок кода.",
                    "It depends. If you need to manage a catalog, content, payments or users, an admin interface lets you do that without editing code.",
                ),
            },
            {
                "q": pair("Можно связать бота с CRM?", "Can the bot connect to a CRM?"),
                "a": pair(
                    "Да, через доступный API или webhook. Сначала проверим возможности CRM, права доступа и события, которые нужно передавать.",
                    "Yes, using the available API or webhooks. First we'll check the CRM capabilities, access and events that need to be exchanged.",
                ),
            },
        ],
        "seo": pair(
            "Боты для Telegram и MAX, уведомления и интеграции | Rexileer",
            "Telegram & MAX bots, notifications and integrations | Rexileer",
        ),
    },
    {
        "slug": "parsers-automation",
        "inquiry": pair(
            "Пришлите примеры источников, нужные поля, частоту сбора и формат результата. Проверю доступный способ получения данных и предложу объём работ.",
            "Send example sources, the fields you need, collection frequency and output format. I'll assess how the data can be obtained and propose the scope.",
        ),
        "code": "03 / DATA",
        "icon": "⇄",
        "title": pair("Парсинг и автоматизация", "Parsing & automation"),
        "headline": pair(
            "Данные приходят. Процессы работают.",
            "Collect the data. Connect the workflow.",
        ),
        "summary": pair(
            "Сбор из сайтов, Telegram и API. Очереди, фильтрация, нормализация и управляемый результат.",
            "Collection from websites, Telegram and APIs. Queues, filtering, normalization and a usable result.",
        ),
        "lead": pair(
            "Разрабатываю системы регулярного сбора данных: несколько источников, фоновые исполнители, хранение, проверка качества и доставка результата. Не только скрипт для одного запуска.",
            "I build repeatable data collection systems: multiple sources, background workers, storage, quality checks and delivery. The pipeline can keep running after the first import.",
        ),
        "problems": pair(
            [
                "Нужные данные приходится собирать с нескольких площадок вручную",
                "Парсер останавливается, появляются дубли и разные форматы",
                "Excel-прайсы и выгрузки требуют постоянной ручной подготовки",
            ],
            [
                "Useful data has to be gathered manually from several sources",
                "A parser stops, creates duplicates or produces inconsistent formats",
                "Excel price lists and exports need recurring manual preparation",
            ],
        ),
        "deliverables": [
            {
                "title": pair("Регулярный сбор", "Repeatable collection"),
                "text": pair(
                    "Сайты, Telegram и API; Selenium/Playwright, прокси, расписания, ограничения и повторные попытки.",
                    "Websites, Telegram and APIs; Selenium/Playwright, proxies, schedules, limits and retries.",
                ),
            },
            {
                "title": pair("Данные в единой форме", "Consistent data"),
                "text": pair(
                    "Нормализация, дедупликация, фильтры и PostgreSQL. Для таблиц — preview и сопоставление колонок.",
                    "Normalization, deduplication, filters and PostgreSQL. For spreadsheets: previews and column mapping.",
                ),
            },
            {
                "title": pair(
                    "Результат в вашем процессе", "Results where you need them"
                ),
                "text": pair(
                    "Очереди и статусы задач, мониторинг, уведомления, выгрузка в Excel, Google Sheets или API.",
                    "Queues, task states, monitoring, notifications and delivery to Excel, Google Sheets or an API.",
                ),
            },
        ],
        "tags": [
            "Python",
            "FastAPI",
            "Django",
            "Selenium",
            "Playwright",
            "Pyrogram",
            "Celery",
            "Redis",
            "PostgreSQL",
            "openpyxl",
        ],
        "projects": ["avito-parts-parser", "priceflow-ai", "miyoumi-vk-analytics"],
        "flow": [
            "Sites / Telegram / API",
            "Workers + retries",
            "Normalize + store",
            "Excel / API / alerts",
        ],
        "faq": [
            {
                "q": pair(
                    "Чем это отличается от одноразового скрипта?",
                    "How is this different from a one-off script?",
                ),
                "a": pair(
                    "Есть расписание, статусы, очереди, повторы, хранение и контроль ошибок. Можно понять, что собралось, а что требует внимания.",
                    "A system has schedules, states, queues, retries, storage and error visibility. You can tell what was collected and what needs attention.",
                ),
            },
            {
                "q": pair(
                    "Какие источники можно подключить?",
                    "Which sources can be connected?",
                ),
                "a": pair(
                    "Сайты, Telegram и внешние API. Возможность и способ сбора определяются после просмотра источника и доступных интерфейсов.",
                    "Websites, Telegram and external APIs. Feasibility and collection methods depend on the source and its available interfaces.",
                ),
            },
            {
                "q": pair(
                    "Что делать, если сайт изменился и парсер сломался?",
                    "What if the source changes and breaks the parser?",
                ),
                "a": pair(
                    "Воспроизведу сбой, проверю получение страницы и извлечение полей. Доработаем сбор и добавим контроль нужных ошибок.",
                    "I'll reproduce the failure and check both page access and field extraction, then update collection and relevant failure checks.",
                ),
            },
        ],
        "seo": pair(
            "Парсеры Python и автоматизация — сбор данных и API | Rexileer",
            "Python parsing & automation — data collection and APIs | Rexileer",
        ),
    },
    {
        "slug": "ai-rag",
        "inquiry": pair(
            "Опишите сценарий и пришлите примеры документов и вопросов без закрытых данных. Предложу, как проверить качество на небольшом примере и оценить интеграцию.",
            "Describe the workflow and send sample documents and questions without confidential data. I'll propose a small quality check and how to estimate the integration.",
        ),
        "code": "04 / AI",
        "icon": "✳",
        "title": pair("AI / RAG-интеграции", "AI / RAG integrations"),
        "headline": pair(
            "AI, который работает с вашими данными.", "AI connected to your data."
        ),
        "summary": pair(
            "База знаний, поиск по документам, AI-оценка и CRM. Модель внутри понятного рабочего сценария.",
            "Knowledge bases, document retrieval, AI scoring and CRMs. A model inside a defined workflow.",
        ),
        "lead": pair(
            "Подключаю AI к рабочим процессам: ответы по вашим документам и каталогу, оценка заявок, помощь сотрудникам в CRM. Настраиваю обновление знаний, правила ответа и передачу вопроса человеку.",
            "I connect AI to working processes: answers from your documents and catalog, inquiry scoring and assistance inside a CRM. I set up knowledge updates, answer rules and human handoff.",
        ),
        "problems": pair(
            [
                "Документы есть, но сотрудникам сложно быстро найти нужный ответ",
                "Чат с моделью не опирается на каталог и выдаёт неподтверждённые факты",
                "Лиды и обращения нужно оценивать по правилам вашего проекта",
            ],
            [
                "Documents exist, but the right answer is hard to find",
                "The model ignores the catalog and makes unsupported claims",
                "Inquiries need to be assessed against your project's criteria",
            ],
        ),
        "deliverables": [
            {
                "title": pair(
                    "Управляемая база знаний", "A maintainable knowledge base"
                ),
                "text": pair(
                    "Обработка DOCX/XLSX, embeddings, vector и hybrid search. Источники и каталог можно обновлять.",
                    "DOCX/XLSX ingestion, embeddings, vector and hybrid search. Source documents and catalog data remain maintainable.",
                ),
            },
            {
                "title": pair("Рабочая интеграция", "A workflow integration"),
                "text": pair(
                    "Bitrix24, Telegram или API; фоновые задачи, история диалогов и AI scoring/classification.",
                    "Bitrix24, Telegram or an API; background jobs, conversation history and AI scoring/classification.",
                ),
            },
            {
                "title": pair("Контроль ответа", "Answer controls"),
                "text": pair(
                    "Контекст из найденных источников, ограничения на факты, контроль ошибок и сценарий передачи человеку. Абсолютную безошибочность модели не обещаю.",
                    "Retrieved source context, factual constraints, failure handling and a human handoff. I don't promise that a model will never make a mistake.",
                ),
            },
        ],
        "tags": [
            "Python",
            "Django",
            "DRF",
            "pgvector",
            "FastEmbed",
            "PostgreSQL",
            "Redis / RQ",
            "OpenAI-compatible API",
            "Bitrix24",
        ],
        "projects": [
            "ai-consultant-bitrix-rag",
            "ai-lead-scoring",
            "ai-media-platform",
        ],
        "flow": [
            "Documents / catalog",
            "Embeddings + retrieval",
            "LLM + controls",
            "CRM / Telegram / human",
        ],
        "faq": [
            {
                "q": pair(
                    "Чем RAG отличается от обычного чата с LLM?",
                    "How is RAG different from a basic LLM chat?",
                ),
                "a": pair(
                    "Перед ответом система ищет релевантные фрагменты ваших документов и передаёт их модели. Качество зависит от источников, retrieval и правил ответа.",
                    "Before answering, the system retrieves relevant passages from your documents and supplies them to the model. Quality depends on sources, retrieval and answer rules.",
                ),
            },
            {
                "q": pair(
                    "Можно использовать GigaChat или другую модель?",
                    "Can we use GigaChat or another model?",
                ),
                "a": pair(
                    "Провайдера выбираем по API, данным, ограничениям и бюджету. В моих кейсах есть OpenAI-compatible API; другого провайдера сначала проверим на небольшом сценарии.",
                    "We'll choose a provider based on its API, data requirements, constraints and budget. My projects include OpenAI-compatible APIs; a different provider would first be validated on a small workflow.",
                ),
            },
            {
                "q": pair(
                    "Можно подключить внутренние документы и CRM?",
                    "Can this connect internal documents and a CRM?",
                ),
                "a": pair(
                    "Да. В кейсе AI Consultant реализованы DOCX/XLSX ingestion, hybrid retrieval и Bitrix24 webhooks. Для вашего проекта определим права, обновление знаний и критерии качества.",
                    "Yes. AI Consultant includes DOCX/XLSX ingestion, hybrid retrieval and Bitrix24 webhooks. For your project we'll define permissions, updates and quality criteria.",
                ),
            },
        ],
        "seo": pair(
            "AI-интеграции и RAG-разработка — документы, LLM, CRM | Rexileer",
            "AI integrations & RAG development — documents, LLMs & CRM | Rexileer",
        ),
    },
]
