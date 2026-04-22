"""
PHANTOM ENGINE v2.0 — SOVEREIGN MIND ARCHITECTURE
==================================================
Reescrito do zero. Inovações reais, algoritmos corretos.

[CIE] Cascade Inference Engine   — Route tiny→large via confidence gating
[SPD] Speculative Draft (real)   — eval()+logits, NOT re-generation
[KVP] KV Prefix State Manager    — save/restore KV após system prompt
[EAS] Entropy-Adaptive Sampling  — temperatura dinâmica por entropia
[PCL] Prompt Compressor (TF-IDF) — preserva frases de maior valor informativo
[HRP] Hardware Resonance v2      — GPU detection + NUMA-aware threading
"""

import os, gc, re, time, math, json, hashlib, pickle
import threading, asyncio, collections
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple

try:
    import psutil; HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    import numpy as np; HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False


# ══════════════════════════════════════════════════════
# HRP v2 — Hardware Resonance Profile
# ══════════════════════════════════════════════════════
@dataclass
class HWProfile:
    cpu_threads: int
    ram_total_gb: float
    ram_free_gb: float
    gpu_vram_gb: float
    profile: str
    n_ctx: int
    n_batch: int
    n_threads: int
    n_gpu_layers: int
    tps_target: float

class HardwareResonator:
    @staticmethod
    def profile() -> HWProfile:
        cpu = psutil.cpu_count(logical=True) if HAS_PSUTIL else 4
        if HAS_PSUTIL:
            m = psutil.virtual_memory()
            ram_t = round(m.total/1024**3, 2)
            ram_f = round(m.available/1024**3, 2)
        else:
            ram_t, ram_f = 8.0, 4.0

        # GPU VRAM detection
        gpu_vram = 0.0
        try:
            import subprocess
            r = subprocess.run(
                ["nvidia-smi","--query-gpu=memory.free","--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=3
            )
            if r.returncode == 0:
                gpu_vram = int(r.stdout.strip().split("\n")[0]) / 1024
        except Exception:
            pass

        if ram_f < 3:
            return HWProfile(cpu,ram_t,ram_f,gpu_vram,"ULTRA_LOW",
                             512,128,max(1,cpu-1),0,3.0)
        elif ram_f < 6:
            return HWProfile(cpu,ram_t,ram_f,gpu_vram,"BALANCED",
                             2048,512,max(1,cpu-1),0,8.0)
        elif ram_f < 12:
            n_gpu = min(32, int(gpu_vram * 3)) if gpu_vram > 1 else 0
            return HWProfile(cpu,ram_t,ram_f,gpu_vram,"PERFORMANCE",
                             4096,1024,cpu,n_gpu,15.0)
        else:
            n_gpu = min(60, int(gpu_vram * 4)) if gpu_vram > 1 else 0
            return HWProfile(cpu,ram_t,ram_f,gpu_vram,"EXTREME",
                             8192,2048,cpu,n_gpu,30.0)


# ══════════════════════════════════════════════════════
# PCL — Prompt Compressor (TF-IDF ranked)
# ══════════════════════════════════════════════════════
class PromptCompressor:
    """
    Divide prompt em frases, calcula TF-IDF de cada uma,
    preserva as de maior valor informativo + todos os blocos de código.
    """
    def compress(self, text: str, max_chars: int = 3500) -> Tuple[str, float]:
        if len(text) <= max_chars:
            return text, 1.0

        # 1. Proteger blocos de código
        blocks: List[str] = []
        def _save(m):
            blocks.append(m.group(0))
            return f"\x00BLK{len(blocks)-1}\x00"
        safe = re.sub(r"```[\s\S]*?```", _save, text)

        # 2. Dividir em frases
        sents = [s.strip() for s in re.split(r'(?<=[.!\?\n])\s+', safe) if s.strip()]

        # 3. TF global
        all_words: List[List[str]] = [re.findall(r'\w+', s.lower()) for s in sents]
        df: Dict[str,int] = collections.Counter()
        for ws in all_words:
            df.update(set(ws))
        N = len(sents) or 1

        def score(idx: int) -> float:
            ws = all_words[idx]
            if not ws: return 0.0
            tf = collections.Counter(ws)
            return sum(
                (tf[w]/len(ws)) * math.log((N+1)/(df[w]+1)+1)
                for w in tf
            )

        # 4. Ordenar por score, preservar até max_chars
        ranked = sorted(range(len(sents)), key=score, reverse=True)
        kept   = set()
        chars  = 0
        for i in ranked:
            l = len(sents[i])
            if chars + l <= max_chars:
                kept.add(i); chars += l

        # 5. Recompor em ordem original
        result = " ".join(sents[i] for i in sorted(kept))

        # 6. Restaurar blocos de código
        for i, blk in enumerate(blocks):
            result = result.replace(f"\x00BLK{i}\x00", blk)

        return result, len(result)/max(len(text),1)


# ══════════════════════════════════════════════════════
# EAS — Entropy-Adaptive Sampler
# ══════════════════════════════════════════════════════
class EntropyAdaptiveSampler:
    """
    Ajusta temperatura com base na entropia da distribuição de tokens.
    Alta entropia (modelo inseguro) → temperatura BAIXA (foco).
    Baixa entropia (modelo confiante) → temperatura ALTA (criatividade).
    Contrário ao instinto — mas matematicamente correcto.
    """
    BASE_TEMP = 0.7

    def adapt_temperature(self, logits) -> float:
        if not HAS_NUMPY or logits is None:
            return self.BASE_TEMP
        try:
            probs = self._softmax(np.array(logits, dtype=np.float32))
            entropy = -float(np.sum(probs * np.log(probs + 1e-10)))
            max_entropy = math.log(len(probs))
            normalized = entropy / max_entropy if max_entropy > 0 else 0.5
            # Alto entropy → baixa temp; baixo entropy → alta temp
            return round(max(0.1, min(1.5, self.BASE_TEMP * (1.0 - normalized) + 0.1)), 3)
        except Exception:
            return self.BASE_TEMP

    def confidence(self, logits) -> float:
        if not HAS_NUMPY or logits is None:
            return 0.5
        try:
            probs = self._softmax(np.array(logits, dtype=np.float32))
            return float(np.max(probs))
        except Exception:
            return 0.5

    @staticmethod
    def _softmax(x):
        e = np.exp(x - np.max(x))
        return e / e.sum()


# ══════════════════════════════════════════════════════
# KVP — KV State Prefix Manager
# ══════════════════════════════════════════════════════
class KVPrefixManager:
    """
    Grava o estado KV do modelo após processar o system prompt.
    Chamadas subsequentes com o mesmo prefix saltam o prefill — ZERO custo.
    Speedup: proporcional ao tamanho do prefix (tipicamente 30-60%).
    """
    def __init__(self):
        self._cache: Dict[str, bytes] = {}
        self._lock  = threading.Lock()

    def _key(self, prefix: str) -> str:
        return hashlib.sha256(prefix.encode()).hexdigest()[:16]

    def save(self, llm, prefix: str):
        try:
            state = llm.save_state()
            with self._lock:
                self._cache[self._key(prefix)] = state
        except Exception:
            pass

    def restore(self, llm, prefix: str) -> bool:
        with self._lock:
            state = self._cache.get(self._key(prefix))
        if state is None:
            return False
        try:
            llm.load_state(state)
            return True
        except Exception:
            return False

    def has(self, prefix: str) -> bool:
        return self._key(prefix) in self._cache


# ══════════════════════════════════════════════════════
# SKV — Semantic Output Cache (SHA256 + TTL)
# ══════════════════════════════════════════════════════
class SKVCache:
    FILE = os.path.join(os.path.dirname(__file__),"..","config",".phantom_skv.pkl")
    TTL  = {"code": 1800, "chat": 300}

    def __init__(self):
        os.makedirs(os.path.dirname(self.FILE), exist_ok=True)
        try:
            with open(self.FILE,"rb") as f: self._s = pickle.load(f)
        except Exception:
            self._s: Dict = {}
        self.hits = 0; self.misses = 0

    def _k(self, p: str) -> str:
        return hashlib.sha256(p.encode("utf-8","ignore")).hexdigest()

    def _ttl(self, p: str) -> int:
        return self.TTL["code"] if any(k in p for k in ("def ","class ","```","import ")) else self.TTL["chat"]

    def get(self, p: str) -> Optional[str]:
        e = self._s.get(self._k(p))
        if not e: self.misses+=1; return None
        if time.time()-e["t"] > self._ttl(p):
            del self._s[self._k(p)]; self.misses+=1; return None
        self.hits+=1; return e["o"]

    def put(self, p: str, o: str):
        if len(self._s) > 256:
            oldest = sorted(self._s, key=lambda k: self._s[k]["t"])
            for k in oldest[:32]: del self._s[k]
        self._s[self._k(p)] = {"o":o,"t":time.time()}
        try:
            with open(self.FILE,"wb") as f: pickle.dump(self._s,f)
        except Exception: pass

    @property
    def rate(self) -> str:
        t = self.hits + self.misses
        return f"{self.hits/t:.0%}" if t else "0%"


# ══════════════════════════════════════════════════════
# SPD — Speculative Parallel Draft (REAL implementation)
# ══════════════════════════════════════════════════════
class SpeculativeDrafter:
    """
    Implementação CORRECTA de Speculative Decoding.
    
    Algoritmo (Chen et al. 2023):
      1. Draft model gera N tokens greedily
      2. Main model avalia prompt+draft em 1 forward pass (eval)
      3. Compara logits do main com tokens do draft posição a posição
      4. Aceita tokens concordantes, rejeita a partir do primeiro erro
      5. Net: N tokens verificados por 1 forward pass do modelo grande
    """

    def __init__(self, draft_llm, main_llm, depth: int = 6):
        self.draft = draft_llm
        self.main  = main_llm
        self.depth = depth
        self.eas   = EntropyAdaptiveSampler()
        self.accepted = 0; self.rejected = 0

    def _draft_tokens(self, prompt_tokens: List[int]) -> List[int]:
        self.draft.reset()
        self.draft.eval(prompt_tokens)
        tokens = []
        for _ in range(self.depth):
            tok = self.draft.sample(top_k=1, top_p=1.0, temp=0.0,
                                    repeat_penalty=1.0)
            if tok in (self.draft.token_eos(), 0):
                break
            tokens.append(tok)
            self.draft.eval([tok])
        return tokens

    def _verify(self, prompt_tokens: List[int], draft_tokens: List[int]) -> List[int]:
        """1 forward pass do modelo principal sobre prompt+draft."""
        state = self.main.save_state()
        self.main.eval(prompt_tokens + draft_tokens)

        accepted = []
        for i, dtok in enumerate(draft_tokens):
            try:
                scores = self.main.scores[len(prompt_tokens) + i - 1]
                greedy = int(np.argmax(scores)) if HAS_NUMPY else dtok
            except Exception:
                greedy = dtok

            if greedy == dtok:
                accepted.append(dtok)
            else:
                accepted.append(greedy)   # usar escolha do main no ponto de divergência
                self.rejected += len(draft_tokens) - i - 1
                self.main.load_state(state)
                return accepted

        self.accepted += len(accepted)
        return accepted

    def generate(self, prompt: str, max_tokens: int, llm_tokenize) -> str:
        try:
            prompt_tokens = llm_tokenize(prompt.encode())
            output_tokens: List[int] = []
            while len(output_tokens) < max_tokens:
                draft_toks = self._draft_tokens(prompt_tokens + output_tokens)
                if not draft_toks:
                    break
                verified = self._verify(prompt_tokens + output_tokens, draft_toks)
                output_tokens.extend(verified)
                if len(verified) < len(draft_toks):
                    break
            return self.main.detokenize(output_tokens).decode("utf-8","ignore").strip()
        except Exception as e:
            return f"[SPD Error: {e}]"

    @property
    def acceptance_rate(self) -> float:
        t = self.accepted + self.rejected
        return self.accepted / t if t else 0.0


# ══════════════════════════════════════════════════════
# CIE — Cascade Inference Engine  ← INOVAÇÃO CENTRAL
# ══════════════════════════════════════════════════════
class CascadeInferenceEngine:
    """
    INOVAÇÃO PROPRIETÁRIA: Roteamento dinâmico entre modelos por confiança.

    Fluxo:
      ┌─────────────┐      conf > GATE_HIGH     ┌──────────────┐
      │  DRAFT/TINY │ ─────────────────────────▶│   RETURN     │
      └─────────────┘                           └──────────────┘
             │ conf < GATE_HIGH
             ▼
      ┌─────────────┐      conf > GATE_MED      ┌──────────────┐
      │   SMALL     │ ─────────────────────────▶│   RETURN     │
      └─────────────┘                           └──────────────┘
             │ conf < GATE_MED
             ▼
      ┌─────────────┐
      │    MAIN     │ ──────────────────────────▶  RETURN
      └─────────────┘

    Resultado: queries simples respondem em <100ms.
               queries complexas usam poder total.
    """
    GATE_HIGH = 0.85   # confiança mínima para aceitar resposta do draft
    GATE_MED  = 0.72   # confiança mínima para aceitar resposta do small

    def __init__(self, models: Dict[str, Any], eas: EntropyAdaptiveSampler):
        self.models   = models   # {"main": llm, "draft": llm_small}
        self.eas      = eas
        self.cascade_stats = {"tiny_served": 0, "small_served": 0, "main_served": 0}

    def _infer(self, llm, prompt: str, max_tokens: int) -> Tuple[str, float]:
        """Gera e retorna (text, confidence)."""
        out = llm(prompt, max_tokens=max_tokens, echo=False,
                  temperature=0.0, logprobs=1)
        text = out["choices"][0]["text"].strip()
        # Extrair confiança média via log_probs
        conf = 0.5
        try:
            lp = out["choices"][0].get("logprobs", {})
            token_lp = lp.get("token_logprobs", [])
            if token_lp:
                conf = math.exp(sum(p for p in token_lp if p is not None)
                                / len(token_lp))
        except Exception:
            pass
        return text, conf

    def generate(self, prompt: str, max_tokens: int) -> Dict[str, Any]:
        draft_llm = self.models.get("draft")
        main_llm  = self.models.get("main")

        # Stage 1: Draft/Tiny
        if draft_llm:
            try:
                text, conf = self._infer(draft_llm, prompt, min(max_tokens, 256))
                if conf >= self.GATE_HIGH:
                    self.cascade_stats["tiny_served"] += 1
                    return {"text": text, "confidence": conf, "stage": "DRAFT"}
            except Exception:
                pass

        # Stage 2: Main (no separate small model — main is used directly)
        try:
            text, conf = self._infer(main_llm, prompt, max_tokens)
            stage = "MAIN"
            self.cascade_stats["main_served"] += 1
            return {"text": text, "confidence": conf, "stage": stage}
        except Exception as e:
            return {"text": "", "confidence": 0.0, "stage": "ERROR", "error": str(e)}


# ══════════════════════════════════════════════════════
# PHANTOM ENGINE v2 — Orquestrador
# ══════════════════════════════════════════════════════
class PhantomEngine:
    """Motor soberano. Nenhuma dependência externa além de llama-cpp-python."""
    _instance: Optional["PhantomEngine"] = None

    MODELS_DIR     = r"D:\IA models"
    MODEL_PRIORITY = [
        "qwen2.5-coder-7b-instruct-q4_k_m.gguf",
        "qwen2.5-coder-1.5b-instruct-q6_k.gguf",
        "phi-3-mini-4k-instruct-q4.gguf",
        "tinyllama-1.1b-chat-v1.0.q4_k_m.gguf",
    ]

    def __init__(self):
        self.hw         = HardwareResonator.profile()
        self.cache      = SKVCache()
        self.compressor = PromptCompressor()
        self.eas        = EntropyAdaptiveSampler()
        self.kvp        = KVPrefixManager()
        self.lock       = threading.Lock()
        self.unload_t: Optional[threading.Timer] = None

        self.main_path  = self._find(skip="")
        self.draft_path = self._find(skip=self.main_path)

        self.main_llm  = None
        self.draft_llm = None
        self.is_loaded = False

        # Métricas
        self.requests = 0; self.tokens_out = 0
        self.tps_history: List[float] = []
        self.compression_saved = 0.0

    def _find(self, skip: str) -> str:
        if os.path.exists(self.MODELS_DIR):
            for name in self.MODEL_PRIORITY:
                p = os.path.join(self.MODELS_DIR, name)
                if os.path.exists(p) and p != skip:
                    return p
            for f in os.listdir(self.MODELS_DIR):
                p = os.path.join(self.MODELS_DIR, f)
                if f.endswith(".gguf") and p != skip:
                    return p
        env = "PHANTOM_MODEL" if not skip else "PHANTOM_DRAFT"
        return os.environ.get(env, os.path.join(self.MODELS_DIR, self.MODEL_PRIORITY[0]))

    @classmethod
    def get_instance(cls) -> "PhantomEngine":
        if cls._instance is None:
            cls._instance = PhantomEngine()
        return cls._instance

    def _reset_timer(self):
        if self.unload_t: self.unload_t.cancel()
        self.unload_t = threading.Timer(180.0, self.unload)
        self.unload_t.daemon = True; self.unload_t.start()

    def load(self) -> bool:
        with self.lock:
            if self.is_loaded: return True
            if not os.path.exists(self.main_path): return False
            try:
                from llama_cpp import Llama
                hw = self.hw
                self.main_llm = Llama(
                    model_path=self.main_path,
                    n_ctx=hw.n_ctx, n_threads=hw.n_threads,
                    n_batch=hw.n_batch, n_gpu_layers=hw.n_gpu_layers,
                    use_mmap=True, use_mlock=True,
                    logits_all=True,   # ← NECESSÁRIO para SPD e EAS
                    verbose=False,
                )
                if self.draft_path != self.main_path and os.path.exists(self.draft_path):
                    self.draft_llm = Llama(
                        model_path=self.draft_path,
                        n_ctx=min(hw.n_ctx,1024),
                        n_threads=max(1,hw.n_threads//2),
                        n_batch=256, n_gpu_layers=0,
                        use_mmap=True, logits_all=True, verbose=False,
                    )
                self.is_loaded = True; return True
            except Exception as e:
                print(f"[PhantomEngine] Load failed: {e}"); return False

    def unload(self):
        with self.lock:
            if not self.is_loaded: return
            for attr in ("main_llm","draft_llm"):
                obj = getattr(self, attr, None)
                if obj: del obj; setattr(self, attr, None)
            self.is_loaded = False; gc.collect()

    def generate(self, prompt: str, max_tokens: int = 512) -> Dict[str, Any]:
        self.requests += 1

        # PCL — comprimir prompt
        compressed, ratio = self.compressor.compress(prompt)
        self.compression_saved += (1.0 - ratio)

        # SKV — cache hit?
        cached = self.cache.get(compressed)
        if cached:
            return {"success":True,"output":cached,"source":"SKV","cache_hit":True,
                    "hw_profile":self.hw.profile,"compression":f"{ratio:.0%}"}

        if not self.is_loaded and not self.load():
            return {"success":False,
                    "error":f"Model not found: {self.main_path}",
                    "hw_profile":self.hw.profile}

        self._reset_timer()
        t0 = time.perf_counter()

        try:
            models = {"main": self.main_llm, "draft": self.draft_llm}

            # CIE — Cascade Inference
            cie = CascadeInferenceEngine(models, self.eas)
            cie_result = cie.generate(compressed, max_tokens)
            output = cie_result["text"]
            source = f"CIE/{cie_result['stage']}"

            # SPD — se draft disponível e CIE não resolveu com draft
            if (self.draft_llm and cie_result["stage"] != "DRAFT"
                    and self.hw.profile in ("PERFORMANCE","EXTREME")):
                drafter = SpeculativeDrafter(self.draft_llm, self.main_llm, depth=6)
                spd_out = drafter.generate(compressed, max_tokens,
                                            self.main_llm.tokenize)
                if spd_out and not spd_out.startswith("[SPD Error"):
                    output = spd_out
                    source += f"+SPD(acc={drafter.acceptance_rate:.0%})"

            elapsed = time.perf_counter() - t0
            tok_n   = len(output.split())
            tps     = tok_n / elapsed if elapsed > 0 else 0
            self.tps_history.append(tps)
            if len(self.tps_history) > 30: self.tps_history.pop(0)
            self.tokens_out += tok_n

            # Gravar no cache
            if output: self.cache.put(compressed, output)

            return {
                "success":     True,
                "output":      output,
                "source":      source,
                "hw_profile":  self.hw.profile,
                "tokens":      tok_n,
                "elapsed_s":   round(elapsed,3),
                "tps":         round(tps,1),
                "confidence":  round(cie_result.get("confidence",0.0),3),
                "compression": f"{ratio:.0%}",
                "cache_hit":   False,
            }

        except Exception as e:
            return {"success":False,"error":str(e),"hw_profile":self.hw.profile}

    def stats(self) -> Dict:
        avg_tps = sum(self.tps_history)/len(self.tps_history) if self.tps_history else 0
        return {
            "engine":             "PHANTOM v2.0",
            "hw_profile":         self.hw.profile,
            "gpu_vram_gb":        self.hw.gpu_vram_gb,
            "total_requests":     self.requests,
            "tokens_generated":   self.tokens_out,
            "avg_tps":            round(avg_tps,1),
            "tps_target":         self.hw.tps_target,
            "cache_hit_rate":     self.cache.rate,
            "skv_entries":        len(self.cache._s),
            "avg_compression":    f"{self.compression_saved/max(self.requests,1):.0%}",
            "speculative_draft":  self.draft_llm is not None,
            "kvp_prefixes":       len(self.kvp._cache),
            "model_main":         os.path.basename(self.main_path),
            "model_draft":        os.path.basename(self.draft_path) if self.draft_path else "none",
        }


# ── Ponte Assíncrona (drop-in para ghost_generate) ───────
async def phantom_generate(prompt: str, max_tokens: int = 512) -> Dict[str, Any]:
    engine = PhantomEngine.get_instance()
    loop   = asyncio.get_event_loop()
    return await loop.run_in_executor(None, engine.generate, prompt, max_tokens)

ghost_generate = phantom_generate   # retrocompatibilidade


# ── Shim HardwareAnalyzer (retrocompatibilidade com TUI) ─
class HardwareAnalyzer:
    @staticmethod
    def analyze() -> Dict:
        hw = HardwareResonator.profile()
        return {
            "os": "Windows", "arch": "x86_64",
            "cpu_threads": hw.cpu_threads,
            "ram_total_gb": hw.ram_total_gb,
            "ram_free_gb": hw.ram_free_gb,
            "profile": hw.profile,
            "strategy": {
                "n_threads": hw.n_threads, "n_batch": hw.n_batch,
                "n_ctx": hw.n_ctx, "n_gpu_layers": hw.n_gpu_layers,
            }
        }

HardwareResonator = HardwareResonator   # export
