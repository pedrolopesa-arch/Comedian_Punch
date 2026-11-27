import math
import random
import struct
import pygame

# Módulo de síntese sonora por código (ondas quadradas, ruído e FM chiptune)
# Não depende de nenhum arquivo de áudio externo.

TAXA_AMOSTRAGEM = 22050  # 22.05 kHz clássico chiptune


def gerar_amostras_pcm(lista_valores):
    """Converte lista de floats (-1.0 a 1.0) em bytes PCM 16-bit com clipping seguro."""
    amostras = bytearray()
    for v in lista_valores:
        v_clamp = max(-1.0, min(1.0, v))
        amostra_int = int(v_clamp * 32760)
        amostras.extend(struct.pack("<h", amostra_int))
    return bytes(amostras)


def sintetizar_onda_quadrada(freq, duracao, volume=0.5):
    """Gera tom em onda quadrada com decaimento linear suave."""
    total_amostras = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total_amostras):
        t = i / TAXA_AMOSTRAGEM
        envelope = 1.0 - (i / total_amostras)
        onda = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        valores.append(onda * volume * envelope)
    return valores


def sintetizar_soco_acerto():
    """Impacto encorpado e curto, com ruído discreto e ataque arredondado."""
    duracao = 0.18
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        env = math.exp(-t * 22.0) * min(1.0, t / 0.008)
        freq = 105.0 - (t * 260.0)
        seno = math.sin(2 * math.pi * max(38.0, freq) * t)
        ruido = random.uniform(-0.25, 0.25)
        valores.append((seno * 0.82 + ruido * 0.18) * env * 0.48)
    return gerar_amostras_pcm(valores)


def sintetizar_soco_ar():
    """Sopro suave de ar ao errar um golpe, sem ruído agressivo."""
    duracao = 0.16
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        # Curva de amplitude ascendente e depois descendente
        fase = i / total
        env = math.sin(math.pi * fase) ** 1.5
        ruido = random.uniform(-0.35, 0.35)
        tom = math.sin(2 * math.pi * (180.0 - 70.0 * fase) * t) * 0.35
        valores.append((ruido * 0.35 + tom) * env * 0.32)
    return gerar_amostras_pcm(valores)


def sintetizar_dano_jogador():
    """Impacto grave e macio para sinalizar dano sem estalo estridente."""
    duracao = 0.22
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        env = math.exp(-t * 16.0) * min(1.0, t / 0.006)
        freq = 125.0 - (t * 300.0)
        onda = math.sin(2 * math.pi * max(42.0, freq) * t)
        ruido = random.uniform(-0.18, 0.18)
        valores.append((onda * 0.85 + ruido * 0.15) * env * 0.46)
    return gerar_amostras_pcm(valores)


def sintetizar_bip_letra():
    """Bip curto e sutil para efeito máquina de escrever."""
    duracao = 0.03
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        env = 1.0 - (i / total)
        onda = 1.0 if math.sin(2 * math.pi * 750.0 * t) >= 0 else -1.0
        valores.append(onda * env * 0.25)
    return gerar_amostras_pcm(valores)


def sintetizar_badum_tss():
    """Efeito sonoro ba-dum-tss chiptune no remate da piada."""
    # "Ba" (tom grave ~130Hz) + "Dum" (tom grave ~100Hz) + "Tss" (ruído metálico)
    duracao = 0.55
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        val = 0.0
        # Ba: 0.00 a 0.12s
        if 0.0 <= t < 0.12:
            t_loc = t
            env = math.exp(-t_loc * 25.0)
            onda = math.sin(2 * math.pi * 140.0 * t_loc)
            val += onda * env * 0.7
        # Dum: 0.12 a 0.26s
        elif 0.12 <= t < 0.26:
            t_loc = t - 0.12
            env = math.exp(-t_loc * 22.0)
            onda = math.sin(2 * math.pi * 110.0 * t_loc)
            val += onda * env * 0.8
        # Tss: 0.26 a 0.55s
        elif t >= 0.26:
            t_loc = t - 0.26
            env = math.exp(-t_loc * 12.0)
            ruido = random.uniform(-0.8, 0.8)
            val += ruido * env * 0.5
        valores.append(val)
    return gerar_amostras_pcm(valores)


