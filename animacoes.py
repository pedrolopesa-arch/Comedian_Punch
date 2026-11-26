import os
import pygame

# Módulo de carregamento e gerenciamento de animações por frames (PNGs com alpha)
# Mantém suporte aos sprites procedurais existentes como fallback seguro.

_CACHE_IMAGENS = {}
_CACHE_ANIMACOES = {}
_CACHE_RETRATOS = {}

def carregar_imagem(caminho):
    """Carrega uma imagem com convert_alpha() usando cache."""
    if caminho not in _CACHE_IMAGENS:
        if os.path.exists(caminho):
            try:
                # Se pygame.display estiver inicializado, convert_alpha(); caso contrário, load simples
                surf = pygame.image.load(caminho)
                if pygame.display.get_surface() is not None:
                    surf = surf.convert_alpha()
                _CACHE_IMAGENS[caminho] = surf
            except Exception:
                _CACHE_IMAGENS[caminho] = None
        else:
            _CACHE_IMAGENS[caminho] = None
    return _CACHE_IMAGENS[caminho]


def criar_silhueta_branca(superficie):
    """Gera uma silhueta totalmente branca preservando a máscara alfa para feedback de dano."""
    if superficie is None:
        return None
    w, h = superficie.get_size()
    surf_branca = pygame.Surface((w, h), pygame.SRCALPHA)
    mascara = pygame.mask.from_surface(superficie)
    for x in range(w):
        for y in range(h):
            if mascara.get_at((x, y)):
                surf_branca.set_at((x, y), (255, 255, 255, 240))
    return surf_branca


