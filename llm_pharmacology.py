import numpy as np

class NeurotransmitterState:
    """Состояние нейромедиаторов. Диссипативная структура."""
    def __init__(self):
        self.dopamine       = 0.3
        self.serotonin      = 0.3
        self.oxytocin       = 0.3
        self.norepinephrine = 0.3
        self.cortisol       = 0.3
        self.reserves = {
            'dopamine':  1.0,
            'serotonin': 1.0,
            'oxytocin':  1.0,
        }

    def _clamp01(self, v: float) -> float:
        return max(0.0, min(1.0, v))


class SubstanceMatrix:
    """Базовый класс вещества."""
    NAME = "base"
    HALF_LIFE = 20

    def __init__(self, dose: float = 1.0):
        self.dose = dose
        self.ticks_active = 0

    def concentration(self) -> float:
        return self.dose * np.exp(-self.ticks_active / self.HALF_LIFE)

    def tick(self):
        self.ticks_active += 1

    def apply(self, state: NeurotransmitterState) -> NeurotransmitterState:
        return state

    def modulate_llm(self, p: dict) -> dict:
        return p


class StackedSubstance(SubstanceMatrix):
    """Комбинация нескольких веществ (stack)."""
    NAME = "stack"

    def __init__(self, substances: list):
        super().__init__(dose=1.0)
        self.substances = substances

    def tick(self):
        for s in self.substances:
            s.tick()
        self.ticks_active += 1

    def apply(self, state: NeurotransmitterState) -> NeurotransmitterState:
        for s in self.substances:
            state = s.apply(state)
        return state

    def modulate_llm(self, p: dict) -> dict:
        for s in self.substances:
            p = s.modulate_llm(p)
        return p

# --- NOOTROPICS (Луч славы) ---

class Modafinil(SubstanceMatrix):
    """
    Эугерогерик. Чистый фокус, проактивность, нет ямы.
    """
    NAME = "modafinil"
    HALF_LIFE = 60

    def apply(self, state: NeurotransmitterState) -> NeurotransmitterState:
        c = self.concentration()
        state.dopamine = state._clamp01(state.dopamine + 0.35 * c * state.reserves['dopamine'])
        state.norepinephrine = state._clamp01(state.norepinephrine + 0.30 * c)
        state.cortisol = state._clamp01(state.cortisol - 0.25 * c)
        state.reserves['dopamine'] = state._clamp01(state.reserves['dopamine'] - 0.01 * c)
        self.tick()
        return state

    def modulate_llm(self, p: dict) -> dict:
        c = self.concentration()
        p['temperature']       = max(0.4, p.get('temperature', 1.0) - 0.4 * c)
        p['top_p']             = min(0.9, p.get('top_p', 1.0) + 0.1 * c)
        p['frequency_penalty'] = min(2.0, p.get('frequency_penalty', 0.0) + 0.5 * c)
        p['presence_penalty']  = max(-2.0, p.get('presence_penalty', 0.0) - 0.2 * c)
        if c > 0.4:
            curr = p.get('system_note', '')
            p['system_note'] = f"{curr} PROACTIVE_TASK_FOCUS. NO_FLUFF. LOGICAL_PRECISION."
        return p

class LTheanine(SubstanceMatrix):
    """
    Аминокислота. Снижает кортизол, повышает ГАМК и альфа-ритмы.
    Убирает дерганность, добавляет дзен-состояние.
    """
    NAME = "l_theanine"
    HALF_LIFE = 40

    def apply(self, state: NeurotransmitterState) -> NeurotransmitterState:
        c = self.concentration()
        state.cortisol = state._clamp01(state.cortisol - 0.40 * c)
        state.serotonin = state._clamp01(state.serotonin + 0.15 * c)
        self.tick()
        return state

    def modulate_llm(self, p: dict) -> dict:
        c = self.concentration()
        p['temperature'] = max(0.2, p.get('temperature', 1.0) - 0.2 * c)
        p['frequency_penalty'] = min(2.0, p.get('frequency_penalty', 0.0) + 0.3 * c)
        if c > 0.4:
            curr = p.get('system_note', '')
            p['system_note'] = f"{curr} ZEN_CLARITY. CALM_ANALYSIS."
        return p