def sintetizar_resposta_certa():
    """Som alegre e triunfante ao acertar a resposta."""
    duracao = 0.20
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        freq = 523.25 + (t / duracao) * 523.25  # C5 para C6
        env = 1.0 - (i / total) * 0.5
        onda = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        valores.append(onda * env * 0.4)
    return gerar_amostras_pcm(valores)


def sintetizar_resposta_errada():
    """Som de erro ou travamento ao responder antes da hora."""
    duracao = 0.22
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        freq = 180.0 - (t / duracao) * 70.0  # queda grave
        env = math.exp(-t * 10.0)
        onda = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        valores.append(onda * env * 0.5)
    return gerar_amostras_pcm(valores)


def sintetizar_apito():
    """Apito ou sino de início de round (Preparar... Lutar!)."""
    duracao = 0.35
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        env = math.exp(-t * 6.0)
        onda = math.sin(2 * math.pi * 880.0 * t) + 0.3 * math.sin(2 * math.pi * 1760.0 * t)
        valores.append(onda * env * 0.5)
    return gerar_amostras_pcm(valores)


def sintetizar_risada():
    """Risadinha chiptune cômica."""
    duracao = 0.4
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        ciclo = (t * 8.0) % 1.0
        env = math.exp(-ciclo * 12.0)
        freq = 400.0 if int(t * 8.0) % 2 == 0 else 500.0
        onda = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        valores.append(onda * env * 0.3)
    return gerar_amostras_pcm(valores)


def sintetizar_aviso_golpe():
    """Gera bip rápido de alerta em dois tons agudos."""
    duracao = 0.12
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    metade = total // 2
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        freq = 880.0 if i < metade else 1320.0
        onda = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        env = 1.0 - 0.3 * (i / total)
        valores.append(onda * env * 0.4)
    return gerar_amostras_pcm(valores)


def sintetizar_nocaute():
    """Gera som clássico de gongo/sino grave de boxe com ressonância longa."""
    duracao = 1.2
    total = int(TAXA_AMOSTRAGEM * duracao)
    valores = []
    for i in range(total):
        t = i / TAXA_AMOSTRAGEM
        env = math.exp(-t * 3.5)
        tremulo = 1.0 + 0.15 * math.sin(2 * math.pi * 8.0 * t)
        tom1 = math.sin(2 * math.pi * 180.0 * t)
        tom2 = math.sin(2 * math.pi * 360.0 * t) * 0.5
        tom3 = math.sin(2 * math.pi * 540.0 * t) * 0.25
        valores.append((tom1 + tom2 + tom3) * env * tremulo * 0.7)
    return gerar_amostras_pcm(valores)


def sintetizar_vitoria():
    """Gera fanfarra triunfante em arpeggio ascendente alegre."""
    notas = [261.63, 329.63, 392.00, 523.25, 659.25]  # C4, E4, G4, C5, E5
    duracao_nota = 0.15
    valores = []
    for freq in notas:
        total = int(TAXA_AMOSTRAGEM * duracao_nota)
        for i in range(total):
            t = i / TAXA_AMOSTRAGEM
            env = 1.0 - (i / total) * 0.6
            onda = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
            valores.append(onda * env * 0.45)
    return gerar_amostras_pcm(valores)


def sintetizar_derrota():
    """Gera jingle decadente e trágico em escala menor descendente."""
    notas = [392.00, 369.99, 329.63, 293.66, 246.94]
    duracao_nota = 0.22
    valores = []
    for freq in notas:
        total = int(TAXA_AMOSTRAGEM * duracao_nota)
        for i in range(total):
            t = i / TAXA_AMOSTRAGEM
            env = math.exp(-t * 4.0)
            onda = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
            valores.append(onda * env * 0.45)
    return gerar_amostras_pcm(valores)


