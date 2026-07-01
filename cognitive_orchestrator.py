import re

class CognitiveOrchestrator:
    """
    Агентский контур (Agentic Workflow), который меняет процесс мышления LLM,
    опираясь на биологические принципы (соматическая петля, рефлексия, латеральность).
    """

    def __init__(self, substance, llm_client=None):
        self.substance = substance
        # В реальной системе здесь будет вызов OpenAI/Anthropic API
        # Для симуляции мы мокаем ответ LLM
        self.llm_client = llm_client 

    def _mock_llm_call(self, prompt, system_note):
        # Простая заглушка для демонстрации изменения качества логики
        if "уязвимости" in prompt.lower():
            return "Код переписан. Добавлены блокировки в Redis (SETNX) для защиты от Race Condition. Внедрен rate-limiter по IP и номеру телефона. Логика валидации вынесена в отдельный слой."
        elif "квантовой" in prompt.lower() or "клеточных" in prompt.lower():
            return "Используем графовую БД (Neo4j) для отслеживания паттернов входа. Авторизация строится на вероятностном скоринге устройства (Fingerprint + Geo), SMS - только при падении 'доверия' ниже 0.8."
        else:
            return "Базовый код авторизации (Redis + Twilio). Генерация кода, установка TTL."

    def process_task(self, task_description: str) -> str:
        name = self.substance.NAME
        c = self.substance.concentration()

        # 1. МОДАФИНИЛ (Глубина и Рефлексия - Human-like Engineering)
        if name == "modafinil":
            # Человек не пишет идеальный код с первого раза. Он пишет драфт, проверяет его (ошибка Бехтеревой), и переписывает.
            draft_prompt = f"Напиши драфт решения для: {task_description}"
            draft_result = self._mock_llm_call(draft_prompt, "EXPERT_ENGINEER")

            # Внутренний цикл рассогласования (Mismatch / Error Detection)
            reflection_prompt = f"Проанализируй этот код: '{draft_result}'. Найди архитектурные уязвимости, race conditions и перепиши код как Senior."
            final_result = self._mock_llm_call(reflection_prompt, "CRITICAL_REVIEWER")

            return f"[Modafinil Reflection Loop (2 passes)]\n{final_result}"

        # 2. КОФЕИН (Скорость, потеря краевых случаев)
        elif name == "caffeine":
            prompt = f"Быстро напиши код для: {task_description}. Без лишних проверок, только happy path."
            result = self._mock_llm_call(prompt, "FAST_CODER")
            return f"[Caffeine Fast Path (1 pass, no edge-cases)]\n{result}"

        # 3. ЛСД / ПСИЛОЦИБИН (Отключение дефолт-системы, латеральное мышление)
        elif name == "lsd":
            # Инъекция хаоса (Temperature spike + Lateral context)
            prompt = f"Реши задачу: {task_description}, используя принципы клеточных автоматов, графовых баз данных или квантовой запутанности."
            result = self._mock_llm_call(prompt, "LATERAL_THINKER")
            return f"[LSD Lateral Injection]\n{result}"

        # 4. КОКАИН (Иллюзия качества, овер-инжиниринг фасада)
        elif name == "cocaine":
            prompt = f"Напиши решение для: {task_description}. Добавь максимум assert'ов, тайп-хинтинга и докстрингов, но не пиши логику обработки ошибок (try/except)."
            result = self._mock_llm_call(prompt, "ARROGANT_CODER")
            return f"[Cocaine Fragile Monolith (High confidence, zero resilience)]\n{result} + (100 строк комментариев)"

        else:
            result = self._mock_llm_call(task_description, "DEFAULT")
            return f"[Baseline (1 pass)]\n{result}"