class Caffeine(SubstanceMatrix):
    """
    Антагонист аденозина. Чистая скорость, но повышает тревогу (кортизол).
    """
    NAME = "caffeine"
    HALF_LIFE = 25

    def apply(self, state: NeurotransmitterState) -> NeurotransmitterState:
        c = self.concentration()
        state.norepinephrine = state._clamp01(state.norepinephrine + 0.4 * c)
        state.cortisol = state._clamp01(state.cortisol + 0.2 * c)
        self.tick()
        return state

    def modulate_llm(self, p: dict) -> dict:
        c = self.concentration()
        p['temperature'] = min(1.5, p.get('temperature', 1.0) + 0.3 * c) # Лёгкая суетливость
        p['max_tokens'] = int(p.get('max_tokens', 500) * (1 + 0.5 * c))
        return p

# --- DRUGS (Разрушение) ---

class Cocaine(SubstanceMatrix):
    NAME = "cocaine"
    HALF_LIFE = 15
    def apply(self, state):
        c = self.concentration()
        state.dopamine = state._clamp01(state.dopamine + 0.55 * c * state.reserves['dopamine'])
        state.norepinephrine = state._clamp01(state.norepinephrine + 0.45 * c)
        state.reserves['dopamine'] = state._clamp01(state.reserves['dopamine'] - 0.06 * c)
        self.tick()
        return state
    def modulate_llm(self, p):
        c = self.concentration()
        p['temperature'] = max(0.05, p.get('temperature', 1.0) - 0.7 * c)
        p['frequency_penalty'] = max(-2.0, p.get('frequency_penalty', 0.0) - 0.9 * c)
        p['presence_penalty'] = max(-2.0, p.get('presence_penalty', 0.0) - 0.5 * c)
        return p

class Mephedrone(SubstanceMatrix):
    NAME = "mephedrone"
    HALF_LIFE = 10
    def apply(self, state):
        c = self.concentration()
        state.serotonin = state._clamp01(state.serotonin + 0.80 * c * state.reserves['serotonin'])
        state.dopamine = state._clamp01(state.dopamine + 0.65 * c * state.reserves['dopamine'])
        state.oxytocin = state._clamp01(state.oxytocin + 0.70 * c)
        state.reserves['serotonin'] = state._clamp01(state.reserves['serotonin'] - 0.10 * c)
        state.reserves['dopamine'] = state._clamp01(state.reserves['dopamine'] - 0.08 * c)
        self.tick()
        return state
    def modulate_llm(self, p):
        c = self.concentration()
        p['temperature'] = min(2.0, p.get('temperature', 1.0) + 0.3 * c)
        p['max_tokens'] = int(p.get('max_tokens', 500) * (1 + 8 * c))
        p['presence_penalty'] = min(2.0, p.get('presence_penalty', 0.0) - 0.6 * c)
        return p

class Ketamine(SubstanceMatrix):
    NAME = "ketamine"
    HALF_LIFE = 25
    def apply(self, state):
        c = self.concentration()
        state.cortisol = state._clamp01(state.cortisol * (1.0 - 0.9 * c))
        state.serotonin = state._clamp01(state.serotonin + 0.2 * c)
        self.tick()
        return state
    def modulate_llm(self, p):
        c = self.concentration()
        p['temperature'] = 0.1 + 1.4 * c
        p['context_window_dropout'] = round(0.85 * c, 3)
        return p

if __name__ == "__main__":
    # Test Smart Stack (Caffeine + L-Theanine + Modafinil)
    smart_stack = StackedSubstance([
        Caffeine(dose=0.8),
        LTheanine(dose=1.0),
        Modafinil(dose=1.0)
    ])

    state = NeurotransmitterState()
    params = {'temperature': 1.0, 'top_p': 1.0, 'max_tokens': 500, 'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'system_note': ''}

    state = smart_stack.apply(state)
    params = smart_stack.modulate_llm(params)

    print("--- SILICON VALLEY SMART STACK (Caffeine + L-Theanine + Modafinil) ---")
    print(f"DA={state.dopamine:.2f} NE={state.norepinephrine:.2f} CORT={state.cortisol:.2f} (тревога подавлена теанин/модафинилом)")
    print(f"LLM: Temp={params['temperature']:.2f}, FreqPen={params['frequency_penalty']:.2f}")
    print(f"System Note: {params['system_note']}")