def sintetizar_musica_luta():
    """Gera loop chiptune enérgico de luta em onda quadrada e linha de baixo pulsante."""
    bpm = 140
    duracao_tempo = 60.0 / bpm
    duracao_oitavo = duracao_tempo / 2.0  # ~0.214s

    # Riff de melodia enérgica e baixo (A menor clássico arcade)
    melodia = [
        (220.0, duracao_oitavo), (261.63, duracao_oitavo),
        (293.66, duracao_oitavo), (329.63, duracao_oitavo),
        (293.66, duracao_oitavo), (261.63, duracao_oitavo),
        (220.0, duracao_oitavo * 2),
        (329.63, duracao_oitavo), (392.0, duracao_oitavo),
        (440.0, duracao_oitavo), (392.0, duracao_oitavo),
        (329.63, duracao_oitavo), (293.66, duracao_oitavo),
        (261.63, duracao_oitavo * 2)
    ]

    valores = []
    for freq, dur in melodia:
        total = int(TAXA_AMOSTRAGEM * dur)
        for i in range(total):
            t = i / TAXA_AMOSTRAGEM
            env = 1.0 - (i / total) * 0.4
            # Melodia aguda
            onda_lead = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
            # Baixo oitava abaixo com pulso
            onda_bass = 1.0 if math.sin(2 * math.pi * (freq * 0.5) * t) >= 0 else -1.0
            valores.append((onda_lead * 0.5 + onda_bass * 0.5) * env * 0.35)

    return gerar_amostras_pcm(valores)


def sintetizar_musica_chefe():
    """Gera loop chiptune mais tenso, rápido e dramático para o confronto com o Rei Whind."""
    bpm = 170  # Andamento acelerado
    duracao_oitavo = (60.0 / bpm) / 2.0

    # Escala dramática e agressiva (D menor / Frígio)
    riff_chefe = [
        (293.66, duracao_oitavo), (311.13, duracao_oitavo),
        (293.66, duracao_oitavo), (349.23, duracao_oitavo),
        (293.66, duracao_oitavo), (392.00, duracao_oitavo),
        (440.00, duracao_oitavo), (415.30, duracao_oitavo),
        (293.66, duracao_oitavo), (311.13, duracao_oitavo),
        (349.23, duracao_oitavo), (440.00, duracao_oitavo),
        (523.25, duracao_oitavo), (493.88, duracao_oitavo),
        (440.00, duracao_oitavo), (293.66, duracao_oitavo)
    ]

    valores = []
    for freq, dur in riff_chefe:
        total = int(TAXA_AMOSTRAGEM * dur)
        for i in range(total):
            t = i / TAXA_AMOSTRAGEM
            env = 1.0 - (i / total) * 0.35
            onda_lead = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
            onda_bass = 1.0 if math.sin(2 * math.pi * (freq * 0.5) * t) >= 0 else -1.0
            # Adiciona leve síncope de ruído simulando hi-hat retrô
            ruido = random.uniform(-0.3, 0.3) if (i % 800) < 120 else 0.0
            valores.append((onda_lead * 0.5 + onda_bass * 0.4 + ruido) * env * 0.38)

    return gerar_amostras_pcm(valores)


def sintetizar_musica_menu():
    """Loop calmo de acordes suaves para a tela inicial."""
    bpm = 76
    duracao_nota = 60.0 / bpm
    acordes = [
        (261.63, 329.63, 392.00),
        (220.00, 261.63, 329.63),
        (174.61, 220.00, 261.63),
        (196.00, 246.94, 293.66),
    ]
    valores = []
    for acorde in acordes:
        total = int(TAXA_AMOSTRAGEM * duracao_nota)
        for i in range(total):
            t = i / TAXA_AMOSTRAGEM
            envelope = min(1.0, i / (TAXA_AMOSTRAGEM * 0.12))
            envelope *= min(1.0, (total - i) / (TAXA_AMOSTRAGEM * 0.2))
            acorde_suave = sum(math.sin(2 * math.pi * f * t) for f in acorde) / len(acorde)
            valores.append(acorde_suave * envelope * 0.16)
    return gerar_amostras_pcm(valores)