class AnimacaoSequencia:
    """Gerencia a reprodução de uma sequência de frames com velocidade individual e controle de loop."""
    def __init__(self, lista_superficies, fps=10.0, loop=True):
        self.frames_normais = [s for s in lista_superficies if s is not None]
        self.frames_flash = [criar_silhueta_branca(s) for s in self.frames_normais]
        self.fps = fps
        self.duracao_frame = 1.0 / max(0.1, fps)
        self.loop = loop
        self.tempo_acumulado = 0.0
        self.indice_atual = 0
        self.finalizada = False

    def resetar(self):
        self.tempo_acumulado = 0.0
        self.indice_atual = 0
        self.finalizada = False

    def atualizar(self, dt):
        if not self.frames_normais:
            return
        if self.finalizada and not self.loop:
            return

        self.tempo_acumulado += dt
        if self.tempo_acumulado >= self.duracao_frame:
            passos = int(self.tempo_acumulado // self.duracao_frame)
            self.tempo_acumulado %= self.duracao_frame
            self.indice_atual += passos

            if self.indice_atual >= len(self.frames_normais):
                if self.loop:
                    self.indice_atual %= len(self.frames_normais)
                else:
                    self.indice_atual = len(self.frames_normais) - 1
                    self.finalizada = True

    def obter_frame(self, flash=False):
        if not self.frames_normais:
            return None
        idx = min(self.indice_atual, len(self.frames_normais) - 1)
        if flash and idx < len(self.frames_flash) and self.frames_flash[idx]:
            return self.frames_flash[idx]
        return self.frames_normais[idx]


# -------------------------------------------------------------------------
# CARREGAMENTO DOS SPRITES DO JOGADOR
# -------------------------------------------------------------------------
def carregar_sprites_jogador(escala=2.2):
    """Carrega todos os conjuntos de quadros do jogador mantendo proporções originais."""
    chaves_pastas = {
        "agachar": "assets/jogador/agachar",
        "dano": "assets/jogador/dano",
        "esquiva_direita": "assets/jogador/esquiva direita",
        "esquiva_esquerda": "assets/jogador/esquiva pra esquerda",
        "guarda": "assets/jogador/guarda",
        "pulo": "assets/jogador/pulo",
        "queda": "assets/jogador/queda",
        "soco_alto": "assets/jogador/soco alto",
        "soco_meio": "assets/jogador/soco meio",
    }

    # Velocidades individuais (FPS) para animações suaves
    fps_config = {
        "agachar": 12.0,
        "dano": 14.0,
        "esquiva_direita": 14.0,
        "esquiva_esquerda": 14.0,
        "guarda": 8.0,  # Idle/espera com respiração/guarda
        "pulo": 12.0,
        "queda": 10.0,
        "soco_alto": 16.0,
        "soco_meio": 16.0,
    }

    animacoes = {}
    for acao, pasta in chaves_pastas.items():
        frames = []
        if os.path.exists(pasta):
            arquivos = sorted([f for f in os.listdir(pasta) if f.lower().endswith('.png')])
            for arq in arquivos:
                caminho = os.path.join(pasta, arq)
                img = carregar_imagem(caminho)
                if img:
                    w = int(img.get_width() * escala)
                    h = int(img.get_height() * escala)
                    img_esc = pygame.transform.scale(img, (w, h))
                    frames.append(img_esc)

        if frames:
            loop = (acao in ("guarda", "idle"))
            animacoes[acao] = AnimacaoSequencia(frames, fps=fps_config.get(acao, 12.0), loop=loop)

    return animacoes


# -------------------------------------------------------------------------
# CARREGAMENTO DOS SPRITES DOS OPONENTES
# -------------------------------------------------------------------------
def carregar_sprites_porchat(escala=2.1):
    """Carrega animações reais de Seu Porchat a partir de assets/Porchat Sprite."""
    pastas = {
        "gancho_direito": ("assets/Porchat Sprite/sprites_gancho_7", 12.0, False),
        "gancho_esquerdo": ("assets/Porchat Sprite/sprites_gancho_esquerda", 12.0, False),
        "soco": ("assets/Porchat Sprite/sprites_soco_8", 14.0, False),
        "taunt": ("assets/Porchat Sprite/sprites_taunt_7", 10.0, True),
    }
    animacoes = {}
    for acao, (pasta, fps, loop) in pastas.items():
        frames = []
        if os.path.exists(pasta):
            for arq in sorted(os.listdir(pasta)):
                if arq.lower().endswith('.png'):
                    img = carregar_imagem(os.path.join(pasta, arq))
                    if img:
                        w = int(img.get_width() * escala)
                        h = int(img.get_height() * escala)
                        frames.append(pygame.transform.scale(img, (w, h)))
        if frames:
            animacoes[acao] = AnimacaoSequencia(frames, fps=fps, loop=loop)

    # Guarda neutra durante a luta (espera/idle) usando a postura de combate erguida (soco_01 e soco_02)
    # NÃO usa taunt durante a luta!
    pasta_soco = "assets/Porchat Sprite/sprites_soco_8"
    if os.path.exists(pasta_soco):
        frames_espera = []
        for arq in ["soco_01.png", "soco_02.png", "soco_01.png"]:
            c = os.path.join(pasta_soco, arq)
            img = carregar_imagem(c)
            if img:
                w = int(img.get_width() * escala)
                h = int(img.get_height() * escala)
                frames_espera.append(pygame.transform.scale(img, (w, h)))
        if frames_espera:
            animacoes["espera"] = AnimacaoSequencia(frames_espera, fps=3.5, loop=True)

    return animacoes


def carregar_sprites_danilo(escala=1.0):
    """Carrega animações de Mestre Gentili a partir de assets/danilo sprite."""
    animacoes = {}

    # 1. Grade 20: ganchos, soco baixo, soco alto, taunt
    pasta_grade = "assets/danilo sprite/sprites_grade_20"
    grupos_grade = {
        "gancho_direito": (["linha1_gancho_dir_01.png", "linha1_gancho_dir_02.png", "linha1_gancho_dir_03.png", "linha1_gancho_dir_04.png"], 12.0, False),
        "gancho_esquerdo": (["linha2_gancho_esq_01.png", "linha2_gancho_esq_02.png", "linha2_gancho_esq_03.png", "linha2_gancho_esq_04.png"], 12.0, False),
        "soco_baixo": (["linha4_soco_baixo_01.png", "linha4_soco_baixo_02.png", "linha4_soco_baixo_03.png", "linha4_soco_baixo_04.png"], 12.0, False),
        "taunt": (["linha5_taunt_01.png", "linha5_taunt_02.png", "linha5_taunt_03.png", "linha5_taunt_04.png"], 8.0, True),
        "espera": (["linha1_gancho_dir_01.png", "linha2_gancho_esq_01.png"], 3.0, True),
        "soco_alto": (["soco_alto_01.png", "soco_alto_02.png", "soco_alto_03.png", "soco_alto_04.png"], 12.0, False),
    }
    for acao, (arquivos, fps, loop) in grupos_grade.items():
        frames = []
        for arq in arquivos:
            c = os.path.join(pasta_grade, arq)
            img = carregar_imagem(c)
            if img:
                w = int(img.get_width() * escala)
                h = int(img.get_height() * escala)
                frames.append(pygame.transform.scale(img, (w, h)))
        if frames:
            animacoes[acao] = AnimacaoSequencia(frames, fps=fps, loop=loop)

    # 2. Queda
    pasta_queda = "assets/danilo sprite/sprites_queda_7"
    if os.path.exists(pasta_queda):
        frames_q = []
        for arq in sorted(os.listdir(pasta_queda)):
            if arq.lower().endswith('.png'):
                img = carregar_imagem(os.path.join(pasta_queda, arq))
                if img:
                    w = int(img.get_width() * escala)
                    h = int(img.get_height() * escala)
                    frames_q.append(pygame.transform.scale(img, (w, h)))
        if frames_q:
            animacoes["queda"] = AnimacaoSequencia(frames_q, fps=9.0, loop=False)

    # 3. Reação / Dano / Tontura
    pasta_reac = "assets/danilo sprite/sprites_reacao_6"
    if os.path.exists(pasta_reac):
        frames_r = []
        for arq in sorted(os.listdir(pasta_reac)):
            if arq.lower().endswith('.png'):
                img = carregar_imagem(os.path.join(pasta_reac, arq))
                if img:
                    w = int(img.get_width() * escala)
                    h = int(img.get_height() * escala)
                    frames_r.append(pygame.transform.scale(img, (w, h)))
        if frames_r:
            animacoes["dano"] = AnimacaoSequencia(frames_r, fps=12.0, loop=False)
            animacoes["recuperacao"] = AnimacaoSequencia(frames_r, fps=7.0, loop=True)

    return animacoes


def carregar_sprites_whind(escala=1.0):
    """Carrega animações de Rei Whind a partir de assets/wind sprites atualizado."""
    folder = "assets/wind sprites atualizado"
    animacoes = {}

    # Mapeamento das 6 linhas de 4 colunas
    # Linha 1 = Gancho Direito, Linha 2 = Gancho Esquerdo, Linha 3 = Soco Alto,
    # Linha 4 = Queda, Linha 5 = Soco Baixo, Linha 6 = Taunt exclusivo
    mapeamento_linhas = {
        "gancho_direito": (1, 12.0, False),  # Linha 1
        "gancho_esquerdo": (2, 12.0, False), # Linha 2
        "soco_alto": (3, 12.0, False),       # Linha 3
        "queda": (4, 9.0, False),            # Linha 4 (tombo ao chão)
        "soco_baixo": (5, 12.0, False),      # Linha 5
        "taunt": (6, 8.0, True),             # Linha 6 (pose com holofote/provocação)
    }

    for acao, (lin, fps, loop) in mapeamento_linhas.items():
        frames = []
        for col in range(1, 5):
            idx = (lin - 1) * 4 + col
            nome_arq = f"sprite_{idx:02d}_L{lin}_C{col}.png"
            caminho = os.path.join(folder, nome_arq)
            img = carregar_imagem(caminho)
            if img:
                w = int(img.get_width() * escala)
                h = int(img.get_height() * escala)
                frames.append(pygame.transform.scale(img, (w, h)))
        if frames:
            animacoes[acao] = AnimacaoSequencia(frames, fps=fps, loop=loop)

    # Guarda neutra durante a luta (espera/idle) usando a postura inicial de combate (L1_C1 e L2_C1)
    frames_w_espera = []
    for nome_arq in ["sprite_01_L1_C1.png", "sprite_05_L2_C1.png"]:
        c = os.path.join(folder, nome_arq)
        img = carregar_imagem(c)
        if img:
            w = int(img.get_width() * escala)
            h = int(img.get_height() * escala)
            frames_w_espera.append(pygame.transform.scale(img, (w, h)))
    if frames_w_espera:
        animacoes["espera"] = AnimacaoSequencia(frames_w_espera, fps=3.0, loop=True)

    # Reação / Dano / Tontura (sprites_lutador_amarelo_6)
    pasta_amarelo = os.path.join(folder, "sprites_lutador_amarelo_6")
    if not os.path.exists(pasta_amarelo):
        pasta_amarelo = "assets/sprite whin/sprites_lutador_amarelo_6"

    if os.path.exists(pasta_amarelo):
        frames_amarelo = []
        for arq in sorted(os.listdir(pasta_amarelo)):
            if arq.lower().endswith('.png'):
                img = carregar_imagem(os.path.join(pasta_amarelo, arq))
                if img:
                    w = int(img.get_width() * escala * 0.72)
                    h = int(img.get_height() * escala * 0.72)
                    frames_amarelo.append(pygame.transform.scale(img, (w, h)))
        if frames_amarelo:
            animacoes["dano"] = AnimacaoSequencia(frames_amarelo, fps=12.0, loop=False)
            animacoes["recuperacao"] = AnimacaoSequencia(frames_amarelo, fps=7.0, loop=True)

    return animacoes


# -------------------------------------------------------------------------
# GERENCIADOR GLOBAL DE RETRATOS DOS ADVERSÁRIOS
# -------------------------------------------------------------------------
def obter_caminho_retrato(nome_lutador):
    """Mapeamento exclusivo e organizado de cada oponente ao seu respectivo retrato."""
    if "Porchat" in nome_lutador:
        return "assets/retrato sprite/3c025215-21d9-4d03-ae98-d9c539cf1d77.png"
    elif "Gentili" in nome_lutador:
        return "assets/retrato sprite/Retrato de Boxeador Pixel-Art Retro.png"
    elif "Whind" in nome_lutador:
        return "assets/retrato sprite/4b714241-acd2-4e56-be9a-56bdf5c3a481.png"
    return None


def carregar_retrato_lutador(nome_lutador, largura_alvo=380, altura_alvo=440):
    """Carrega e escala o retrato mantendo a proporção original sem distorção."""
    chave = (nome_lutador, largura_alvo, altura_alvo)
    if chave in _CACHE_RETRATOS:
        return _CACHE_RETRATOS[chave]

    caminho = obter_caminho_retrato(nome_lutador)
    if caminho and os.path.exists(caminho):
        try:
            img = pygame.image.load(caminho)
            if pygame.display.get_surface() is not None:
                img = img.convert_alpha()
            w, h = img.get_size()
            proporcao = min(largura_alvo / w, altura_alvo / h)
            novo_w = max(1, int(w * proporcao))
            novo_h = max(1, int(h * proporcao))
            surf_escalada = pygame.transform.smoothscale(img, (novo_w, novo_h))
            _CACHE_RETRATOS[chave] = surf_escalada
            return surf_escalada
        except Exception:
            pass

    _CACHE_RETRATOS[chave] = None
    return None