class GerenciadorAudio:
    def __init__(self):
        self.mutado = False
        self.volume = 0.4
        self.canal_musica = None
        self.canal_efeitos = None
        self.sons = {}
        self.musica_atual = None
        self.inicializado = False
        self.inicializar()

    def inicializar(self):
        """Inicializa o subsistema de áudio e sintetiza os sons em memória."""
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=TAXA_AMOSTRAGEM, size=-16, channels=1, buffer=512)
            pygame.mixer.set_num_channels(8)
            self.canal_musica = pygame.mixer.Channel(0)
            self.canal_efeitos = pygame.mixer.Channel(1)

            # Sintetiza e armazena os sons em cache
            self.sons = {
                "soco_acerto": pygame.mixer.Sound(buffer=sintetizar_soco_acerto()),
                "soco_ar": pygame.mixer.Sound(buffer=sintetizar_soco_ar()),
                "dano_jogador": pygame.mixer.Sound(buffer=sintetizar_dano_jogador()),
                "aviso_golpe": pygame.mixer.Sound(buffer=sintetizar_aviso_golpe()),
                "nocaute": pygame.mixer.Sound(buffer=sintetizar_nocaute()),
                "vitoria": pygame.mixer.Sound(buffer=sintetizar_vitoria()),
                "derrota": pygame.mixer.Sound(buffer=sintetizar_derrota()),
                "musica_luta": pygame.mixer.Sound(buffer=sintetizar_musica_luta()),
                "musica_chefe": pygame.mixer.Sound(buffer=sintetizar_musica_chefe()),
                "musica_menu": pygame.mixer.Sound(buffer=sintetizar_musica_menu()),
                "bip_letra": pygame.mixer.Sound(buffer=sintetizar_bip_letra()),
                "badum_tss": pygame.mixer.Sound(buffer=sintetizar_badum_tss()),
                "resposta_certa": pygame.mixer.Sound(buffer=sintetizar_resposta_certa()),
                "resposta_errada": pygame.mixer.Sound(buffer=sintetizar_resposta_errada()),
                "apito": pygame.mixer.Sound(buffer=sintetizar_apito()),
                "risada": pygame.mixer.Sound(buffer=sintetizar_risada()),
            }
            self.atualizar_volume()
            self.inicializado = True
        except Exception:
            self.inicializado = False

    def atualizar_volume(self):
        """Aplica o volume aos sons e canais."""
        if not self.inicializado:
            return
        vol = 0.0 if self.mutado else self.volume
        for nome, som in self.sons.items():
            # Efeitos ficam mais baixos que a música; o controle global continua funcionando.
            som.set_volume(vol if nome.startswith("musica_") else vol * 0.62)
        if self.canal_musica:
            self.canal_musica.set_volume(vol * 0.55)

    def ajustar_volume(self, delta):
        """Aumenta ou reduz o volume (0.0 a 1.0)."""
        self.volume = max(0.0, min(1.0, self.volume + delta))
        self.atualizar_volume()

    def alternar_mudo(self):
        """Alterna entre mudo e com som."""
        self.mutado = not self.mutado
        self.atualizar_volume()
        return self.mutado

    def tocar_som(self, nome, volume_relativo=1.0):
        """Reproduz um efeito sonoro sintetizado."""
        if not self.inicializado or self.mutado:
            return
        som = self.sons.get(nome)
        if som:
            canal = som.play()
            if canal:
                canal.set_volume(max(0.0, min(1.0, volume_relativo)))

    def tocar_musica(self, tipo="normal"):
        """Inicia música tema em loop no canal dedicado."""
        if not self.inicializado:
            return
        chave = {"chefe": "musica_chefe", "menu": "musica_menu"}.get(tipo, "musica_luta")
        if self.musica_atual == chave and self.canal_musica.get_busy():
            return

        self.musica_atual = chave
        som = self.sons.get(chave)
        if som and self.canal_musica:
            self.canal_musica.play(som, loops=-1)

    def parar_musica(self):
        """Interrompe a música atual."""
        if self.inicializado and self.canal_musica:
            self.canal_musica.stop()
            self.musica_atual = None


# Instância global
audio = GerenciadorAudio()
